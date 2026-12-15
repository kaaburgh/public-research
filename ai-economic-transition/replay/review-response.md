# Response to independent design review — v0.3

Reviewed submission: PR #14, plan v0.3, commit c24fa9880c19.
Disposition: the substantive blockers were accepted and the plan was revised to v0.4. This document records decisions; it is not a claim that the revised design has been independently validated.

## Blockers

| Finding | Disposition | Change in v0.4 |
|---|---|---|
| B1 — A/B/C contrasts can dissolve through shared notes and an over-structured common question | Accepted | Reduced the common question/output contract; factual state excludes persistent procedures; A/B have no method file; C alone can edit a process-only method file; added manipulation checks and a rule not to interpret a contrast without observable separation. |
| B2 — no run-to-run noise floor | Accepted | Added B′, an independent replicate of B, across the full schedule. It is a replicate, not a fourth method. Four trajectories mean 200 researcher checkpoints. This is a limited noise reference, not formal variance estimation. |
| B3 — hindsight in series, query and calculation design | Accepted | Primary panel uses outcome-independent classification rules across all available categories/sectors; generic calculation operations only; current H1–H6, selected sector panels and bespoke divergence indicators are excluded from primary researchers and D0. The project's late-2026 scope choice is disclosed. First-attestation scans run on design artifacts and every checkpoint. |
| B4 — rubric rewards error avoidance, has no strong anchor or deterministic baseline, and may leak hindsight | Accepted | One canonical four-dimension rubric with a strong anchor; neutral claim rendering; deterministic D0; fixed judge evidence bundle; arm-guessing and calibration tests; information-value scoring is exploratory and cannot be decisive. |
| B5 — six-week pilot can pass without exercising revisions or compaction | Accepted | Added a per-arm compaction sidecar and synthetic revision/contradiction stress tests, separated from economic results. P0 counts actual pilot-window revisions and reports if none exist. |

## Material improvements

| Finding | Disposition | Change in v0.4 |
|---|---|---|
| M1 — interface side channels | Accepted | Future/nonexistent IDs must be indistinguishable; cutoff-specific catalogs and indexes; strip later metadata; generic errors and no clock parameter in calculations. |
| M2 — hindsight in post-pilot changes | Accepted | Shared research design is frozen; only symmetric generic technical fixes are allowed. Outcome-driven method changes create a new experiment version and require reruns. |
| M3 — n=1 makes the stopping rule uninformative | Accepted | B′ supplies a limited noise reference; added an interim futility review after 12–16 assessment checkpoints. No significance or equivalence claims. |
| M4 — replay/live workflow transfer unclear | Accepted | Explicitly limits replay claims to the controlled runner unless the same claim/evidence contract and adopted method are mapped to the 2027 live workflow. |
| M5 — model choice changes the question | Accepted | Primary model is the pinned model intended for live use, only if cutoff and provider context can be characterized; optional pre-2026 sensitivity probe. If provider date/tools cannot be controlled, label as contaminated or block point-in-time claims. |
| M6 — judge evidence bundle may exceed context | Accepted | Deterministic, hashed bundle of new/revised releases, fixed stratified news sample and remaining-record manifest; same for all arms; cost included. |
| M7 — retry policy ambiguous | Accepted | Separate transport retries from one uniform schema-repair attempt; preserve first complete output and log all attempts. |
| M8 — leakage scan only after full run | Accepted | First-attestation scan after every checkpoint and on prompts, selection rules, method edits, claims and traces. |
| M9 — owner go/no-go vague | Accepted | Added explicit P0, pre-pilot and post-pilot checklists, cost/audit ceilings and an acceptable stop outcome. |
| M10 — C tool scope and “sealed split” unclear | Accepted | C cannot change tools or evidence rules. Removed any implication that designers are blind; later outcomes are withheld only from researchers and contemporaneous judges. Added right-censoring for immature late-2026 outcomes. |

## P0 facts and specialist questions

The reviewer correctly distinguished design objections from feasibility facts. GH Archive, Wayback, ALFRED vintage metadata, CC-NEWS/GDELT, Eurostat vintages and Destatis sector releases remain candidate routes, not verified sources. P0 must demonstrate actual public availability and legal retention before any source is promoted to V1/V2. If the central German sector employment/output series is only V3, the primary question must be narrowed or that series kept in a separate sensitivity corpus.

No specialist economist, econometrician, statistician or legal reviewer has been assigned. The plan now explicitly prohibits presenting LLM plausibility ratings as validated causal inference. Specialist review is required before causal or policy claims or uncertain redistribution.

## Deliberately deferred

A time-placebo year, extra countries/models, corpus perturbations and broad forecast scoring remain optional. They would add cost before the minimum experiment has demonstrated a need. The plan keeps one B′ replicate as a limited noise reference; it does not claim that this is enough for statistical inference across all arms.

## Remaining uncertainty

The review itself did not verify candidate external archives or measure model latent knowledge. v0.4 turns these into P0 tests and explicit limitations. The revised plan should receive another independent critique before implementation; this response does not self-certify the changes.


## Final clarification after response drafting

- The common claim contract now carries a short rationale for each inference/hypothesis so judges can assess reasoning without seeing arm-specific report formatting or method prompts.
- The judge bundle includes the prior checkpoint ledger as well as the current evidence delta; this supports a fair update-discipline assessment. D0 is compared on descriptive coverage, correctness, timeliness and cost, not on inference dimensions it does not attempt.
- The interim futility rule now defines its descriptive noise envelope (90th percentile of B–B′ absolute paired differences) and explicitly handles a degenerate zero-variation replicate. This is not a significance test.
- Comparator candidates and the distinction between EU27 and an independent control are explicit.

- The inference-calibration anchor now explicitly scores substantive proportionality, not checklist compliance or the mere number of rival explanations, avoiding a rubric that mechanically rewards B's prescribed format.


# Response to second independent review — v0.4 → v0.5

Reviewed submission: [second review](https://github.com/kaaburgh/public-research/pull/14#pullrequestreview-6350085203) on f51d82b. All two blockers and six material findings have a disposition. Plan changes are proposals, not implemented tests or externally verified results.

| Finding | Disposition | v0.5 resolution |
|---|---|---|
| N-B1 — biased futility statistic and incorrect stop logic | Accepted | §2, §9, §11: signed matched wins/losses/ties, net-win share and supplementary signed mean, same statistic for B/B′ reference with a one-count margin, fixed judge aggregation, fixed 16-week look, minimum 12 matched weeks, failed manipulation is redesign/stop, not futility. B without positive evidence can stop despite behavioral separation. C has separate activation/exposure gate and bounded extension; no claim of equivalence or significance. |
| N-B2 — safe non-answers and vacuous D0 comparison | Accepted | §8–9, §11: dimension-specific anchors, NA/coverage reporting, explicit evidence-verified material increment over D0 (not mere novelty/repetition), D0 plus light reading as a real fallback, calibration and decision gates. No novelty bonus on grounding/updating. |
| N-M1 — C edits can reintroduce hindsight | Accepted | §2: audit-only rationale with eligible record IDs actually accessed by C, generic file separate, human review of all edits before activation without coaching, quarantine rejected edits; preserve verbatim where permitted. Does not prove no latent hindsight. |
| N-M2 — pre-2026 probe on A alone measures wrong contrast | Accepted with qualification | §2: optional paired A/B probe (12 extra checkpoints) and sealed attention diagnostic; post-cutoff weights expected in primary run. Cross-model differences may reflect capability, not just hindsight. |
| N-M3 — transfer not testable | Accepted | §1, §10: map all candidate methods before pilot; propose broad-panel prospective lane, existing curated layer outside validation, ten live weeks against A and/or D0 under same evidence/metric contract with captured provenance. No live changes authorized. |
| N-M4 — largest spend gated by vague judgment | Accepted | §11: explicit P4 prerequisites (clean isolation, exercised mechanisms, both fixed replicates separate, calibrated decision metrics, projected costs/engineering/owner time within ceilings, D0 opportunity/value). No automatic full-year spend or discretionary bypass. |
| N-M5 — engineering cost and unnecessary infrastructure | Accepted | §3, §5–6, §10: cutoff-first Boolean retrieval ordered by time; one local store, simple n-gram scan, defer BM25 and NER; estimate P1/P2 engineering and maintenance as well as model and audit cost. |
| N-M6 — claim identity | Accepted | §2: stable local claim IDs, optional supersedes, explicit withdrawals, reference validation, semantic checks distinct from mechanical identity. |

Minor/optional: fixed sample rerating separates some judge variance; France/US selection disclosed as hindsight-exposed; C's procedure uses the same instruction/state ceiling; compaction sidecar has protected-ledger/resume pass criteria and spot check; curated layer at most a labeled demo, not decision input.

Decisions not directly dictated by the review: retain four primary trajectories but default to one calibrated judge with diagnostic rerating, use a 16-assessment-week interim (one optional four-week C exposure extension), a signed net-win heuristic with one-count margin, and provisional six-week manipulation thresholds. These are engineering defaults, not established statistical thresholds; request targeted critique/statistician review before freezing. Use a ten-week prospective check. The stricter D0 gate does not require an AI effect, but avoids spending on LLMs that add no supported material information. P0 source availability, provider behavior, rights, actual costs and specialist review remain unverified. No build, execution or merge has been authorized.

Additional consistency check: C's interim decision now uses the pre-specified window after its second accepted edit and the same-week B/B′ reference; earlier C weeks remain in the descriptive trajectory. The B−A interim decision uses the full fixed 16 weeks. Both signed net-win and directional win-share comparisons are required so a balanced but high-disagreement replicate does not masquerade as zero noise. The short C window is a continuation screen, not proof of benefit. These are explicit provisional engineering choices.
