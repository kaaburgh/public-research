"""Exercise the actual publisher against local Git remotes, without credentials or network."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "push_snapshot.sh"
GIT = shutil.which("git")


@unittest.skipUnless(GIT and shutil.which("bash"), "Git and Bash required")
class PushSnapshotTests(unittest.TestCase):
    def git(self, cwd, *args):
        return subprocess.check_output([GIT, *args], cwd=cwd, text=True,
                                       stderr=subprocess.STDOUT).strip()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.remote = self.root / "remote.git"
        self.worker = self.root / "worker"
        self.writer = self.root / "writer"
        self.git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.git(self.root, "clone", str(self.remote), str(self.writer))
        self.configure(self.writer)
        self.commit(self.writer, "base.txt", "base")
        self.git(self.writer, "push", "origin", "main")
        self.git(self.root, "clone", str(self.remote), str(self.worker))
        self.configure(self.worker)
        self.git(self.worker, "checkout", "--detach")
        self.commit(self.worker, "snapshot.json", "snapshot")

    def configure(self, repo):
        self.git(repo, "config", "user.name", "Test")
        self.git(repo, "config", "user.email", "test@example.invalid")
        self.git(repo, "config", "commit.gpgsign", "false")

    def commit(self, repo, name, content):
        (repo / name).write_text(content, encoding="utf-8")
        self.git(repo, "add", name)
        self.git(repo, "commit", "-m", name)

    def publish(self, env=None):
        return subprocess.run(["bash", str(SCRIPT)], cwd=self.worker,
                              env=env, text=True, capture_output=True, timeout=30)

    def assert_remote_files(self, *names):
        files = self.git(self.remote, "ls-tree", "--name-only", "main").splitlines()
        for name in names:
            self.assertIn(name, files)

    def test_rebases_onto_concurrent_commit(self):
        self.commit(self.writer, "other.txt", "unrelated")
        self.git(self.writer, "push", "origin", "main")
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_remote_files("base.txt", "snapshot.json", "other.txt")
        self.assertEqual(self.git(self.remote, "show", "main:other.txt"), "unrelated")
        self.assertEqual(self.git(self.remote, "show", "main:snapshot.json"), "snapshot")

    def test_retries_race_between_fetch_and_push(self):
        # Intercept the first push and advance main just before it. The actual
        # worker push must be rejected, then succeed after a fresh fetch/rebase.
        self.commit(self.writer, "racing.txt", "racing")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        wrapper = bin_dir / "git"
        wrapper.write_text(
            '#!/usr/bin/env bash\nset -euo pipefail\n'
            'if [ "$1" = push ] && [ ! -e "$RACE_MARKER" ]; then\n'
            '  touch "$RACE_MARKER"\n'
            '  "$REAL_GIT" -C "$RACE_WRITER" push origin main\n'
            'fi\nexec "$REAL_GIT" "$@"\n', encoding="utf-8")
        wrapper.chmod(0o755)
        env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"],
                   REAL_GIT=GIT, RACE_WRITER=str(self.writer),
                   RACE_MARKER=str(self.root / "race-marker"))
        result = self.publish(env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("fetching main and retrying", result.stderr)
        self.assert_remote_files("base.txt", "snapshot.json", "racing.txt")

    def test_conflict_does_not_overwrite_main(self):
        self.commit(self.writer, "snapshot.json", "other snapshot")
        self.git(self.writer, "push", "origin", "main")
        result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git(self.remote, "show", "main:snapshot.json"), "other snapshot")
