# GPU memory architecture audit — discrete PC GPUs

Started 2026-12-01. Independent technical subproject of Gadafi; not an hourly monitoring cycle. Russian research notes, original identifiers and English source titles. Parent public-source and asset policy applies. No game binaries/assets, bypass instructions or untrusted execution. Scope: PC with discrete GPU; the separate shared-memory APU research is explicitly excluded.

## Goal

Identify architectural overhead in Xbox Series compatibility layers and compare mature buffer/memory managers. Establish whether reusable patterns, rather than game-specific patches, remove bottlenecks first. Do not equate correctness or speed of different games and incomplete renderers. No direct code port until license compatibility, ownership and invariants are reviewed.

## Durable files

- baseline.md: pinned first-pass evidence and caveats; extend with dated evidence, preserve corrections.
- plan.md: hypotheses, work order, falsification criteria and measurements.
- Future: source-map.md (function-level call graph), experiments/ (synthetic harness and reproducible results), decisions.md (architecture tradeoffs). Do not create empty placeholders.

## Current conclusion

XCL already implements a sparse local-VRAM mirror and asynchronous staging on its sparse-buffer route. This directly counters the hypothesis that all GTA VI compatibility layers started with the same inefficient model. XCL is the closest candidate reference for VIctory (Rust/D3D12 and Xbox Series semantics); shadPS4 and Xenia are independent design references, not presumed drop-in replacements. No proof of end-to-end equivalence or measured performance superiority.

Pass 2 (2026-12-01): see [source-map.md](source-map.md) for verified core call paths, fork differences and correction of the upstream GPU_UPLOAD assumption; [decisions.md](decisions.md) for the draft contract and ordered candidate changes; [experiments](experiments/) for the executed abstract correctness model. P0 core paths mapped, remaining default-route/alias/read visibility checks; P1 candidate design advanced, P2 abstract correctness preparation started. No native GPU benchmark or runtime patch yet.

Pass 3 (2026-12-01): [active-forks.md](active-forks.md) audits actual overlap and placement defaults, existing adaptive residency and residual stalls. [measurement-protocol.md](measurement-protocol.md) specifies controlled follow-up experiments; trace-accounting self-test executed. Next R1: obtain allocation-level evidence from public logs or instrument a controlled synthetic trace, then R2 existing policy A/B. Full P0 correctness/alias coverage and native hardware results remain open.

Pass 4 (2026-12-01): [refresh-hotpath.md](refresh-hotpath.md) localizes remaining CPU refresh work and records public issue/PR evidence, including negative results; [existing-benchmarks.md](existing-benchmarks.md) reuses the actual CPU/GPU synthetic tests and timeline, with an independent trace importer and 15 fixture checks. Next: R2 controlled CPU benchmark / PR overlap review, then R3 trace-based wait attribution. No hardware run.

Pass 5: [pr-overlap.md](pr-overlap.md) compares selected proposed fixes with pinned main; [run-refresh-matrix.mjs](experiments/run-refresh-matrix.mjs) prepares randomized controlled native CPU comparison (parser/planner tests passed, native run pending). R2 static review advanced; next actual benchmark or R3 static wait analysis.

Pass 6: [readback-observability.md](readback-observability.md) classifies remaining waits, existing forwarding and the correctness limits of current lazy compare/census. R3 source review advanced; runtime evidence and R2 native measurements remain open.

Pass 7: [residency-audit.md](residency-audit.md) records measured PCIe-dependent mesh stalls, current placement policy, existing heap-use fix and overlapping budget-accounting PRs. R4 static review completed for sampled paths; native validation remains pending.

Pass 8: [independent locality benchmark](experiments/d3d12-locality/README.md) implements first P2 native read-only comparison and portable CPU oracle (524 checks passed on Linux). Windows source is not compiled or measured yet.

Pass 9: [dirty-bitmap-audit.md](dirty-bitmap-audit.md) records closed/unmerged #849, its major synthetic gains and negative/flat game A/B, plus current XCL delta and historical test-build correction. Do not duplicate generic dirty instrumentation before calibrated evidence.

Pass 10: [validation and overlap-query experiment](pass10-validation.md). Windows build and 18 WARP dispatches passed in CI; independent CPU interval search benchmark executed and raw results saved. Upstream VIctory-NVIDIA returned HTTP 451 (DMCA); no native upstream test or workaround. Physical GPU measurements remain open.

Pass 11: [partial-write validation](pass11-validation.md) passed 3 Windows CTest tests including intentional stale-page negative control, and native locality runner parser passed 14 checks. Actual hardware run remains pending.

Pass 12: [cross-queue and dynamic index validation](pass12-validation.md) passed Windows software CI including both queue variants, and 32,768 exact dynamic overlap checks plus 432 measured CPU samples. Frequent rebuild reverses index advantage. Native discrete GPU and upstream R2 remain unavailable.

Pass 13: [retirement contract and new native test source](pass13-validation.md). Exhaustive independent queue interleavings and generation/recording-pin checks executed; placed aliases and three-queue independent pipeline source added, new CI result not yet observed.

Pass 14: [incremental range index experiment](pass14-validation.md) compares linear, rebuilt sorted and incremental treap on 36 scenarios (972 measured samples, 73,728 exact query checks; sanitizers passed). Incremental update reduces rebuild cost, but rare-update sorted rebuild remains competitive. Not a runtime benchmark.

Pass 13 CI follow-up: [run 47239881683](https://github.com/kaaburgh/public-research/actions/runs/47239881683) reports aggregate success for 79e1622; detailed jobs/logs timed out. No verified per-test output or native performance.
