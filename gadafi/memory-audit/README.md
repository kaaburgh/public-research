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

Next: trace actual submission and CPU-access paths in XCL and VIctory, verify coverage/fallbacks, then compare shadPS4 readback invariants. See baseline.md and plan.md. No implementation or measurements yet.
