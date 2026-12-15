# Methodology v0.2

## Competing hypotheses
H1: pandemic overhiring normalization; expect openings and employment to converge toward pre-pandemic trend.
H2: cyclical weakness; expect employment and real output to broadly co-move, with lags.
H3: AI-related substitution; expect hiring, hours or headcount to decline relative to real output, especially in exposed tasks. This is NOT identified by a simple correlation.
H4: demographics and exit packages hide unemployment through retirement, labour-force exits or delayed registration.
H5: lower prices, entry and new demand offset displacement. Track new firms, real consumption and employment in other sectors.
H6: demand spillover from labour-income loss into less AI-exposed sectors; distinguish from independent recession or trade shocks.

## Measures
Separate occupation (ICT workers in any industry) from industry (information/communication includes non-ICT jobs). Separate social-insurance employment, total employment, registered unemployment and survey unemployment. Separate stocks (employees, unemployed, openings) from flows (hires, separations, transitions). Track labour force participation by age, hours, real wages, payroll, real GVA, productivity, employee compensation and operating surplus. Track median unemployment duration and exits to employment, not only the unemployment rate.
Company events must distinguish planned reductions, offers, signed agreements, actual departures and net headcount changes; avoid double counting subsidiaries or different vintages. Altersteilzeit is not necessarily immediate retirement. Unknown counts are null, never zero. Abfindung is not ALG I. Do not assume all departures are unemployed or AI-caused.

## Signals
Quarterly output/headcount divergence: comparable industry, geography and YoY period; real output per worker growth = (1+real GVA growth)/(1+employment growth)-1. It is not output per hour. A positive divergence is a candidate signal, not causal proof. Require persistence over four quarters for a stronger descriptive signal; no calibrated alert threshold yet.
Track vacancies by country and occupation, BA hiring/unemployment transitions, IAB hours, Destatis real GVA and labour share, age-specific participation, firm births/deaths. Compare matched sectors and countries and pre-2020 trends; account for interest rates, offshoring, sector mix, EV transition, demand and demographics. Use adoption timing or exposure with pretrend checks for causal analysis; distinguish selection from treatment.
Record model autonomy benchmark changes separately. Human time horizon at 50% success is not calendar autonomy or managerial reliability. Track real-world cost, error rates, human interventions, independent acceptance and repeated operation; no version/date prediction.

## Provenance
Each observation: country, scope, period, metric, value, unit, source_id, vintage (retrieval date), note. Keep source publication date when known and separate it from retrieval date; provisional values can change. Add revised vintages rather than replacing originals. Never splice series with different coverage or seasonal adjustments. Preserve raw snapshots where redistribution is allowed; otherwise keep URL, date and checksum/derived values. FRED live downloads are not historical vintage data. ALFRED is a candidate for historical vintages.
Next ingestion: BA monthly occupation data and flows, Destatis quarterly GVA and employment, IAB hours, Eurostat labour force survey, US BLS/JOLTS. Validate each source before automation. Start with manual/reviewed commits; scheduled workflow and data retention policy to be implemented after validating endpoints.

See [hypothesis protocol](hypothesis-protocol.md) for discriminating evidence, comparator design and weekly ledger. Freshness budgets are conservative lag thresholds, not exact calendars: 21 days for Indeed, 75 for monthly unemployment, 155 for quarterly national accounts. Explicit quality states flag missing, stale, invalid and gapped data. Shared series_config defines comparable coverage; validate actual release schedules before tightening thresholds. Eurostat and Destatis often share underlying statistics, so agreement is a transcription/definition check, not independent corroboration.
