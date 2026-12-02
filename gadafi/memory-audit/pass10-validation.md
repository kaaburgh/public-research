# Pass 10 — Windows software correctness and portable overlap experiment (2026-12-02)

## Windows validation

[CI run 46780717075](https://github.com/kaaburgh/public-research/actions/runs/46780717075) on fbc4903dd28fb1f5f1a7c697750d69afd884d92d completed successfully. Ubuntu portable job passed. [Windows job](https://github.com/kaaburgh/public-research/actions/runs/46780717075/job/143117885431) log: MSVC 19.44.35230.0, compiled locality.exe, oracle 524 checks, WARP CORRECTNESS COMPLETE: 18 dispatches, all 256 lanes matched per dispatch; NO performance data. 2/2 CTest tests passed. This validates software execution of the shared HLSL, DEFAULT+UPLOAD data path and fence/readback on this runner. It does NOT validate physical GPU locality, CUSTOM L0, optional GPU_UPLOAD, actual GPU timestamps or debug-layer checks (not enabled). Checkout action generated a Node 20 deprecation warning but completed. Local exact oracle blobs tested with GCC 14.2 strict warnings and Clang 17 ASan/UBSan, both 524 checks. No external runtime or title executed.

## New blocker

At this pass GitHub connector read of trustno1-coder/VIctory-NVIDIA main returned HTTP 451, reason dmca, created_at 2026-12-01T18:46:46Z, referencing [GitHub notice](https://github.com/github/dmca/blob/master/2026/12/2026-12-01-take-two-2.md). This is API evidence for the named repository, not a claim about all related projects or merits of the notice. Native R2 upstream benchmark unavailable here; do not work around the block or redistribute source. Existing independent synthetic artifacts remain in scope. No Rust/Cargo, Windows SDK or hardware GPU in local Linux container; direct GitHub DNS resolution also unavailable there. Windows CI validates only our authored source.

## Independent overlap-query experiment

Motivated by the previously recorded R1 question of repeatedly filtering several thousand buffer ranges before copies. Not an implementation of any translator; no external code. [Source](experiments/interval-bench.cpp), [132 raw samples](experiments/interval-bench-results.csv). Compare shuffled full linear scan (0), sorted starts plus monotonic prefix maximum end (1), and sorted starts plus max-end segment tree (2). Half-open intervals, no arithmetic overflow in query comparisons; sorted index immutable for a batch; all matches emitted including aliases/duplicate range endpoints. Compare exact sorted ID lists, not just counts: 3209 preliminary query checks and 8192 measured-workload query checks. GCC strict build and Clang ASan/UBSan both passed entire workload, no diagnostics. Reproduce:

```sh
g++ -std=c++17 -O3 -Wall -Wextra -Werror -pedantic experiments/interval-bench.cpp -o interval-bench
./interval-bench > interval.csv
```

Local Linux shared container, reported AMD EPYC 9V74, 5 logical CPUs visible; GCC 14.2.0. No affinity, clock or load pinning. 4096 ranges and 2048 queries per block, fixed seed, 11 blocks, shuffled mode order, one warmup of each; all query times measured in us; build time constructs BOTH indexes including sort. No concurrent mutations, locks, refcount, actual data copy, alias generations, or GPU. Raw CSV preserves order and numeric output, reconstructed from local stdout. Source git blob hash measured locally 2ba448e1d9e9a86ddef3e79f535ed71d405c11db.

| Scenario | avg hits/query | linear us | prefix us | tree us | both index build us |
|---|---:|---:|---:|---:|---:|
| sparse | 0.37 | 5239.24 | 245.41 | 160.01 | 190.62 |
| clustered | 25.06 | 5637.76 | 275.98 | 425.75 | 185.49 |
| long-alias | 17.23 | 5414.45 | 2830.05 | 623.29 | 201.78 |
| broad | 901.50 | 14100.10 | 892.06 | 4629.37 | 212.07 |

All medians per 2048 queries except build (one build). Sparse tree ~32.7x raw query throughput; long-alias tree ~8.7x vs ~1.9x prefix; broad prefix ~15.8x vs ~3.0x tree. Long intervals poison prefix pruning; tree traversal overhead hurts dense outputs. Sorted contiguous iteration also improves locality compared to shuffled linear baseline. Total index storage for 4096 ranges roughly 192 KiB (both metadata structures and range copy, excluding alloc overhead). Conservative amortization estimate based on median combined build and best query mode: ~77,71,86,33 queries respectively before rebuilding; not measured dynamic churn, does not include maintaining index or lifetime. Break-even formula build_us / ((linear_us-best_us)/2048). No actual per-frame savings inferred. This identifies a plausible algorithmic regime and a negative result for a universal interval-index choice; next compare cost under real lifetime and churn or extend independent staging/ownership benchmark.

## Decision

Do not claim improvement to VIctory or GTA VI. Since the named upstream is unavailable and native hardware is absent, useful research can proceed in self-contained correctness/performance experiments. Use WARP for API semantics, not performance. Hardware locality and R2 real runtime profiling remain unexecuted. Any future integration requires accessible authorized source, lifetime/alias proof, and measured workload. Prior report of 45% reduction remains unresolved.
