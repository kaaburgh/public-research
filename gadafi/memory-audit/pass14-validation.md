# Pass 14 — incremental range index under mutations (2026-12-04)

## Experiment

Independent C++17 treap keyed by (start, stable ID), augmented with subtree max end. Update removes old key and reinserts same node with preserved priority; no per-update dynamic node allocation. Compare (0) full linear scan, (1) sorted max-end segment tree rebuilt after each epoch, (2) incremental treap. 4096 ranges and 2048 requests in each sample, 3 workload distributions x 4 epoch lengths x 3 mutation counts =36 scenarios, 9 randomized paired blocks, 972 raw timings. All samples include mutation cost and index construction (initial treap once, sorted tree every epoch), not the initial common vector copy. Seeded inputs, warmups before measurement, same input across modes. Exact sorted ID matches for all 73,728 queries and tree ordering/heap/max-end invariants after every epoch; additional duplicate endpoint/mutation control. GCC 14.2 strict warnings/O3 measured; Clang 17 ASan+UBSan validation-only both passed, no sanitizer report. AMD EPYC 9V74, five visible logical CPUs in shared KVM Linux container. No affinity or stable clocks, no actual translator. Source local git blob 2b65918f4aa4fd724b994abf23f2036d90806416; raw CSV local git blob 4001c3920251f4278bf9fe94bf139cf0d766f4a7.

Reproduce:
```sh
g++ -std=c++17 -O3 -Wall -Wextra -Werror -pedantic experiments/incremental-index.cpp -o incremental-index
./incremental-index > samples.csv
```

[Raw samples](experiments/incremental-index-results.csv), mode and workload mappings as above (0 sparse,1 clustered,2 long-alias). Exact medians of nine samples, microseconds per 2048 requests:

| workload | queries/epoch | mutations/epoch | linear | rebuild | incremental | linear/incremental |
|---|---:|---:|---:|---:|---:|---:|
| sparse | 16 | 1 | 10451.50 | 23383.80 | 783.36 | 13.34 |
| sparse | 16 | 32 | 12415.50 | 25724.60 | 2068.53 | 6.00 |
| sparse | 16 | 256 | 15586.80 | 26613.80 | 12077.70 | 1.29 |
| sparse | 64 | 1 | 10414.80 | 6439.71 | 763.41 | 13.64 |
| sparse | 64 | 32 | 11707.90 | 6673.19 | 1105.88 | 10.59 |
| sparse | 64 | 256 | 12806.10 | 6556.04 | 3467.19 | 3.69 |
| sparse | 256 | 1 | 10842.40 | 1689.24 | 734.10 | 14.77 |
| sparse | 256 | 32 | 10692.60 | 1779.55 | 822.15 | 13.01 |
| sparse | 256 | 256 | 11376.70 | 1771.65 | 1392.20 | 8.17 |
| sparse | 1024 | 1 | 10661.80 | 561.55 | 728.96 | 14.63 |
| sparse | 1024 | 32 | 10456.90 | 546.44 | 761.97 | 13.72 |
| sparse | 1024 | 256 | 10601.60 | 552.21 | 896.61 | 11.82 |
| clustered | 16 | 1 | 11832.10 | 21538.50 | 1390.28 | 8.51 |
| clustered | 16 | 32 | 13326.70 | 23707.80 | 2731.05 | 4.88 |
| clustered | 16 | 256 | 15460.50 | 23232.50 | 11950.30 | 1.29 |
| clustered | 64 | 1 | 11575.90 | 5822.72 | 1309.38 | 8.84 |
| clustered | 64 | 32 | 12114.90 | 6363.50 | 1735.21 | 6.98 |
| clustered | 64 | 256 | 14004.70 | 6340.55 | 4056.50 | 3.45 |
| clustered | 256 | 1 | 11640.50 | 1775.51 | 1293.34 | 9.00 |
| clustered | 256 | 32 | 12156.50 | 1921.52 | 1469.08 | 8.27 |
| clustered | 256 | 256 | 12625.00 | 2021.00 | 2140.43 | 5.90 |
| clustered | 1024 | 1 | 11838.40 | 799.38 | 1256.53 | 9.42 |
| clustered | 1024 | 32 | 11913.60 | 820.56 | 1302.74 | 9.15 |
| clustered | 1024 | 256 | 11966.10 | 796.50 | 1499.07 | 7.98 |
| long-alias | 16 | 1 | 10153.60 | 24266.90 | 1502.73 | 6.76 |
| long-alias | 16 | 32 | 12217.80 | 26040.10 | 2869.49 | 4.26 |
| long-alias | 16 | 256 | 14854.70 | 25816.80 | 12233.90 | 1.21 |
| long-alias | 64 | 1 | 10297.60 | 6510.23 | 1428.05 | 7.21 |
| long-alias | 64 | 32 | 11084.50 | 6844.08 | 1918.12 | 5.78 |
| long-alias | 64 | 256 | 13022.70 | 7268.18 | 4039.65 | 3.22 |
| long-alias | 256 | 1 | 14169.70 | 2464.15 | 1505.48 | 9.41 |
| long-alias | 256 | 32 | 11827.30 | 2231.42 | 1482.76 | 7.98 |
| long-alias | 256 | 256 | 11422.00 | 2350.34 | 2137.90 | 5.34 |
| long-alias | 1024 | 1 | 10264.00 | 903.15 | 1337.95 | 7.67 |
| long-alias | 1024 | 32 | 11808.80 | 871.33 | 1405.30 | 8.40 |
| long-alias | 1024 | 256 | 10513.20 | 953.36 | 1775.16 | 5.92 |

## Findings and caveats

Incremental treap beats linear scan in all 36 tested scenarios (ratio of medians 1.21–14.77x). It beats full rebuild in 26/36. At 16 queries and 32 mutations, sparse 12.42 ->2.07 ms and long-alias 12.22 ->2.87 ms, including initial build. At 16 queries and 256 mutations the advantage narrows to 1.21–1.29x; no universal guarantee. At 1024 queries/epoch rebuilt sorted layout wins all tested scenarios. This changes previous pass's negative conclusion for *full rebuild* only; no cross-pass numerical comparison because workloads and baseline implementation differ. Duplicate starts and overlapping ranges retained; same IDs replace in place. No insertion/deletion changing live set size, concurrent readers, memory allocation generation, lock/refcount work, GPU operation, actual memory copy or observed runtime query distribution. Treap random priority expected complexity not worst-case guarantee, correlated priorities or hostile inputs could degenerate; production needs bounded depth, generation validation, and concurrency semantics. Correctness test is not a GPU lifetime proof. No FPS forecast. Next if actual query/mutation telemetry becomes available: compare an incremental index and batched sorted rebuild on measured distribution; require lifetime-safe publication and stale handle rejection before runtime integration.
