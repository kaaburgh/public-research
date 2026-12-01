# R2 — reuse existing test and trace infrastructure

## Existing benchmarks (verified in pinned NVIDIA source)

1. [host.rs L19020–19066](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host.rs#L19020-L19066): write_watched_submission_throughput. 4096 PAGE spans, 1/8 changed each iteration, 8 warmups/64 samples; wide 8 flushes vs small 64. Checks first byte in each source/destination span after each submission. This is a real CPU refresh-path microbenchmark, not GPU or byte-exact full-page oracle. Fresh process per config.
2. [host/membench.rs L1–94](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host/membench.rs#L1-L94) and [L324–392](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host/membench.rs#L324-L392): real title API vtables, graphics and compute queues, fence, CPU writes, buffer copies, 8 MiB source/4 MiB destination/32 MiB big buffer, eight 4 MiB windows. Root views exercised but NOT actual draws/dispatches, texture/descriptor/indirect/pipeline or thin paths. [L697–744](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host/membench.rs#L697-L744) steady state 60 warm/240 measured frames, min 8 ms pace, quiescence, memory growth/scratch retention asserts. If no host GPU, prints nothing measured and returns success: classify SKIP, never pass. [L845–900](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host/membench.rs#L845-L900) two pressure/reclaim/regrow cycles with byte equality for 32 MiB big buffer. Existing benchmark designed for retention, not unbiased throughput because of pacing. Preserve it; add independent unpaced metric only in a dedicated benchmark revision.

## Proposed matrix (not executed)

Windows PowerShell, review and build pinned source first, no game inputs. Use documented existing CPU test:

```powershell
$env:VICTORY_LIGHT_REFRESH = '1'
$env:VICTORY_WIDE_REFRESH = '1'
$env:VICTORY_NEW_BATCH = '0'
$env:VICTORY_WIDE_THREADS = '3'
$env:VICTORY_ASK_ONCE = '1'
$env:VICTORY_FLUSH_SIFT = '1'
cargo test --locked --release -p victory-gpu --lib write_watched_submission_throughput -- --ignored --nocapture
```

Record exact baseline commit, compile features, CPU affinity, clock, worker count, OS, power state, all VICTORY_* overrides. Use isolated process/env; vary ASK_ONCE {0,1} x FLUSH_SIFT {0,1} first, at least 6 randomized paired process blocks; wide/small outputs separately. Verify actual route, not just flags. Repeat worker counts 1/3/5. For mixed ownership fixture use reviewed #4271 benchmark-only head/diff; compare like fixture against same code. PR #3694 knobs are not assumed present at baseline. Test proposed changes one at a time; compare same inputs, correctness and all-page oracle before game claims. Raw per-sample output would require extending benchmark; existing print gives median and p95 only. Use per-process medians for paired comparison, not fabricated pooled samples.

For memory residency use existing ignored test as documented in its source, e.g. cargo test --locked --release -p victory-gpu --lib memory_bench_steady_state -- --ignored --nocapture, separately pressure/regrow test. Check actual test count and GPU probe; test filters and feature flags may vary. Record allocation class totals, capacity, memory budget and byte checks. Separate raw D3D12 dependent-read/atomic benchmark still needed to answer pure PCIe locality questions. Do not confuse memory retention test with shader benchmark.

## Existing timeline and new import tool

[timeline.rs L1–29](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/timeline.rs#L1-L29) diagnostics-only on Windows, records spans, waits/wakes, long kernel calls and GPU submission timestamps. [report.rs L705–800](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/timeline/report.rs#L705-L800) emits actual Chrome traceEvents, complete X spans, instant frame-end markers, wait args.what, GPU pid=1 tid=0 submission names. GPU spans without stamps omitted. [L802–825](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/timeline/report.rs#L802-L825) lost count only in companion text and log. Existing report also builds a dependency chain; inspect it first rather than reinventing attribution. Capture with normal async route (not GPU_TIMING, which disables it), verify instrumentation overhead against uninstrumented matched run.

Independent importer experiments/trace-import.mjs consumes this actual format (not generic Chrome traces). Node 18+:
```
node experiments/trace-import.mjs --self-test
node experiments/trace-import.mjs trace.json trace.txt > summary.json
```
It clips intervals between consecutive frame-end markers, excludes first/last partial capture, groups by thread and event category/name, unions nested/overlapping spans and waits, reports recorded GPU submission union but does not infer idle, utilization or critical path. No real trace available here; self-test uses authored fixture matching exporter schema. Companion text optional; loss warnings and count mismatches reported. Frame coverage unproven even with equal counts. Complexity O(frames*events) plus group sorting; suitable for short capture, not large continuous recording. No original runtime code copied.

## Pass 9 test-build check

Historical missing card_pass capture arguments reported in #4242 are already supplied in the two inspected test calls at pinned 5fabb46e host.rs L20310–20350. No duplicate fix needed there. Full native test compilation remains unverified.
