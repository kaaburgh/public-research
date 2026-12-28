# Tiny digit classifiers: frozen 154-byte baseline

Research question: how well does Miles Cranmer's 154-byte MNIST classifier (code
and encoded parameters together, excluding Python/NumPy) generalize to EMNIST
Digits **without any retraining or adaptation**?

## Experiment 001 — 2026-12-28

The original source is reproduced in `classifier154.py` (154 ASCII bytes,
no final newline; see [Cranmer's announcement](https://x.com/MilesCranmer/status/2137236204248764563)).
It is executed verbatim for each image, using the original 64-bit NumPy
integer-overflow weight construction. No parameters or features are changed.
The evaluator sets `X` to an upright 28 × 28 float64 array of the original
0–255 pixel intensities. It transposes EMNIST's raw IDX image axes exactly once
to correct its documented storage convention; this is not a fitted transform.
There is no resizing, recentering, augmentation, tuning, or test-driven preprocessing.

| Test split | Correct | Total | Accuracy | Error rate |
|---|---:|---:|---:|---:|
| Original MNIST | 9,511 | 10,000 | 95.11% | 4.89% |
| EMNIST Digits | 31,116 | 40,000 | 77.79% | 22.21% |

Difference: **−17.32 percentage points**. The MNIST result exactly reproduces
the previously published [independent replication](https://news.sulat.com/2026/12/28/smallest-mnist-classifier/).
EMNIST Digits has 240,000 training and 40,000 test examples, balanced over
ten classes. Neither training split was downloaded or used in this experiment.

### Per-class accuracy

| Digit | MNIST | EMNIST Digits | EMNIST correct / 4,000 |
|---|---:|---:|---:|
| 0 | 96.63% | 96.80% | 3,872 |
| 1 | 97.71% | 95.75% | 3,830 |
| 2 | 96.12% | 90.25% | 3,610 |
| 3 | 94.85% | 96.38% | 3,855 |
| 4 | 95.42% | 89.28% | 3,571 |
| 5 | 94.28% | 89.83% | 3,593 |
| 6 | 97.81% | 85.68% | 3,427 |
| 7 | 93.19% | 7.35% | 294 |
| 8 | 91.68% | 83.78% | 3,351 |
| 9 | 93.06% | 42.83% | 1,713 |

The largest failure modes are 7 → 3 (1,844 examples), 7 → 2 (1,479),
9 → 3 (1,152), and 9 → 8 (833). Classes 7 and 9 account for 5,993 of
8,884 EMNIST errors (67.46%). Classes 0, 1, and 3 remain above 95% accuracy.
The difference is not uniform across classes; further experiments are needed
to isolate the underlying factors (e.g. handwriting distribution and dataset
preprocessing). Do not attribute the drop exclusively to overfitting.

## Reproduction

Tested with Python 3.12.16 and NumPy 2.3.5 on Linux x86_64.
Requires 64-bit NumPy integers and approximately 12 MB of compressed
downloads (approximately 22 MB including the optional second mirror).

From this directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python evaluate.py
.venv/bin/python verify_mirror.py
```

The evaluator verifies the 154-byte source SHA-256, download hashes, IDX headers,
file lengths, class balance, and the original MNIST control (9,511 correct).
It writes complete confusion matrices (true labels as rows, predicted classes
as columns), per-class counts, environment, URLs and input hashes to
[`results/frozen-baseline.json`](results/frozen-baseline.json).
Pass `--offline` to either script to disallow downloads and use verified local
files; pass `--data-dir` to specify another cache location. Neither script needs
a GPU or PyTorch.

## Data provenance and limitations

- [MNIST](http://yann.lecun.com/exdb/mnist/): standard test IDX files from the
  Google-hosted MNIST mirror.
- [EMNIST (NIST)](https://www.nist.gov/itl/products-and-services/emnist-dataset);
  [Cohen et al. (2017)](https://arxiv.org/abs/1702.05373).
- EMNIST Digits IDX files were downloaded from
  [Royc30ne/emnist-digits](https://huggingface.co/datasets/Royc30ne/emnist-digits)
  because the official full NIST archive returned HTTP 403 in this environment.
  Both compressed SHA-256 values match those published by the mirror.
  To check the unusual class-level results, the test files were also fetched
  from [tanganke/emnist_digits](https://huggingface.co/datasets/tanganke/emnist_digits).
  Their decompressed IDX payloads were byte-identical across both mirrors,
  even though the compressed SHA-256 values differ. Script and observed
  hashes are in [`verify_mirror.py`](verify_mirror.py) and
  [`results/mirror-verification.json`](results/mirror-verification.json).
  This verifies agreement between mirrors, not independent identity with
  the official NIST archive.
- [TFDS EMNIST documentation](https://www.tensorflow.org/datasets/catalog/emnist)
  explicitly documents the transpose required to correct the image orientation.
- MNIST and EMNIST have related NIST source material; sample/writer overlap
  has not been measured. This is a cross-dataset baseline, not a claim that
  every underlying handwriting sample is independent of MNIST.
- The observed test results must be treated as a frozen baseline. Future
  training/tuning should use EMNIST training data with an internal validation
  split; do not select new model variants using EMNIST test labels.

The original classifier code is credited to Miles Cranmer; this repository
adds the evaluation harness and experimental results.
