# Active fork audit — pass 3, 2026-12-01

## Scope and pins

Static code and README inspection, not a local gameplay test. Same heads as pass 2: [foxhound 297f58ae](https://github.com/readmet3xt-lab/foxhound/tree/297f58aee64f5141e6601909702ffeaf264565fc), [VIctory-NVIDIA 5fabb46e](https://github.com/trustno1-coder/VIctory-NVIDIA/tree/5fabb46eaf6ed8771321787f8871051abde69b9b). Scope discrete PC GPUs only. Distinguish source defaults from release launcher overrides; do not infer actual configuration from either without logs. Source comments are author claims when they describe measurements. No independently reproduced game results.

## F1: both forks already default to overlapping execution

[foxhound host.rs L2995–3130](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/crates/victory-gpu/src/host.rs#L2995-L3130), [shadow.rs L1240–1263](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/crates/victory-gpu/src/shadow.rs#L1240-L1263). Some comments still say off by default, but actual relay() uses map_or(!cfg!(test), ...) unless kept snapshots. host late_stage() defaults to 3 when relay active, returns 0 if GPU_TIMING set. NVIDIA has same actual relay default [shadow.rs L1753–1774](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/shadow.rs#L1753-L1774), [host.rs L4710–4860](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host.rs#L4710-L4860). Queue calls late path when eligible (foxhound queue.rs L381–386, NVIDIA L496–501); eligibility not universal.

Three stages: keep submissions in flight, merge CPU byte changes under pending GPU writes instead of settling when eligible, then present without draining all prior flights. Relay worker lands results while submitter prepares next work. This is not a hypothetical optimization. In NVIDIA shipped victory.exe relay_copy also enabled per [README L1005–1050](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/README.md#L1005-L1050); separate copy queue fetches results. Do not compare GPU_TIMING runs to normal pipeline throughput without caveat.

Remaining settle boundaries: synchronous internal work, actual host read dependency (copy, fill, texture, movie plane), dirty overlap not mergeable, memory value wait, blocking fence wait, list cap, sweep. [foxhound host.rs L3860–3932](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/crates/victory-gpu/src/host.rs#L3860-L3932). NVIDIA [host.rs L6090–6166](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host.rs#L6090-L6166) additionally identifies READ_KIND and place::forwards; do not propose generic GPU forwarding as absent. NVIDIA options SETTLE_UNLOCKED and SWEEP_AHEAD already exist (off by default); [host.rs L6533–6597](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/host.rs#L6533-L6597) also shows land_before_remap default on, waits only until touching flights land if relay active. This is an existing solution to one generation hazard, not a guarantee of all aliases. Source comments say not game-tested there. README TEAM_FAST and SUBMIT_SPLIT experimental; TEAM_FAST may read a value a frame early. Correctness gate mandatory.

## F2: VRAM placement is already substantially tuned

| Policy (source default unless specified) | foxhound | NVIDIA |
|---|---|---|
| Card copies on | yes | yes |
| Minimum allocation at local budget <=12 GiB | 16 MiB | 0.5 MiB |
| >12 and <20 GiB | 4 MiB | 1 MiB |
| >=20 GiB | 1 MiB | 1 MiB |
| Shipped executable override | not established | 64 KiB per README |
| Max card buffer budget <=12 GiB | 18%, clamped 512–2048 MiB | same |
| Allocator windows >=8 and <=12 GiB | 9%, cap 1024 MiB | same |
| Windows >12 / >=20 GiB | 9%, cap 1024 MiB | 2560 / 5120 MiB |
| Window BAR budget | 0 unless set | 3072/4096 MiB on eligible systems, otherwise 0 |
| Delayed window promotion | not found in inspected shadow.rs | implemented, default off |

Sources: [foxhound shadow.rs L180–266](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/crates/victory-gpu/src/shadow.rs#L180-L266), [L485–562](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/crates/victory-gpu/src/shadow.rs#L485-L562); [NVIDIA shadow.rs L350–433](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/shadow.rs#L350-L433), [L727–785](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/shadow.rs#L727-L785), [L902–960](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/shadow.rs#L902-L960), [NVIDIA README L1085–1092](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/README.md#L1085-L1092). The max budget excludes some before twins and is not total physical VRAM footprint. Allocation can still be refused by room checks. BAR requires driver/hardware feature support.

NVIDIA delayed promotion [shadow.rs L1048–1148](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/shadow.rs#L1048-L1148): eligible read-only windows, used in recent frames, sorted by frames used, at most eight promoted per sweep. Requires only table owns Arc, rechecks identity/ownership before replacing; existing descriptor slots may still reference old L0 copy. No measured improvement in README. Thus adaptive residency is not novel. A potential extension is measured cost per byte (GPU access, change frequency, eviction cost, alias/descriptor coverage) rather than frame frequency; not proven absent elsewhere and no change proposed yet.

## F3: actual evidence of remaining bottlenecks

- [foxhound README L94–131](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/README.md#L94-L131): maintainer says GPU idle ~1/3 during FPS drops, submit thread limits; copying changed buffers 17–25 ms/frame around 8000 draws, light gameplay submit cost 26 ms. Not independently reproduced; framegen, RT state, scene and cap differ from other reports. Relevant to CPU-side dirty-refresh work.
- [NVIDIA shadow.rs L350–407](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/crates/victory-gpu/src/shadow.rs#L350-L407): author reports RTX 5070 Ti Laptop, local budget 11176 MiB, dense city Series X. Lowering minimum card copy from 16 to 0.5 MiB changes scanned bytes 377 -> 14.7 MB/frame and frame time 470.4 -> 188.6 ms, later 480 s soak median 181.2 ms P90 188.4; source comment only. This is moved search work (CPU->GPU), not necessarily reduced PCIe bytes, and not the original 45% claim. Do not generalize to current default or all scenes. foxhound's earlier 3 -> 21–25 FPS author report changes both card copy and window placement; not isolated.
- [NVIDIA README L1176–1189](https://github.com/trustno1-coder/VIctory-NVIDIA/blob/5fabb46eaf6ed8771321787f8871051abde69b9b/README.md#L1176-L1189): removing categories of copy-back gains ~1 FPS in one release but combinations break faces/hair; alias copies matter for skinning. Negative result against blanket skip. No proof that exact demand-driven readback is unhelpful.
- [foxhound README L502](https://github.com/readmet3xt-lab/foxhound/blob/297f58aee64f5141e6601909702ffeaf264565fc/README.md#L502) and NVIDIA README L1020: placed reads experimental, claimed 9–14 ms/frame in early cutscene with visual regressions in 2/4 runs (foxhound); guard added but not default. Example of GPU-side forwarding with specific remaining validation gap.

## Candidate ordering after audit

1. **R1 — measurement of actual dirty-refresh cost on latest fork**: classify bytes examined, CPU memcpy, PCIe transfer, staging allocation, lock contention, GPU compare, readback by allocation type and size. Split actual work from queue waits. Use existing diagnostics first (GPU_TIMING disables overlap; RELAY_TIMING, CARD_BREAKDOWN, WHY_* counters exist), add minimally intrusive event trace only for missing metrics. Do not infer direct CPU hot functions from 17–25 ms report.
2. **R2 — test existing policy knobs before proposing code**: min threshold, local budget, delayed windows, relay copy, selective wait. Compare one variable at a time with release defaults captured; retain visual/correctness gates. Existing mechanisms may remove the observed hotspot. Avoid enabling skip-copy-back or early reads to inflate FPS.
3. **R3 — causal classification of remaining forced readbacks**: distinguish truly CPU-observable from translator-only GPU->CPU->GPU fills, then test forwarding only for the latter and prove dependency/alias order. Existing placed reads and team fast need validation first; no reimplementation. If readback is not on critical path, demote.
4. **R4 — residency policy if remaining evidence supports it**: cost-weighted selection / descriptor rebinding / sparse design; not yet justified by measurements. Account for physical twin overhead, copy amplification, allocation churn, texture eviction, PCIe, correctness. XCL sparse route remains a comparison reference, not a default target for port.
5. Native synthetic benchmark still pending; see measurement-protocol.md. No runtime patch until chosen candidate demonstrates actual gap and independent correctness.

## Remaining unknowns

No cross-fork matched logs, no allocation-level trace, no actual launcher config captured, no complete alias/read visibility audit or license clearance. Original 45% report not located. Missing late.rs returned 404 in both forks; actual logic in host.rs/shadow.rs found. Do not treat absence of filename as missing feature. No new game builds run. 
