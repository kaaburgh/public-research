#!/usr/bin/env python3
"""Check that the EMNIST IDX payload is byte-identical across two mirrors."""
import argparse
import gzip
import json
import urllib.request
from pathlib import Path

from evaluate import HERE, read_file, sha256

MIRROR = {
    "images": (
        "https://huggingface.co/datasets/tanganke/emnist_digits/resolve/main/raw/emnist-digits-test-images-idx3-ubyte.gz",
        "b8af2fa21489446ae2db650940730a8bb7f3a036f9af5fc812285780b7057749",
    ),
    "labels": (
        "https://huggingface.co/datasets/tanganke/emnist_digits/resolve/main/raw/emnist-digits-test-labels-idx1-ubyte.gz",
        "a41b8198a446725163f3cb3d8240184428646e89f9433433938d1bed4b42870a",
    ),
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=HERE / "data")
    parser.add_argument("--output", type=Path, default=HERE / "results" / "mirror-verification.json")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    result = {}
    for kind, (url, digest) in MIRROR.items():
        first = read_file(args.data_dir, "emnist-digits", kind, args.offline)
        path = args.data_dir / f"tanganke-emnist-digits-test-{kind}.gz"
        if path.exists():
            compressed = path.read_bytes()
        elif args.offline:
            raise FileNotFoundError(path)
        else:
            with urllib.request.urlopen(url, timeout=120) as response:
                compressed = response.read()
            if sha256(compressed) != digest:
                raise ValueError(f"SHA-256 mismatch: {url}")
            args.data_dir.mkdir(parents=True, exist_ok=True)
            path.write_bytes(compressed)
        if sha256(compressed) != digest:
            raise ValueError(f"SHA-256 mismatch: {path}")
        second = gzip.decompress(compressed)
        if first != second:
            raise ValueError(f"Uncompressed {kind} differ between mirrors")
        result[kind] = {
            "mirror_url": url,
            "mirror_compressed_sha256": digest,
            "both_uncompressed_sha256": sha256(first),
            "both_uncompressed_bytes": len(first),
            "byte_identical": True,
        }
        print(f"{kind}: identical ({len(first)} bytes)")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
