# Architecture decisions and correctness contract — draft 1

## Decision 1: baseline selection precedes optimization

Early VIctory main is useful to isolate architectural flaws, not the current performance target. Compare pinned upstream + #3312, foxhound, VIctory-NVIDIA and XCL on matched workload. Forks already have late execution and local backing routes. Do not implement asynchronous submit from scratch on an obsolete fork. No external runtime repository selected for modification.

## Decision 2: separate residency from coherency and execution ordering

Track logical allocation ID, generation, alias group, CPU/GPU valid bytes, dirty ownership, readback visibility frontier, per-queue completion receipts, and staging lifetime. GPU reads must see last ordered CPU or GPU writes. GPU writes survive CPU uploads outside explicitly CPU-owned bytes. CPU reads after a guest-defined synchronization point must see latest ordered GPU writes. Same-value CPU store is still a store; a hash of observed memory is not a write log. Guest unsynchronized overlapping accesses are out of scope until semantics are determined; disjoint byte writes still require safe handling if merged transfers widen them.

A 64-byte changed-chunk scheme is safe only when untouched bytes in the transferred chunk are known current, exclusively CPU-owned, or merged against correct GPU data. Never copy a stale entire page to fix a partial write. A synchronous readback can preserve ownership on rare mixed ranges; optimize hot exclusively GPU-owned data first. Generation token must survive alias/remap and be checked at publication; never reuse backing or staging until every referencing fence has retired. Queue IDs and fence values must not be conflated across generations. On signal failure after submission, fail closed, do not reclaim untracked work. No arbitrary timeout may be used as proof of GPU completion.

## Candidate order (P1, hypothesis not speed result)

1. Audit actual fork defaults and hot shadow allocation classes; prioritize GPU-heavy buffers still remote and eliminate repeated remote reads before making changes to engine algorithms.
2. On PR #3312 style path, replace synchronous upload wait with fence-retired staging ring and ordered GPU queue dependency; keep CPU readback conservative initially. If commands share a queue, use queue order rather than redundant CPU wait, respecting resource states and lifetime. Preserve global lock until snapshots/dirty records become submission-owned. XCL is reference for queue wait rollback and ring backpressure, not source to copy blindly.
3. Narrow readback to proven GPU-written ranges and actual guest visibility boundaries. Do not defer across an observable CPU read. Evaluate same-value/partial-chunk cases, guest fence ordering, shader writes through aliases, remap and readback publication races.
4. Only then assess migrating shadow architecture toward persistent sparse backing; higher implementation risk and potential residency/fragmentation overhead. Compare against mature current forks rather than historical upstream.

## P1 measurement interpretation

Issue #3425's later stack reports ~50.7 ms copy-back, 23.9 ms refresh, ~14 ms waited copy lists; eliminating the latter alone does not establish a 60 FPS path. Its diagnostic command times and wall times differ, and overlap changes. The 96% overwritten-before-CPU-read claim in #407 is a lead to test, not a transfer savings estimate. Record total bytes, duplicate bytes, changed bytes, GPU-written bytes actually observed by CPU, waits by reason, fence completion and queue occupancy. Compare identical semantics and scenes with cap disabled or headroom observable. No measured improvement from this audit yet.

## P2 gate and first artifact

The independently authored model in experiments/coherency-model.mjs is a deliberately small, sequential byte oracle; it demonstrates why two generic optimization assumptions are insufficient, and tests generation and lifetime rules. It is not a model of every XCL path, nor an actual emulator, driver, native benchmark, or proof of a defect in a project. No hardware timings. Run: node experiments/coherency-model.mjs from this directory. Native D3D12 test next: implement four backing variants, explicit byte masks or conservative ownership, paired GPU timestamps, fence/ring pressure, correctness tests before performance. Retain the full P0 gate for actual runtime changes.

## Pass 3 update (supersedes candidate order where applicable)

Both active VIctory forks default to late stage 3 via relay (normal build). NVIDIA shipped defaults include relay copy and lower card-copy threshold; delayed window placement exists (off). Therefore prioritize residual dirty refresh and actual wait attribution; test existing knobs before modifying runtime. See active-forks.md for evidence and measurement-protocol.md for gates. Do not label forwarding, async or adaptive promotion as novel without further code review. No blanket copy-back skip: reported face/hair corruption. No implementation target selected.

## Pass 4 update

Do not duplicate existing native memory/refresh harness or timeline. Focus on mode-dependent no-op filtering and current PR overlap before proposing new code. Author-reported #4248/#4430 support residual CPU refresh lead; #4007/#2719 identify separate paging/guard regimes. #3762 merged; #4271 benchmark-only negative result, #3705 matched replay candidate, #3694 synthetic candidate, #3958 weaker separate captures. See refresh-hotpath.md and existing-benchmarks.md. Native test execution pending; no optimization claim from independent trace fixture.

## Pass 5 update

Selected PRs overlap active main in important ways; prefer existing baseline knobs and narrow remaining hunks, not wholesale adoption. Reusable mark arrays, isolated ask-once gap, single-page copy path and compact per-flight range reuse are candidate experiments, not measured gains. Early dirty-page trimming must preserve original reference across recheck. See pr-overlap.md.

## Pass 6 update

Do not treat lazy hot/sweep or static omitted range lists as correct demand-read coherence. Source explicitly admits stale/lost-byte cases; release launcher enables lazy compare/narrow. Existing exact forwarding guarded by dependency and alias checks is preferred. See readback-observability.md; no reproduced defect or new measured speedup.

## Pass 7 update

Do not treat allocated class as physical residency or lower memory usage as speedup. #4036 establishes PCIe-dependent reads as a strong bottleneck on one 8GB workload; current main already counts heap-held windows. Correct accounting before policy tuning (#4145/#4242), isolate existing mapped idle/room changes (#3889), preserve texture quality. Cost-based placement remains a hypothesis, not a measured improvement. See residency-audit.md.

## Pass 8 update

Independent locality benchmark isolates read patterns on DEFAULT, CUSTOM L0 and optional GPU_UPLOAD. It excludes title data, compares byte-exact results and records paired samples, no native performance claims. Native validation first; no migration-policy implementation before evidence.

## Pass 9 update

Do not duplicate #849. A dirty bitmap neither supplies the future write footprint nor proves byte ownership; per-lane remote atomics can be prohibitively expensive. Author A/B skipped ~92% clean card pieces without FPS gain on a CPU-bound scene. Native locality and CPU refresh measurements remain the highest actionable validation gates. See dirty-bitmap-audit.md.

## Pass 10 update

Standalone Windows WARP smoke passes, not a substitute for hardware. Interval tree excels with long aliases/sparse queries; sorted prefix scan excels dense/broad cases. Rebuild and lifetime costs must be included before choosing an index. No runtime patch; upstream access 451 is an explicit blocker. See pass10-validation.md.

## Pass 11 update

Real D3D12 software execution confirms exact partial uploads preserve ordered shader writes; stale full-page upload loses 224 words in controlled fixture. The test is not a general alias or concurrency proof. Fence lifetime and queue order explicit, cross-queue next. See pass11-validation.md.

## Pass 12 update

Two-queue fence-retired staging fixture preserves exact ordered data, deliberate stale uploads still lose the expected 224 dwords. Index full rebuild is worse than scan at high churn; require real query/mutation telemetry before selection. No inference of physical overlap or gameplay FPS from these tests. See pass12-validation.md.

## Pass 13 update

Retired backing cannot be reclaimed while unsubmitted recording pins remain or any independent queue use is incomplete. Generation protects lookups, not GPU resource lifetime. Transitive retirement fence only valid if it covers all queues. Model counterexamples saved; native tests not yet verified. See pass13-validation.md.

## Pass 14 update

Full rebuild negative result is not a general index failure: independent incremental treap wins over scan on all 36 synthetic scenarios including initial construction, but sorted rebuild wins at sparse mutation epochs. Need actual workload and concurrent lifetime tests before selecting. See pass14-validation.md.
