# AI economic transition — early warning observatory

Started 2026-12-14. Germany first; US comparison where comparable. The objective is to detect structural changes in employment, income distribution and business economics before headline unemployment moves, not to predict an AGI release date.

## Run

Python 3.11+; no dependencies for the initial scripts.
```sh
cd ai-economic-transition
python -m unittest discover -s tests
python scripts/analyze.py
python scripts/fetch_fred.py --as-of 2026-12-14
```
Use the actual retrieval date for a live fetch; historical vintage retrieval is NOT implemented. The script refuses past/future retrieval labels. The notebook uses the same analysis module. Open it with Jupyter from this directory.

- data/observations.csv: dated, source-linked initial observations (not a complete time series).
- data/company_events.json: reported exit mechanisms and counts, with scope and status.
- data/sources.csv: source catalog.
- data/pending_claims.json: discussion claims requiring source verification, excluded from calculations.
- data/raw/: immutable dated FRED snapshots created by the collector (commit snapshots through review).
- methodology.md: definitions, hypotheses, signals and confounders.
- findings/2026-12-14.md: initial evidence and limits.

No private information. Preserve release/vintage history; no silent overwrites. Scheduled collection is not yet enabled; see methodology for next ingestion steps.
