# v0.3.3: diagnostic run checklist

Follow-up to PR #9. Scope deliberately limited to N1, N2, integration of reviewer tests and mutation runner repair. No new architectural review is required before attempting the real-ROM diagnostic run.

1. Run the seven unittest modules and the updated mutation runner with pinned historical inputs when feasible. Read TEST_RESULTS.md; do not assume prior-version runs apply.
2. Confirm role-local internal errors retain their stage/stream/offset/lineage and are not classified as firmware invalidity. Confirm one missing target never masks a measured historical refutation.
3. Use the exact ROM identities in profile.json. Execute pilot.py and preserve the receipt, including failures and stdout fallback. Inspect diagnostics for each role separately; internal checker errors need code debugging, not a firmware diagnosis.
4. If extraction succeeds, compare all six SHA-256 values with the pinned independent A75/phase-A values. Report P2-47_by_target, P2-47_full, scope, all blocked predicates and differential gate separately. Do not relax checks to obtain PASS.
5. Publish real-run receipt and relevant logs in a separate branch/PR; keep prior branches untouched. Prioritize real blockers over new format support or further synthetic architecture cycles.
