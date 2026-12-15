#!/usr/bin/env bash
# Publish the already committed snapshot without overwriting concurrent main updates.
set -euo pipefail

for attempt in 1 2 3; do
    git fetch --no-tags origin refs/heads/main
    # Abort on conflicts rather than overwrite a concurrent change.
    if ! git rebase FETCH_HEAD; then
        git rebase --abort
        exit 1
    fi
    if git push origin HEAD:main; then
        exit 0
    fi
    if [ "$attempt" -lt 3 ]; then
        echo "Snapshot push failed (attempt $attempt); fetching main and retrying." >&2
        sleep "$attempt"
    fi
done
echo "Snapshot push failed after three attempts; inspect the uploaded artifact." >&2
exit 1
