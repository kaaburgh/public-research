# F1 CFD economics and accelerator regulation

Research baseline: 2026-12-14. Working research, not a finished publication. All amounts are illustrative unless explicitly sourced.

## Questions
1. How do CPU and GPU CFD compare on equal workload, accuracy, cost, energy and regulatory TDP?
2. How do the old AUh restrictions and new 2028 nominal power restrictions change economic incentives and competitive balance?
3. What resources are spent on CPU solver optimization, and how much is incremental because GPU offload was prohibited?
4. Which developments could spill over into industrial HPC?

## Start here
- [Evidence and sources](sources.md): primary sources, limits, and leads.
- [Methodology](methodology.md): definitions, assumptions, baseline calculations, corrections, research plan.
- [Benchmark data](data/benchmarks.csv): four matched configurations, reported times; TDP and rates explicitly tagged separately.
- [Scenario parameters](data/scenarios.json): editable economics and regulation assumptions.
- [Python model](model.py), [tests](test_model.py), [notebook](analysis.ipynb).
- [Initial findings and prior estimates](findings.md): reconstructed discussion, not independently verified team spending.

Run from this directory: `python3 model.py` and `python3 -m unittest -v`. Notebook requires Jupyter but the core model uses only the Python standard library. Run notebook from this directory.

No figures are measurements of actual F1 team budgets. Do not equate fixed iteration timings with converged solutions or manufacturer TDP with measured wall power. Preserve provenance and classify every new input as observed, specification, assumption or derived. Avoid double-counting labor or commercial licenses. Keep financial and sporting regulatory constraints distinct.

Next: validate prices and hardware host configuration; obtain modern CPU/Blackwell matched benchmarks; verify exact FIA TDPL and annual shut-down constraints; estimate staffing by team from multiple independent records; build on-prem TCO and sensitivity analysis; only then estimate the counterfactual.