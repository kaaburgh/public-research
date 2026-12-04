# Research plan and hypotheses

Status 2026-12-01: core P0 source map and draft contract recorded; P1 hypotheses refined, initial P2 abstract correctness checks executed. Full P0 coverage and native GPU measurements remain open. Priority order below is provisional and based on observed architecture differences, not guessed game FPS.

## P0 — source-map, correctness contract (core mapped; remaining coverage checks)

Trace each path from guest allocation/commit through GPU address resolution, descriptor creation, buffer aliasing, CPU write detection, upload, GPU write notification, CPU read/fault, readback, fence, release/remap. Pin commits and line anchors. For VIctory compare upstream, #3312 and maintained forks (foxhound, VIctory-NVIDIA) separately. For XCL inspect sparse.rs callers, scatter.rs, real.rs, placements.rs, submission and readback paths; map eligibility, fallbacks and fence lifetimes. Determine what actually runs in supported titles, not just what exists in source. For shadPS4 inspect fault_manager.cpp, page_manager.cpp and scheduler; for Xenia distinguish trace download from general guest CPU visibility. Verify licenses before code reuse.

## P1 — quantify synchronization, ownership, residency

H1: local VRAM mirror eliminates disproportionate remote-access cost. Existing author measurements support H1 in some VIctory configurations; compare only identical semantic output and settings. Falsifier: local backing fails to improve command time in controlled PCIe-dependent synthetic workload.
H2: asynchronous staging and queue-local ordering can recover overlap lost by synchronous #3312 copy lists. XCL provides an implementation reference. Falsifier: no measurable critical-path improvement after matching resource placement and correctness; dependencies truly require serial waits.
H3: lazy readback of GPU-written ranges can remove redundant transfers. Issue #407 claim suggests potential, not verified applicability. Falsifier: actual CPU read dependencies demand prompt return of most written data or fault overhead exceeds saved work.
H4: persistent sparse backing and subpage updates reduce alias duplication, repeated allocation and overwrite of GPU-dirty bytes. Falsifier: mapping/fragmentation overhead or budget pressure dominates, or required alias/format semantics cannot be preserved.
H5: game-specific shader/pass substitution should be evaluated only after universal memory and translation overhead is isolated. Falsifier: specific expensive pass remains the dominant critical path despite correct mature backing/ordering.

## P2 — public synthetic benchmark (no game data)

Create minimal D3D12 harness only after P0 contract. Compare L0, CPU-visible local VRAM if supported, DEFAULT local + synchronous staging, DEFAULT local + async ring. Sweep sequential/random/dependent reads, writes/atomics, dirty fraction, overlapping views, buffer sizes and working-set pressure. Separate upload/copy-back bandwidth, CPU prep, GPU timestamp intervals, fence wait, queue idle, page fault counts, VRAM budget and p50/p95/p99 end-to-end latency. Fixed GPU/driver/PCIe/ReBAR state, warm caches, paired repeated trials, unbounded FPS where applicable. Do not turn summed GPU commands into frame-time estimates without overlap trace.

Correctness gates: byte-exact results; CPU partial write overlapping GPU-written page; aliases; CPU read after GPU write; concurrent submits across queues; decommit/remap with in-flight use; fence wrap/allocator reuse; eviction/re-residency; out-of-budget fallback; texture/buffer alias and partial-page preservation. No optimization claims if reference semantics fail.

## P3 — candidate design / decision

Compare borrowing XCL concepts vs evolving existing VIctory shadow layer. Select narrow reversible change with test coverage, measurable target, explicit rollback. Prefer architecture-independent improvement before game-specific replacement. Only propose implementation after source-map and correctness gate. Game profiling from public author reports can prioritize work but does not replace independent benchmarks. Never acquire or execute untrusted game binaries; no bypass or redistribution.

## Open blockers / limits

No local hardware measurements, no code build, no full call graph, no verified license compatibility, no independent reproduction. No current representative GTA VI profile common to all forks. Original 45% tracking/copy figure still needs a primary source. The upstream PR #3312 remains unmerged at observed snapshot. No conclusions about developer intent or whether a given architecture is optimal on every dGPU.

## Pass 3 refinement — 2026-12-01

See active-forks.md and measurement-protocol.md. Existing late/relay defaults, copy queue, partial wait and delayed placement invalidate several novelty assumptions. R1 residual dirty-refresh and wait attribution, R2 existing configuration A/B, R3 forwarding/readback correctness, R4 residency refinement only if data warrants. P0 active defaults mapped; full alias/visibility and license checks remain; P2 trace accounting fixture validated, native harness not implemented. No actual GPU measurements.

## Pass 4 refinement — 2026-12-01

R1 sampled source paths and recent public profiling evidence recorded in refresh-hotpath.md. R2 reuse existing host write_watched_submission_throughput and host/membench tests; compare ASK_ONCE x FLUSH_SIFT, then review open #3705/#3694/#3958 against pinned current main. #3762 already merged; #4271 shows separate sift can be net negative. Existing timeline includes GPU stamps and dependency summary; independent importer validates fixture only. Native Windows tests and matched trace absent; R1 actual calibrated attribution and R2 execution remain open. R3/R4 unchanged.

## Pass 5 refinement

R2 selected PR overlap audit recorded in pr-overlap.md. #3705 partly superseded; #3694 existing WIDE_CHUNK overlaps grain change but ask-once gap still constant; #3958 mixed evidence and trim correctness risks; #4271 isolate benchmark hunks. CPU matrix runner ready, native execution pending. R3 static wait analysis can proceed independently; no new runtime patch yet.

## Pass 6 refinement

R3 static classification recorded in readback-observability.md. Existing CARD_STEPS, placed copies, census and lazy heuristics mean generic forwarding/skip proposals are not novel. Conservative equivalence baseline needed; reuse existing GPU tests, attribute actual WHY_READ waits, then select candidate. R4 still lower priority pending measurement.

## Pass 7 refinement

R4 source/PR review and strong public PCIe-latency evidence in residency-audit.md. Existing heap-use fix already in main; budget provenance fixes #4145/#4242 overlap, don't duplicate. R4 is a substantial bottleneck on some 8GB rigs but CPU still leads on high-end rigs. Next P2 independent native locality benchmark (no title data), then compare accounting and placement under matched trace. Full P0 alias proof/native tests still open.

## Pass 8 refinement

P2 independent read-only D3D12 locality source implemented in experiments/d3d12-locality; portable oracle compiled/tested Linux. Windows build, validation layer, exact dispatch results and native timing pending. No claim to reproduce #4036 numeric factors. After native validation, extend to transfer/staging and mixed ownership. P0 alias proof and R2 CPU A/B remain open.

## Pass 9 refinement

Prior #849 implements GPU dirty bitmap and reports flat game FPS after severe initial regression corrected. Prefer native P2 locality validation and R2 CPU A/B; subsequent dirty instrumentation experiment only against CARD_COMPARE and relevant fallback/GPU-bound workloads. No new runtime patch yet. XCL delta includes exact query-result write-span fix, no observed backing architecture change. P0 alias/visibility and license gates remain open.

## Pass 10 refinement — 2026-12-02

Windows compile and software D3D12 smoke verified in CI. Native CPU refresh matrix blocked by upstream HTTP 451 and local tooling; independent interval query benchmark validates static search and its regime dependence, not runtime performance. Continue standalone P2 mixed ownership/staging correctness, and native locality only on accessible physical dGPU. No source recovery or workaround. See pass10-validation.md.

## Pass 11 refinement

Single direct queue mixed ownership and fence-retired upload slots validated on WARP. Intentional stale full-page upload reproduced predicted loss. Native locality matrix runner ready, parser tested; next standalone cross-queue dependency tests, then native hardware only. No actual runtime or GPU timing.

## Pass 12 refinement

Cross-queue ordered staging/ownership verified on WARP. Dynamic index rebuild cost measured: no universal benefit, under 16/64-query epochs full linear scan wins; 256/1024 index wins on tested shapes. Native dGPU locality measurements and actual upstream profiling now the key gates; independent alias/remap and independent-resource throughput still open. No speculative runtime patch. See pass12-validation.md.

## Pass 13 refinement — 2026-12-04

Generation and recording-pin lifetime model exercised for independent queue completion schedules. Native placed aliases and independent upload/direct/download pipeline tests added; wait for actual CI evidence before claiming validation. Reserved tile remap, partial overlapping suballocations, actual dGPU timing and upstream profiling remain open. No speculative runtime patch.

## Pass 14 refinement

Portable incremental interval index validated and measured; record actual query/mutation distribution before choosing implementation. No production concurrent/lifetime proof. Native GPU and new Windows CI results still pending. See pass14-validation.md.

Pass 13 CI status now reports success, individual log validation blocked by ReadTimeout. Remaining immediate gates: inspect per-test logs, execute native hardware matrix, obtain authorized workload telemetry for incremental-index cost/lifetime. Further synthetic extensions have diminishing decision value until these gates clear.
