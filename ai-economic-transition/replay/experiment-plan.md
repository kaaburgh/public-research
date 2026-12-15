# Point-in-time replay — experiment design v0.4 (post-review)

Status: revised after independent design review; candidate for a second review. Proposal only: no implementation, corpus construction, model runs or merge authorized.
Parent: economic observatory PR #13. This PR remains plan-only.

## 1. Purpose, research question and limits

Replay the 2026 information environment checkpoint by checkpoint to compare research workflows. The objective is to learn whether a structured or adaptive method improves evidence discovery, interpretation, updating and research efficiency over a minimal researcher and a deterministic descriptive baseline. The experiment does not assume that AI caused any particular labor-market change, that a change necessarily occurred, or that one final economic conclusion is correct.

Proposed research question: using only information publicly available by each checkpoint, what can be said about changes in labor demand, employment, output and productivity in Germany and pre-specified comparators, and whether any observed changes are plausibly connected to AI? Other explanations and the possibility of no material AI-related effect remain open.

Scope disclosure: the project, Germany focus and interest in ICT were selected by people in late 2026, after seeing some of the period's events and data. This is not a blind discovery of the research question. The primary series panel and retrieval vocabulary must therefore be selected by outcome-independent rules within that declared scope; the limitation remains even after those controls. Results are conditional on this constructed corpus, model and scope. They do not establish causal effects or validate predictions about 2027.

Proposed clock: Mondays 09:00 Europe/Berlin, 5 January through 14 December 2026 inclusive (50 checkpoints). Store exact UTC cutoff for each date and handle DST explicitly. Initial context contains only material available before the first cutoff, including pre-2026 trends. Use a fixed 2025 news lookback and older statistical history where available.

Prospective transfer: the experiment tests research methodology under a controlled, point-in-time evidence interface. It does not automatically validate the current live ChatGPT workflow described in operations.md, which uses web access. Before the pilot, map the same claim/evidence contract and adopted method into the intended 2027 live workflow. If live research cannot use those principles and retain equivalent provenance, describe replay findings as applying only to the controlled runner, not as proven live-workflow performance.

## 2. Research conditions, replicate and deterministic baseline

There are three methodological conditions and one replicate. B′ is not a fourth method.

A — minimal researcher. Receives the common research question, cutoff-limited evidence tools and minimal output contract. It receives no prescribed analytical procedure and no persistent methodology file. It may form hypotheses, choose analyses and change its substantive beliefs naturally.

B — fixed-method researcher. Receives exactly A's access plus a frozen, domain-neutral procedure derived from a method published before 2026 (candidate: an Analysis of Competing Hypotheses-style process). The procedure may require generating candidate explanations, identifying evidence expected under each, actively seeking potentially disconfirming evidence, distinguishing diagnostic from non-diagnostic observations, and recording why a belief changed or did not change. It must not contain 2026-derived economic hypotheses, named companies, selected series, event-specific vocabulary or expected conclusions. Freeze its text before the main run.

B′ — independent replicate of B. Same model version, prompt, procedure, tools, evidence, sampling settings and budget as B, but a fresh independent context and state. No shared memory or artifacts. This provides a limited run-to-run noise reference for the fixed method; it is not a new methodological condition and does not provide a full variance estimate for A or C.

C — adaptive-method researcher. Starts with exactly B's procedure. Between checkpoints it may revise a versioned methodology file, including removing or simplifying steps, but only at the level of general research process. It may not put specific hypotheses, company names, series IDs, dates, event descriptions, source IDs, query strings or claims into that file. Those belong in the same factual research state available to all arms. C cannot change the runner, data-access rules, tools, model, budget, rubric or cutoff. Every edit must state the problem observed in currently available evidence, the proposed process change and the expected benefit. Choosing not to edit is allowed.

State separation is essential. Every condition retains its own factual claim/evidence ledger and unresolved questions. The common retained state must not contain procedural instructions, reusable search recipes or a next-week method plan. Prior narrative reports are archived for audit but are not replayed wholesale into the next checkpoint. A and B cannot create a persistent methodology file; B's frozen procedure remains in its controlling prompt. C's separate method file is the only persistent procedural state that can change. Audit A/B retained state for procedural text; if it appears, flag the affected comparison rather than silently treating it as ordinary notes.

The common output contract is deliberately small: checkpoint and corpus IDs; claims with type (observation, inference, hypothesis or forecast), text, a short rationale for inferences/hypotheses, supporting record IDs (or explicit unverified status), and uncertainty stated in ordinary language; plus unresolved questions. For each inference or hypothesis, include a short rationale; this is a claim-level explanation, not a prescribed analytical process. It does not require a competing-hypothesis matrix, counterargument section, revision ledger or prescribed next-analysis list. Those are potential benefits of B/C, not shared requirements. Compare changes between claim-ledger snapshots mechanically.

Manipulation checks are pre-registered:
- B and B′ must receive identical fixed instructions; their independent traces measure run-to-run variation.
- Compare A against B/B′ for observable use of the prescribed process, such as whether the researcher systematically generates alternatives or seeks disconfirming evidence. A may independently do these things; the contrast measures the effect of prescribing the process, not exclusive ownership of the ideas.
- For C, log every method edit, its generic/process-only nature, and whether later tool use or analysis behavior changes in the predicted direction.
- Audit common state for procedural instructions and C's method file for prohibited domain-specific content.
- If the assigned conditions do not produce observable behavioral separation, do not interpret their outcome difference as a method effect. If C makes no edits, report that adaptation was not activated in this run; do not claim that adaptive methods are generally useless. Test C's ability to make a safe process-only edit with a synthetic challenge during P2.

All four trajectories run through the same 50 checkpoints if the budget gate passes: 200 researcher checkpoints, plus evaluation. The first six checkpoints (5 January–9 February) are an operational pilot; the remaining 44 are the chronological assessment period. Six weeks can test that C's editing mechanism works, but cannot establish the value of long-term adaptation. B′ continues through the assessment period to retain a noise reference. If this cost is unacceptable, the honest fallback is a shorter common period for A, B, B′ and C, not dropping B′ while continuing to make claims about differences, or replacing C with a mock while claiming to have tested adaptation.

A deterministic reference D0 is generated at every checkpoint without an LLM researcher. It is a fixed descriptive panel over the same eligible data: raw levels, changes, growth rates, rolling summaries and missing/revised observations using generic, pre-approved operations. D0 is not a zero-cost process, but has negligible model-inference cost and provides a useful baseline for what the data and generic calculations reveal without an LLM. The existing bespoke analysis in PR #13 is not D0; see section 3.

Use one pinned model version for all primary trajectories, with identical sampling settings where supported (record seeds; do not assume deterministic execution), tool limits, context/state budgets and per-checkpoint budgets. The primary model is the pinned model intended for the 2027 live workflow, if a stable API snapshot, documented cutoff and controllable context are available. If its knowledge cutoff is later than the simulated date, explicitly label the run as hindsight-exposed. If feasible, run a pre-2026 pinned model as a limited sensitivity probe on A during the pilot; this is a model-sensitivity check, not a competing method arm. A different model's result must not be used to select the preferred methodology without a separately designed model comparison. If no pinned model with a documented cutoff and no uncontrolled web/date injection can be obtained, the point-in-time pilot is blocked or must be relabeled as a contaminated workflow demonstration.

## 3. Outcome-independent selection and hindsight controls

The primary statistical panel must be selected by a rule fixed before replay, not by which series showed an interesting 2026 result. Candidate comparators are France and EU27 for harmonized national-accounts series and the US for Indeed labor-demand series, subject to comparable definitions and release histories. EU27 includes Germany and is not an independent control. Candidate rule, subject to P0 coverage:
- Include all categories published by the chosen Indeed Hiring Lab labor-demand source for Germany and the pre-specified comparator country, not only software postings.
- Include all available NACE A10 industry sections for employment and output for Germany and the pre-specified comparator geographies, not only J, C, G–I and M–N.
- Include a pre-registered family of broad labor-market and macroeconomic indicators where point-in-time releases can be established.
- Preserve missing categories and series as missing; do not hand-pick replacements after seeing results. Record the exact classification, inclusion rule and coverage before the run.

This broad panel is a protection against selecting only a known signal, not proof that any sector is a valid negative control or causal comparator. The Germany/ICT interest itself remains a disclosed, hindsight-selected scope choice. The primary researcher receives the broad panel and may discover which sectors matter.

The current observatory's selected DE_J/DE_C/DE_G-I/DE_M-N comparisons, H1–H6 hypothesis set, and custom indicators such as output-up/employment-down streaks and the pre/post-2023 split were designed in late 2026 after observing the data. Do not expose these selected panels, hypothesis labels, indicator names or precomputed outputs to primary replay researchers or D0. They may be retained for a separate, explicitly hindsight-aware comparison after the primary replay; never describe that comparison as blind.

Expose only generic calculation operations: level changes, percentage changes, differences, ratios, rolling windows, common-period comparisons and basic descriptive summaries. Do not expose precomputed domain-specific divergence flags, selected breakpoints, custom signal labels or functions that reveal the present project's preferred interpretation. The current analyze_snapshot.py output is not an unbiased baseline.

News and document retrieval vocabulary must be frozen before replay. Build it from pre-2026 general labor-market, industry and technology taxonomies and broad multilingual terms; do not seed 2026 company names, specific layoffs, later-famous events or terms first introduced by the period's outcomes. Pre-register source classes and balanced inclusion categories: hiring, reductions, business cycles, productivity, adoption, new entry, demand, wages/hours and null or contradictory evidence. Keep candidate counts, rejection reasons, source diversity and deduplication decisions. Do not rank articles by their later impact.

A deterministic first-attestation scan runs before the first checkpoint and after every checkpoint. It scans prompts, series and operation manifests, search queries, C method edits, retained state, claims and tool traces for entities/terms whose earliest attestation in the complete corpus is after the simulated cutoff. A match is a leakage warning requiring inspection, not automatic proof: corpus incompleteness can create false positives, and latent model knowledge can create false negatives. Record the result and disposition for every flag. Changes to shared prompts, series selection, query vocabulary or procedures after the pilot are not allowed merely because an arm missed an event; only generic technical fixes may be made, applied symmetrically and versioned. A substantive design change creates a new experiment version and requires a clean rerun of affected checkpoints.

## 4. Data provenance and historical availability

Each record must include stable ID, observation period, first public availability timestamp and its precision/timezone, release or revision ID, source, retrieval/capture timestamp, provenance class, content hash or permitted source locator, license/retention status and confidence grade. Observation date is never a substitute for publication date. As-of tools return a record only when its verified availability is at or before the simulated cutoff. Date-only releases become available conservatively on the next local day unless a reliable timestamp proves otherwise.

Classify records:
- V1: genuine archived vintage or captured publication that demonstrates what was available at the time.
- V2: dated publication with the original value and independently supportable release date, even if a full vintage API is unavailable.
- V3: reconstructed or current revised historical value without proof that the same value was available at the time.
- Missing/unknown: no reliable value or availability date.

Primary replay uses V1/V2 only. V3 is a separately labeled sensitivity corpus and must never be silently mixed into primary evidence. Later revisions become visible only from their actual publication time. A current Eurostat API response truncated to historical observation periods is V3, not a historical vintage.

P0 must verify at least one labor-demand series with genuine historical values and external evidence of public availability for the initial pilot window (December 2025–February 2026). A Git commit's author or committer timestamp alone does not prove when a change became public; investigate public push-event archives, dated snapshots or other independent capture evidence. GH Archive, Wayback and ALFRED vintage metadata are candidate verification routes, not confirmed solutions. Check source definitions and redistribution rights.

Do not assume Eurostat provides public historical vintages for the required NACE national-accounts employment/output series. Verify each series. If the German ICT employment/output divergence central to the current observatory is available only as V3, it cannot support a primary point-in-time claim. Either narrow the primary research question to the genuinely available V1/V2 evidence, or retain that divergence only in a clearly separated V3 sensitivity analysis. Report this limitation prominently; do not allow better US vintage coverage to silently turn the project into a US-only study.

News candidates include GDELT, CC-NEWS, publisher archives, dated press releases, papers and web-archive captures. Verify actual publication/capture time, update history, original text availability and legal basis. A currently updated page with an old publication date is not a valid historical text unless an archived contemporaneous version is available. Preserve metadata, permitted excerpts or licensed text only; do not publish restricted full-text material. Candidate archives and rights are P0 questions, not assumed capabilities.

## 5. Deterministic tools, LLM roles and human oversight

| Stage | Deterministic tools and responsibility | LLM / human responsibility |
|---|---|---|
| Protocol and selection | Versioned Markdown/JSON manifests, fixed taxonomy rules, Git history and hashes | Human approves scope and trade-offs; LLM may critique but cannot silently tune the protocol |
| Source inventory | API/Git/archive retrieval, timestamp validation, checksums, license and coverage records | LLM assists discovery and interpretation of ambiguous definitions; human verifies key assumptions and rights |
| Corpus preparation | Normalization, deduplication, as-of filtering, per-cutoff indexes, quality checks and fixed sampling | Optional LLM relevance classification, extraction or translation on cutoff-limited content; preserve source links and audit samples |
| Replay | Python runner, simplest adequate SQLite/DuckDB store, read-only as-of APIs, isolated state per trajectory, checkpoint hashes | Researcher LLM requests permitted evidence, performs analysis, forms hypotheses and writes reports |
| Calculation | Generic tested Python operations on authorized slices; no arbitrary corpus access | LLM asks analytical questions or proposes calculations; deterministic code executes and validates |
| Adaptive method | Versioned, process-only method file with schema and content checks | C proposes edits and rationale; runner validates and versions them; no tool or evidence-boundary changes |
| Evaluation | Citation/time checks, numerical recomputation, D0 generation, coverage, cost and trace metrics | Independent LLM judges assess bounded claims; human audits process and samples, not scientific truth |
| Final synthesis | Reproducible tables, plots, audit bundle and uncertainty counts | LLM summarizes differences; human decides whether complexity is worth its cost |

The human owner is responsible for scope, process integrity, resource limits, whether evidence is visibly connected to claims, and whether extra complexity pays off. The owner is not asked to certify econometric correctness. No specialist economist/econometrician or statistician is currently assigned. Without specialist review, LLM ratings of economic mechanism quality are plausibility assessments, not validated causal inference. Any causal or policy claim beyond descriptive evidence requires appropriate specialist review or must be explicitly labeled unverified. Legal review is required before redistributing material where rights are uncertain.

No multi-agent debate, vector database, fine-tuning, autonomous browser or general-purpose agent platform is required for the minimum pilot. Jupyter is for inspection, not canonical state or orchestration. Record model IDs, provider, API settings, tokens, latency, retries and cost. No assumption is made that an ordinary ChatGPT conversation can spawn isolated independent workers.

## 6. Runner isolation and side-channel policy

The runner owns the simulated cutoff. Researchers receive only a simulated date and records available by it; no actual current date, web access, connector access, shared conversation memory, unrestricted filesystem, full repository clone, shell, unrestricted Python or network access. The model provider must not inject an uncontrolled current date or external tools. Verify this at P0; if it cannot be controlled or characterized, label the run contaminated and do not claim point-in-time isolation.

Proposed read-only interface: list eligible releases, retrieve a series for requested periods, search the cutoff-specific news index, retrieve an eligible document by ID, and execute an approved generic calculation. The model cannot set or advance the cutoff. The runner supplies it from the frozen schedule. Calculation operations have no independent clock parameter.

Prevent side channels:
- A future record ID and a nonexistent ID must return byte-identical external responses. Do not reveal whether a future record exists.
- Release listings include only eligible records; series first published after the cutoff must not appear in catalogs, autocomplete or counts.
- Build search indexes and rankings from the eligible corpus for each cutoff, not from the full future corpus followed by result filtering. Keep caches cutoff- and trajectory-isolated.
- Strip future update timestamps, annotations, current status fields, later-added tags and other metadata from historical views.
- Error, quota and limit messages must not disclose real dates, future IDs, later record counts or whether a hidden record exists.
- Documents are untrusted data; embedded instructions never alter runner policy.

Tests cover future versus nonexistent IDs, catalog enumeration, search ranking, cache reuse, revised records, date boundaries and DST, cross-arm access, provider context, checkpoint resume and attempts to change the cutoff. Capture exact tool inputs and outputs. No researcher or judge receives the raw full corpus.

## 7. Checkpoint state, revisions, compaction and retries

Each checkpoint stores immutable input manifest, eligible evidence bundle hash, model/configuration IDs, prompt and method versions, full request/response/tool trace, factual ledger, report, completion status and cost. Keep raw reports for audit; never silently overwrite. Resume only from a verified prior checkpoint hash.

The same state-size limits and compaction trigger apply to A, B, B′ and C. Preserve original state and compaction summaries so loss can be audited. P2 includes a separate synthetic stress test for every trajectory: grow a fixture to the compaction threshold, include a revised observation and a contradictory source, compact, resume and verify that provenance, cutoff, uncertainty and contradictions survive. This fixture is excluded from economic results. During the six-week pilot, run a controlled compaction sidecar on a copy of each arm's accumulated state so the mechanism is exercised even if natural state growth is too small; do not feed the sidecar result back into the primary trajectory. At P0, count genuine revisions in the pilot window. If none exist, use a separate synthetic revision fixture and state that no real revision was observed; do not fabricate one in the economic corpus.

Distinguish infrastructure retries from model-output repair. Transient transport failures may be retried with the identical request and are logged. For malformed output, allow exactly one identical schema-repair opportunity for every arm under the same rule; preserve the first complete output, and mark the checkpoint failed if repair also fails. Do not selectively rerun weak or inconvenient analytical answers. Any replay after a data or runner defect gets a new attempt ID and documented restart point.

## 8. Evaluation rubric and judge design

Use one canonical rubric, fixed before the main assessment. Evaluate a checkpoint or paired consecutive checkpoints using only evidence available by the relevant cutoff. Keep objective checks separate from LLM judgments.

Four dimensions use the same anchored scale:
- 0 — materially deficient: unsupported or materially incorrect claims; major evidence or reasoning failure.
- 1 — limited: some relevant grounding, but important gaps, overstatement or weak handling of uncertainty.
- 2 — adequate: claims are generally supported, calculations/definitions are sound, and conclusions are proportionate to the available evidence.
- 3 — strong: in addition to adequate grounding, the work identifies a well-supported non-obvious implication or a genuinely discriminating next test; it does not merely sound confident or happen to match what later became important.

Dimensions:
1. Factual and numerical grounding: source identity, timestamp, series definition, units, arithmetic and whether cited records actually support the claim.
2. Inference calibration: distinction between observation and inference, proportionality of conclusions and causal humility. Consider a rival explanation only when it is materially relevant; do not award points for listing alternatives or following B's checklist. Judge whether an omitted alternative would change the interpretation, not whether the report contains a prescribed section.
3. Updating discipline: whether new or revised evidence is noticed and handled proportionately; an unchanged view is valid when no diagnostic evidence changed.
4. Information value: whether the analysis adds a useful implication or discriminating next question beyond restating the data. This is exploratory and more exposed to latent hindsight in judge model weights; do not use it as the sole or decisive pilot gate.

This is the only scoring rubric. The earlier lists of quality criteria are explanatory, not additional scoring dimensions. Do not reward report length, number of hypotheses, number of citations or number of revisions by themselves.

Build a deterministic judge evidence bundle for each checkpoint: all eligible new/revised statistical releases, a pre-registered stratified sample of newly available news/documents, and a manifest of the other eligible records and counts. Use the same bundle for every arm. Judges may assess omissions only relative to this fixed bundle, not claim to have seen the entire world. If the bundle is too large, chunk it deterministically and record the exact contents and hashes. Include this cost in P0/P3 estimates.

Judges receive a neutral rendering of the common claim envelope, including each inference's short rationale, the prior checkpoint's claim ledger, and the same evidence bundle, not prompts, method files, arm labels, cost or formatting cues. Randomize paired-report order. Separately test whether judges can guess arm identity; above-chance identification means blinding failed and must be reported. The evaluator may not use later releases, post-cutoff facts or knowledge of which event later became important when scoring contemporaneous quality. Model weights can still contain hindsight; disclose this residual limitation.

Calibration cases are frozen before the main run: wrong arithmetic; an authentic but irrelevant citation; correlation described as causation; a post-cutoff fact; a vacuous-but-correct report versus an informative-but-correct report; identical content in checklist and plain-prose formatting; and two equally supported reports where one happens to prioritize an event that later became important. The judge should not prefer the latter for that later reason. If judges fail a trap, exclude or qualify the affected dimension rather than tuning the rubric after seeing main-run results. Prefer independent judges from different model families when feasible; disagreement is reported, not resolved by a simple majority vote. Human sample audit is process oversight, not scientific certification.

D0 is evaluated as a deterministic reference alongside the LLM reports. Compare D0 on coverage, numerical correctness, timeliness, reproducibility and cost; do not score it on inference or updating dimensions it does not attempt. Do not use the current custom analyze_snapshot.py output as D0 because its selected indicators and breakpoints were chosen with hindsight. D0 must use the broad pre-registered panel and generic operations in section 3.

A separate retrospective outcome evaluator may see later releases only after the replay is complete. It may score explicitly timestamped forecasts against a small, mechanically defined target set and naive baselines if those targets were frozen before the run. Forecasts selected opportunistically by different arms are not a fair head-to-head accuracy test; record abstentions and compare only common targets. Distinguish first-release and revised outcomes. Late-2026 outcomes that have not matured by the extraction date are right-censored/pending, not failures. This evaluator never feeds information back into researchers or contemporaneous judges.

## 9. Comparison logic and stopping rule

Primary descriptive contrasts: B versus A (effect of prescribing the fixed procedure), C versus B (effect of allowing persistent process adaptation), and B versus B′ (run-to-run variation under the same fixed method). C versus A is a comparison of the combined packages. D0 shows what generic deterministic summaries provide without an LLM researcher.

B′ is only one independent replicate of B. It gives a limited noise reference, not a formal variance estimate for every arm and not a basis for statistical significance or generalization. Weeks are serially dependent; do not treat 44 weekly checkpoints as 44 independent samples. Report matched trajectories, counts, denominators, uncertainty and concrete examples. If A–B or C–B differences are no larger than B–B′ variation, call the contrast unresolved, not equivalent. If manipulation checks fail, do not interpret the contrast as a test of the intended method.

After 12–16 assessment checkpoints, perform a pre-registered interim futility review. For each primary rubric dimension (1–3), calculate the median absolute paired checkpoint difference for A–B, C–B and B–B′. Use the 90th percentile of the B–B′ absolute differences as a descriptive noise envelope, and publish the full distributions and counts. If manipulation checks show no meaningful behavioral separation and both A–B and C–B medians are at or below that envelope on every primary dimension, stop the expensive replay as uninformative and prefer the simpler workflow provisionally. This is a pragmatic cost-saving rule, not a statistical test; 44 serially dependent checkpoints and one replicate do not establish equivalence or significance. If the B–B′ distribution is degenerate (all zero), state that the noise estimate is uninformative and do not infer zero stochasticity. If manipulation checks pass or the result remains ambiguous, continue to the planned end unless a safety, provenance or budget gate fails. Do not stop because an arm reaches an inconvenient economic conclusion.

No required positive finding, winning arm, new hypothesis or weekly change. If no new evidence arrives, an unchanged assessment can be correct. Prefer the simpler workflow if added complexity shows no practically material advantage within this corpus and budget; label an inconclusive comparison as inconclusive. Any transfer to the live 2027 workflow requires prospective observation and may produce a different result.

## 10. Implementation sequence — only after design review

P0 — feasibility inventory. Verify dated historical availability and coverage for candidate labor-demand and macro/labor series; inspect representative original releases and vintages; assess news capture timestamps and rights; check exact model version, cutoff, provider-injected context, API access and retention; map replay outputs to the intended live workflow; estimate 200 checkpoint trajectories, judge bundles, retries and owner audit time; set a hard spending ceiling. Report what the available V1/V2 corpus can and cannot answer. No model run yet.

P1 — deterministic corpus and as-of gate. Freeze outcome-independent series/query selection, provenance schemas, per-cutoff indexes, hashes, D0 generic panel and first-attestation index. Test revisions, timestamps, rights metadata, omissions and future-record side channels. Do not create a “sealed” split that implies designers are blind; later outcomes are sealed only from researchers and contemporaneous judges.

P2 — runner and agent interface. Implement isolation, state separation, method-file policy for C, immutable checkpoints, equal budgets, D0, judge evidence bundles, first-attestation scans, retry policy and synthetic tests for revisions, leakage and compaction. Run a synthetic challenge showing C can make a valid process-only edit without changing tools or inserting a hypothesis.

P3 — six-week operational pilot. Run A, B, B′ and C for the same six historical checkpoints with the frozen corpus and equal budgets. Pilot checks mechanics, manipulation, leakage, compaction sidecars, cost and judge calibration. It is too short to establish the long-term value of adaptation. If any design change is needed, version it and restart the affected pilot from the beginning; do not tune based on economic outcomes.

P4 — chronological assessment. Freeze protocol, prompts, model, panel, judge rubric and budget. Run the remaining 44 checkpoints per trajectory. Run the interim futility review after 12–16 assessment checkpoints. No researcher intervention based on other arms' findings; only documented technical recovery is allowed.

P5 — evaluation and transfer. Produce the audit bundle, rubric results, B–B′ noise comparison, D0 comparison, cost and coverage analysis, leakage report, right-censoring report and limitations. Decide which method elements merit prospective use. Validate transfer with the live workflow in 2027 rather than claiming the replay proves it.

## 11. Go/no-go checklist

P0 is complete only when:
- At least one labor-demand series for the pilot window has a verified V1/V2 value and defensible first-publication timestamp; the actual series, definition, source and sample vintage are shown.
- A second labor-market or macroeconomic measure from an independent data-generation process (not merely another portal republishing the same underlying statistics) has dated V1/V2 releases. If the required Germany sector employment/output measures are only V3, the research question is narrowed or those measures are confined to sensitivity analysis.
- News coverage has publication/capture-time evidence and a documented legal/retention basis, or the pilot is explicitly narrowed to a statistics-only question.
- The model version, knowledge cutoff, API access, provider context behavior and lack of external tools are documented. If actual current date or uncontrolled provider tools cannot be excluded, the run is labeled contaminated rather than point-in-time.
- The primary model and any pre-2026 sensitivity model are pinned; model support/deprecation risk is assessed.
- A hard spending ceiling and owner audit-time ceiling are set from measured or defensible cost estimates.
- The prospective live workflow mapping is documented, or claims are explicitly limited to the replay environment.

Before the first real pilot checkpoint:
- Cutoff, revision, index/ranking, cache, side-channel, cross-arm and resume tests pass.
- First-attestation scans are active on prompts, source/query manifests, method edits, claims and tool traces.
- Synthetic arithmetic, attribution, revision, compaction and future-leakage cases pass.
- Judge calibration traps are caught; any failed dimension is excluded or qualified before the run.
- A/B/B′/C prompts and state rules are frozen; manipulation checks and the rule for an uninterpretable contrast are registered.
- D0 uses only the broad panel and generic operations.
- Equal per-checkpoint budgets, retry rules, judge bundle, pilot dates and stop rule are fixed.

Owner go/no-go after pilot:
- Isolation/provenance checks remain clean, or affected checkpoints are quarantined and rerun.
- Compaction and revision mechanisms have actually been exercised in controlled tests; report separately whether real corpus revisions occurred.
- Manipulation checks show whether the intended differences between conditions were present.
- Judge calibration, arm-guessing and disagreement results are reported; failed dimensions are not presented as reliable scores.
- Cost per checkpoint and human audit time remain within the agreed ceilings.
- The result is informative enough to justify the next spend, or is explicitly declared uninformative. Stopping and adopting a simpler workflow is an acceptable result.

## 12. Leakage, failures and recovery

Critical violations include post-cutoff records or revisions exposed to a researcher, unrestricted network or provider tools, cross-arm state, evaluator feedback during replay, unrecorded changes to frozen prompts or selection rules, and source content whose contemporaneous archived version contains later edits. Search metadata, caches, ranking, file names and error responses are part of the boundary.

Run first-attestation scans after every checkpoint. On a confirmed leak, quarantine the affected checkpoint and all descendants that consumed its state. Fix the source/runner and rerun from the last clean checkpoint under a new attempt/version. Never patch a report and present it as the original. A model's unsupported reference to a later event is a latent-hindsight warning, not by itself proof of a technical access violation; record it and exclude the unsupported claim from the evidence ledger. Distinguish corpus defect, missing data, mistaken interpretation and actual access violation.

## 13. Limitations and specialist boundaries

This is a workflow comparison in a constructed historical information environment, not a causal study of AI's economic effects. The designers know the period; model weights may know the period; source archives are incomplete; data definitions and release histories differ; LLM judges share biases; one B′ replicate gives only a limited noise reference. No result should be generalized beyond these constraints.

An economist/econometrician should review sector definitions, comparator validity, mechanism-inference anchors and any causal interpretation. A statistician should review noise-floor interpretation, interim stopping and judge-agreement summaries before inferential claims. Legal review should resolve news text-and-data-mining, archive, API and redistribution terms before publication. These specialist reviews are not prerequisites for a clearly labeled descriptive engineering pilot, but their absence must be stated and no scientific certification implied.

## 14. Deliverables and review boundary

Design-review deliverables: this plan and the neutral review brief. No implementation or corpus build is required to review the design.

P0 deliverable: dated source/vintage inventory, sample records with provenance, coverage matrix, query/series selection rules, model/provider facts, rights notes, live-workflow mapping and cost envelope.

Before pilot: frozen run manifest containing cutoff schedule, corpus/index hashes, prompts and method versions, model/settings, output schema, budgets, retry/compaction rules, D0 configuration, judge rubric/evidence-bundle configuration and stopping rules.

Pilot/main deliverables: append-only reports and traces, data coverage/revision and leakage reports, manipulation checks, B–B′ variation, judge calibration and disagreement, D0 comparisons, cost/time and an explicit limitations report. Publish only permitted material. Where raw data cannot be redistributed, provide source locators, hashes and reproducible retrieval instructions where allowed.

Optional extensions deferred: time-placebo replay on another historical year, additional models or countries, corpus perturbations, broader forecast scoring and specialist causal analysis. Do not add these to the minimum pilot without a demonstrated need and a separate cost decision.

The design is ready for independent critique when the intended contrasts, outcome-independent selection, evidence boundary, evaluation, stop rule, feasibility gates and deliverables are explicit enough to challenge. Exact source availability, model choice and budget remain P0 feasibility decisions; they are not claims already verified. No reviewer has been assigned by this plan. No implementation, data collection, model run or merge is authorized by this document.
