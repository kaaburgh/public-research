# Measurement protocol — pass 3

Purpose: decide which residual architectural cost merits a change rather than repeating an existing feature. Native benchmark requires Windows/D3D12-capable discrete GPU host; not available in this session. No proprietary inputs or untrusted execution. Independent synthetic workloads and public logs only.

## Experiment matrix

Start with matched synthetic D3D12 workload and a known-good reference, GPU default heaps plus sync staging. Compare L0, GPU_UPLOAD if supported and valid for requested access, DEFAULT sync, DEFAULT async. Validate capabilities and legal resource states; unsupported route is SKIP, never silently map to another route. Sweep dependency chains vs independent reads, atomics, dirty sizes 64 B/4 KiB/64 KiB, overlapping ranges, staging pressure, consumer queue count. Keep bytes and output identical. Separate CPU->GPU uploads, GPU->CPU readback, and GPU-only copies. Include read-only, GPU-written and mixed ownership cases. No timing claims without real GPU timestamps.

For public fork evidence first record exact commit/config/driver/local DXGI budget vs physical VRAM, OS, CPU, GPU, resolution, RT, draws, scene duration, warm cache, cap and frame generation. No acquisition of game files. Treat author benchmarks as such. Collect uncapped actual render frame time (not displayed/generated FPS) and correctness status. A/B one factor at a time: placement threshold and budget, then delayed promotion, then relay/copy configuration, then scoped settle. Randomized paired run order, at least 5 pairs after warmup, report medians and p95 with raw runs; expand if variance obscures effect. Never mix diagnostic timing mode with release timings in a paired comparison. Report skipped draw/dispatch counters, output equality for synthetic test, visual deviations for public reports.

## Trace schema (proposed neutral interchange)

Frame windows [start,end] in one calibrated monotonic clock domain (microseconds). Event: kind gpu/cpu/wait, start,end; add queue ID, thread ID, submission ID, allocation ID/generation, logical byte range, reason, producer/fence ID/value, transfer direction and byte counts where known. GPU timestamp calibration required; if unavailable, keep GPU intervals separate. Distinguish queue executing from CPU waiting, and physical GPU engines (one union for device occupancy, per queue separately). Report wait reasons as overlapping intervals, not additive frame costs. CPU work vs blocked waiting should be separate per thread. Unresolved event gaps are unknown, not zero.

For dependency-chain attribution reconstruct DAG from submit, queue order, fences and actual CPU observation. A time union is not a DAG or a counterfactual speedup. Report total occupied and idle windows, CPU/GPU overlap, wait union and reason unions, then identify causal waits at frame completion. Correctly handle work spanning multiple frames, no arbitrary global sum of per-frame durations. Critical path only when dependencies and clocks are known. Prioritize reductions in p50/p95 actual completion times.

## Correctness gate

Byte oracle, disjoint and same-chunk writes, read-after-GPU-write at legal synchronization, repeated same-value stores, alias remap while work in flight, failed queue signal and allocator/ring exhaustion, old descriptor references after promotion, budget pressure. Require byte-exact results for synthetic workloads. Changes that skip work or expose earlier values fail equivalence. Diagnostic picture checks alone not proof of correctness.

## First trace accounting self-test

The dependency-free experiments/trace-accounting.mjs is a minimal interval-union accounting self-test, not a parser for fork logs or a benchmark. It demonstrates why overlapping waits and overlapping queues cannot be added as independent frame costs. This version only validates the synthetic fixture and clips it to a frame. Next implement parser when real trace schema/logs are available, and separately the native D3D12 harness. No performance estimates from this fixture.
