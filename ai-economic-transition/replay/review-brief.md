# Review brief — independent critique of point-in-time replay v0.4

Review experiment-plan.md and review-response.md as a design proposal, not an implementation. The prior v0.3 review identified arm-confound, no-noise-floor, designer-hindsight, rubric/baseline and pilot-exercise blockers; v0.4 claims to address them. Check whether the revisions actually do so, and identify any new contradictions or overengineering.

Focus especially on:
- Whether A, B, B′ and C now measure interpretable differences; whether the shared state and common output contract still leak procedure; whether one B′ replicate is useful enough for its cost.
- Whether the outcome-independent broad panel and generic calculations genuinely reduce hindsight, and whether excluding the existing bespoke analyzer makes the experiment answer a useful question.
- Whether D0, the single rubric, neutral claim rendering, judge evidence bundle, calibration cases and arm-guessing test reduce evaluation bias without rewarding verbosity or merely safe non-answers.
- Whether the six-week operational pilot plus compaction sidecars and revision fixtures exercise the required mechanisms; whether the 12–16 checkpoint futility rule is defensible.
- Whether model/provider date context, source availability, vintage integrity, search indexes and legal constraints are handled realistically.
- Whether the stated transfer to the 2027 live workflow is testable and whether the owner go/no-go checklist is usable by a non-specialist.

Return findings grouped as blockers before pilot, material improvements, and optional extensions. For each, provide the exact section, failure mechanism, concrete counterexample/test and proportional fix. Distinguish design defects from P0 facts that require external verification. State where specialist review is essential. Do not assume a correct economic conclusion. Do not implement, run, or merge anything.
