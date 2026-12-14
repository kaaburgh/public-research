# Methodology and open questions

## Units and comparison
For fixed workload with runtime t seconds: speedup = baseline t/t; resource-hours = number of charged devices or physical cores * t/3600. Rental cost = resource-hours * rate, only if provider actually offers equivalent hardware and topology at that rate. Compare identical physics, precision, mesh, initialization, convergence criteria and outputs; fixed iterations are only a throughput proxy.

Device TDP-hours = device nominal kW * t/3600. Regulatory proxy additionally includes CPU host TDP for GPU. Neither measures real energy. True energy = integral of wall power over time; include host, memory, networking and PUE consistently. For 2028 FIA compliance use TDPL and actual nominated resources, not the proxy.

Independent-job capacity = floor(cap / group regulatory kW) * 86400/t, before utilization, downtime, geometry quota, queue, meshing, postprocessing. Fractional jobs/day = long-run average. Paid time and productive utilization differ; 8760 is an illustrative upper bound, not an actual legal schedule. Cloud capacity contracted concurrently matters, not just hours consumed.

CPU old regulation: AUh = cores * time_h * configured GHz (verify reporting and exclusions); 6M baseline per period, six periods; championship multiplier 0.70 to 1.15. 2028: 125 kW cap, CPU plus weighted non-CPU TDP, Y=1 in published table; geometry coefficient persists. Separate geometry counts from runs. Check AI scope and pending amendments separately.

## Economics
Rental excludes licenses, storage, network and people. Benchmark comparison at public proxy rates is not an actual quote. On-prem TCO extension: annualized purchase + financing + rack/power/cooling + maintenance + personnel + software; divide by productive hours, then multiply by workload resources. Use actual node prices, depreciation, residual value, electricity, PUE, utilization. Do not multiply GPU rate by CPU cores included in rental; test minimum instance sizes.

Solver budget = FTE * fully loaded annual GBP cost + incremental test compute + external services/tools. FTE is time allocation not headcount. Avoid overlapping HPC/CFD departments; solver budget is a subset, not an addition to total CFD budget. No separate FIA financial CFD cap established; general cap is only a scale check, not an allocation estimate. UK and USD cap scenarios are not interchangeable without explicit FX and rule year.

Causal estimand: actual CPU optimization expenditure minus counterfactual CPU optimization expenditure under GPU permission and comparable computational scarcity. It is not necessarily equal to total solver optimization, and could include offsetting GPU R&D. A hypothetical attributable fraction is sensitivity only; leave default unknown. Separately estimate total HPC R&D spending and spillovers. No confidence interval from assumed low/base/high scenarios.

## Corrections to the prior chat
- Derive all values from raw seconds, not rounded displays; 512-core timing 4798 s and 128-core 18587 s; table rental at $0.14/core-h is $92.52 and $95.53 approximately.
- TDP without GPU host unfairly favors GPU for regulatory capacity. Host TDP 0.5 kW is explicitly hypothetical. H200 NVL and SXM must not be conflated.
- A 10% throughput increase gives 10% additional work at fixed quota, but a 10% runtime decrease gives 11.11% additional work. Version gains use old/new time - 1, not fractional time reduction.
- Equal capacity and geometry quota imply 1.15/0.70 = 1.643 times resources per geometry if fully used; not a forecast of actual team behavior.
- Prior $4–8M annual GPU rental assumes 144 H200 SXM at $3–6/hour and 100% paid time; no actual quote, excludes licensing and other costs.
- Prior annual championship aggregate and incremental-spend claims are scenario hypotheses, not evidence.

## Research plan
1. Pin exact regulation version, TDPL, exceptions, shutdown rules, financial treatment of sponsored equipment and cloud contracts. Verify regulatory motivation using original interview.
2. Extract full workload matrix; add newer CPUs/GPUs and equal-accuracy tests, actual measured kWh; preserve failed/OOM configurations.
3. Build provider quotes for equivalent four-GPU NVLink and 4-node IB; collect on-prem capex, license schedules and sensitivity to utilization.
4. Triangulate team staffing using job ads, technical talks, publications, public accounts, vendor contracts. Estimate FTE ranges by role; separate optimization from general CFD science and engineering. Explicitly record evidence gaps and counterexamples.
5. Compare regulated F1 with relevant unrestricted industrial CFD groups or historical changes; bound causal attribution, test alternate counterfactuals and avoid unsupported point estimates.
6. Model competitive balance under fixed budget, power cap and geometry limits, compute scarcity shadow price; explore TDP-hour alternative. Add sensitivity/tornado plots, then consider probabilistic model only after defensible input distributions.