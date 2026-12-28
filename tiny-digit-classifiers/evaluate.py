#!/usr/bin/env python3
"""Evaluate Cranmer's frozen 154-byte classifier on complete held-out splits."""
import argparse
import gzip
import hashlib
import json
import platform
import struct
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CLASSIFIER_SHA256 = "fc5c9c26a0b8a3070219a59473ef96804cbcdb145dfe48d835455f2bad2e5b39"
DATASETS = {
    "mnist": {
        "count": 10_000,
        "transpose": False,
        "images": (
            "https://storage.googleapis.com/cvdf-datasets/mnist/t10k-images-idx3-ubyte.gz",
            "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
        ),
        "labels": (
            "https://storage.googleapis.com/cvdf-datasets/mnist/t10k-labels-idx1-ubyte.gz",
            "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
        ),
    },
    "emnist-digits": {
        "count": 40_000,
        "transpose": True,
        "images": (
            "https://huggingface.co/datasets/Royc30ne/emnist-digits/resolve/main/emnist-digits-test-images-idx3-ubyte.gz",
            "20ebe43509264f7639d37c835a3f0b009e90b29e00a099a03101abe1644a3f63",
        ),
        "labels": (
            "https://huggingface.co/datasets/Royc30ne/emnist-digits/resolve/main/emnist-digits-test-labels-idx1-ubyte.gz",
            "bad1834c45d5988e270b99d43b13edc3fd898f658ffbc2caf2846ef27f7b05b0",
        ),
    },
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_file(data_dir, dataset, kind, offline):
    url, expected_hash = DATASETS[dataset][kind]
    path = data_dir / f"{dataset}-test-{kind}.gz"
    if path.exists():
        compressed = path.read_bytes()
    elif offline:
        raise FileNotFoundError(path)
    else:
        print(f"Downloading {url}", file=sys.stderr, flush=True)
        with urllib.request.urlopen(url, timeout=120) as response:
            compressed = response.read()
        if sha256(compressed) != expected_hash:
            raise ValueError(f"SHA-256 mismatch for {url}")
        data_dir.mkdir(parents=True, exist_ok=True)
        path.write_bytes(compressed)
    if sha256(compressed) != expected_hash:
        raise ValueError(f"SHA-256 mismatch for {path}; remove and download again")
    return gzip.decompress(compressed)


def load_test_split(data_dir, dataset, offline):
    spec = DATASETS[dataset]
    count = spec["count"]
    images = read_file(data_dir, dataset, "images", offline)
    labels = read_file(data_dir, dataset, "labels", offline)
    if len(images) != 16 + count * 28 * 28 or struct.unpack(">4I", images[:16]) != (2051, count, 28, 28):
        raise ValueError(f"Invalid image IDX data for {dataset}")
    if len(labels) != 8 + count or struct.unpack(">2I", labels[:8]) != (2049, count):
        raise ValueError(f"Invalid label IDX data for {dataset}")
    images = np.frombuffer(images, dtype=np.uint8, offset=16).reshape(count, 28, 28)
    labels = np.frombuffer(labels, dtype=np.uint8, offset=8)
    if np.any(labels > 9):
        raise ValueError(f"Invalid digit label in {dataset}")
    if dataset == "emnist-digits" and not np.all(np.bincount(labels, minlength=10) == 4000):
        raise ValueError("EMNIST Digits test split is not balanced as expected")
    # Original EMNIST IDX images are transposed relative to upright MNIST.
    # This is fixed by the storage convention, NOT selected against test labels.
    if spec["transpose"]:
        images = images.transpose(0, 2, 1)
    return images, labels


def evaluate(source, images, labels):
    code = compile(source, "classifier154.py", "exec")
    predictions = np.empty(len(labels), dtype=np.int64)
    # Execute the original code for each example, without changing its weights
    # or rewriting/batching its math. Float64 represents raw 0..255 pixels exactly.
    for i, image in enumerate(images):
        namespace = {"X": np.ascontiguousarray(image, dtype=np.float64)}
        exec(code, namespace)
        predictions[i] = namespace["p"]
    if np.any((predictions < 0) | (predictions > 9)):
        raise ValueError("Prediction outside 0..9")
    matrix = np.zeros((10, 10), dtype=np.int64)
    np.add.at(matrix, (labels, predictions), 1)
    correct = int(np.trace(matrix))
    per_class = [
        {
            "digit": i,
            "count": int(row.sum()),
            "correct": int(row[i]),
            "accuracy_percent": 100.0 * int(row[i]) / int(row.sum()),
        }
        for i, row in enumerate(matrix)
    ]
    return {
        "count": len(labels),
        "correct": correct,
        "incorrect": len(labels) - correct,
        "accuracy_percent": 100.0 * correct / len(labels),
        "per_class": per_class,
        "confusion_matrix_true_rows_predicted_columns": matrix.tolist(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=HERE / "data")
    parser.add_argument("--output", type=Path, default=HERE / "results" / "frozen-baseline.json")
    parser.add_argument("--offline", action="store_true", help="Require existing verified downloads")
    args = parser.parse_args()
    source = (HERE / "classifier154.py").read_bytes()
    if len(source) != 154 or sha256(source) != CLASSIFIER_SHA256:
        raise ValueError("Frozen classifier does not match the original 154-byte source")
    if np.dtype(int).itemsize != 8:
        raise RuntimeError("The original classifier requires 64-bit NumPy integers")
    result = {
        "classifier": {
            "bytes": len(source),
            "sha256": sha256(source),
            "training_or_parameter_updates": False,
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "os": platform.system(),
            "machine": platform.machine(),
        },
        "datasets": {},
    }
    for dataset, spec in DATASETS.items():
        images, labels = load_test_split(args.data_dir, dataset, args.offline)
        metrics = evaluate(source, images, labels)
        metrics["preprocessing"] = {
            "transpose": spec["transpose"],
            "pixel_dtype": "float64",
            "pixel_range": [0, 255],
        }
        metrics["files"] = {
            kind: {"url": spec[kind][0], "sha256": spec[kind][1]}
            for kind in ("images", "labels")
        }
        result["datasets"][dataset] = metrics
        print(f"{dataset}: {metrics['correct']}/{metrics['count']} = {metrics['accuracy_percent']:.4f}%", flush=True)
        if dataset == "mnist" and metrics["correct"] != 9511:
            raise RuntimeError("MNIST control failed: expected 9511/10000; do not interpret EMNIST")
    result["emnist_minus_mnist_percentage_points"] = (
        result["datasets"]["emnist-digits"]["accuracy_percent"]
        - result["datasets"]["mnist"]["accuracy_percent"]
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Results saved to {args.output}", flush=True)


if __name__ == "__main__":
    main()
