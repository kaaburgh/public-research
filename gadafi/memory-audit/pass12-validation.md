# Pass 12 — cross-queue correctness and dynamic interval-index cost (2026-12-02)

## Windows cross-queue execution

[CI 46781927801](https://github.com/kaaburgh/public-research/actions/runs/46781927801) on 99578c310f4cba53034828a146fa04b8ced13ad6, [Windows job log](https://github.com/kaaburgh/public-research/actions/runs/46781927801/job/143122046612), 3/3 tests PASS. Software WARP. All 18 original locality dispatches remain exact, plus five ownership variants (24 dispatches each):

| slots | stale | cross queue | differing dwords | observed pending peak |
|---:|---:|---:|---:|---:|
| 1 | no | no | 0 | 1 |
| 3 | no | no | 0 | 3 |
| 3 | yes | no | 224 | 3 |
| 3 | no | yes | 0 | 3 |
| 3 | yes | yes | 224 | 3 |

65536 dwords compared per variant. Cross-queue case: COPY pre-list -> signal -> DIRECT wait, dispatch -> signal -> COPY wait, post-list -> signal; copy FIFO orders next pre-list. Each staging slot's post-copy fence transitively protects earlier direct-list allocator, both copy allocators and upload payload. COMMON state between queues; implicit promotion/decay for copy buffers. Recording complete before enqueue. Failed wait/signal aborts without unsafe reuse. No CPU wait between the three GPU lists of each frame. The resource is deliberately one shared target, so dependency chain is serial; pending slots do not prove physical execution overlap. Debug layer not enabled, WARP only, not a physical GPU performance test. Separate resource alias/remap and parallel independent target throughput not established.

## Dynamic interval query and rebuild cost

Added --churn mode to independently authored interval-bench.cpp. Original static measurement pin [0ece6da](https://github.com/kaaburgh/public-research/blob/0ece6da763948e660a8f9d8306d50954e1e065a2/gadafi/memory-audit/experiments/interval-bench.cpp) retains old exact blob. New source git blob 2d93226392bb4489f517b754bcdbbd52bb9fe739. One compile error in initial draft (hex literal followed by + parsed as user-defined suffix) corrected by adding space; final strict GCC 14.2 build and Clang 17 ASan/UBSan both passed 32768 dynamic exact-query checks. All timed checksum comparisons also passed. [Raw samples](experiments/interval-churn-results.csv) 432 rows, git blob e699bdc6bfc7a2d76a816fd8f0c54caace1ec5e9, reconstructed from local stdout preserving order and numeric output.

4096 ranges; 2048 requests per timed sample. At every epoch replace 1 or 32 ranges (random positions, same IDs), then rebuild both index structures in index modes. Same changes/requests for each mode; 9 randomized paired blocks, separate warmup, exact sorted-ID comparisons on every snapshot outside timing. Both full index rebuild and mutation cost included, initial vector copy excluded for all modes. AMD EPYC 9V74 shared Linux container, no affinity/clock pinning. Timed units us per 2048 requests. Best index vs linear median speed ratios below:

| queries between rebuilds | sparse, 1 mutation | sparse, 32 | long alias, 1 | long alias, 32 |
|---:|---:|---:|---:|---:|
| 16 | 0.21x | 0.20x | 0.24x | 0.22x |
| 64 | 0.86x | 0.75x | 0.91x | 0.78x |
| 256 | 3.14x | 2.82x | 2.58x | 2.42x |
| 1024 | 8.61x | 8.34x | 5.33x | 5.10x |

Ratios below 1 indicate regression. Full rebuild every 16 queries is 4–5x slower. At 64 still slower; at 256 clearly wins. Do NOT infer a universal exact break-even in (64,256): shape, CPU, sorted input, actual mutation distribution and independent index build cost can shift it. Both indexes built in every index arm, conservative overhead. No concurrent lifetime management, no lock/refcount work or allocation generation. In a real translator an immutable index could be cached or incrementally updated; stale index entries must be generation-validated and not access released resources. First measure query count per mutation epoch and live interval overlap; if churn high, range-filtered linear scan can remain best. Incremental index only if actual profiles justify complexity. No claim about runtime FPS.

Run:

```sh
g++ -std=c++17 -O3 -Wall -Wextra -Werror -pedantic experiments/interval-bench.cpp -o interval-bench
./interval-bench --churn > churn.csv
```

## Next gate

Current independent experiments now have Windows software data for ordered partial writes on single and split queues, including negative control, and local CPU data for static/dynamic overlap search. Physical GPU locality/timing and actual upstream CPU profiling remain blocked. Native runner prepared in pass 11; use a real discrete Windows adapter and identical output, no game data required. Further speculative runtime changes are lower priority until data arrives. Do not recover blocked repository or infer hardware speed from WARP. No license clearance or full guest alias/remap proof yet.
