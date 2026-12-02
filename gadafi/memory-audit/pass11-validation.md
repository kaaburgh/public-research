# Pass 11 — partial CPU/GPU writes on Windows WARP, native experiment runner

[CI run 46781451187](https://github.com/kaaburgh/public-research/actions/runs/46781451187), commit de1c47e68c8f2526102bcd13dae3db424df419d9. Windows job 143120421186, logs inspected: 3/3 tests passed, including original 524 CPU checks and 18 locality dispatches. New ownership test:

| staging slots | stale page | dispatches | words checked | differences from correct output | observed pending peak |
|---:|---|---:|---:|---:|---:|
| 1 | no | 24 | 65536 | 0 | 1 |
| 3 | no | 24 | 65536 | 0 | 3 |
| 3 | yes | 24 | 65536 | 224 | 3 |

Each page is 64 KiB, four pages. CPU pre-write dwords [8,32), shader writes [16,80), CPU post-write [72,96); exact ordered overlap result validated by full buffer comparison. Negative variant intentionally uploads stale entire page after shader: the 56 shader-only dwords per page (224 total) are lost. It matches separate predicted stale outcome. Fence-retired upload slot and allocator reuse. Peak 3 means three slot fence values not yet complete as sampled, not proof of actual simultaneous hardware execution. One queue, no guest API, no byte-unaligned writes or separate alias mappings. WARP software, default build, debug layer not explicitly enabled. No GPU performance data.

Native runner `experiments/d3d12-locality/run-locality.py` independently compiled by Python 3.13.5 (`py_compile`) and passed 14 parser/summary fixture checks, including invalid exit, missing completion, software/debug mode, incomplete or duplicate cells, wrong workload, NaN and budget failure. File git hash locally 17414aa0c12813cd8c36f22476487e15c11748a6. No native hardware run. Windows usage after trusted checkout and Release build:

```powershell
python run-locality.py --exe build/Release/locality.exe --output results-01 --adapter 0 --notes "driver/PCIe link/ReBAR/OS/power profile"
```

This first runs native ownership test and small hardware smoke; then 4 working sets x 2 shapes x 2 fresh processes by default (16 matrices, 8 blocks each), with randomized shape order and paired heap comparisons in each process. Optional GPU_UPLOAD must be explicit or explicit skip. Every dispatch has CPU oracle validation. Raw stdout/stderr, executable SHA-256, metadata, per-process ratios and separate COMPLETE marker saved. Notes should include actual adapter name verification, driver/link/ReBAR and build commit. Optional --debug-validation requires Graphics Tools; does not instrument timing arms. Stops at first timeout or invalid result, do not report partial matrix as complete. No driver tuning or external title assets.

Next: extend independent correctness to explicit copy/direct queue dependencies and staging fence lifetimes. Native timings only with actual dGPU. No runtime patch; original upstream remains blocked as recorded in pass10.
