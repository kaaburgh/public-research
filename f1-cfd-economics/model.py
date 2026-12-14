"""Scenario arithmetic; no measured power, actual offers or causal budget estimates."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def inputs():
    with (ROOT / "data/benchmarks.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows, json.loads((ROOT / "data/scenarios.json").read_text())

def benchmark(row, baseline_s=18587, cap_kw=125, cpu_rate=None,
              gpu_rate=None, host_kw=None, utilization=1, accelerator_weight=1):
    t = float(row["time_2026_s"])
    h = t / 3600
    n_gpu = int(row["gpus"])
    units = n_gpu or int(row["cpu_cores"])
    rate = (gpu_rate if n_gpu else cpu_rate)
    if rate is None:
        rate = float(row["rate_usd_per_unit_h"])
    device_kw = float(row["device_tdp_kw"])
    host = float(row["host_cpu_tdp_kw"]) if host_kw is None else (host_kw if n_gpu else 0)
    regulatory_kw = device_kw * (accelerator_weight if n_gpu else 1) + host
    if not (0 <= utilization <= 1 and regulatory_kw > 0 and t > 0 and rate >= 0):
        raise ValueError("invalid scenario")
    groups = math.floor(cap_kw / regulatory_kw)
    return dict(id=row["id"], runtime_s=t, speedup=baseline_s/t,
                version_throughput_gain=float(row["time_2025_s"])/t-1,
                resource_hours=units*h, rental_usd=units*h*rate,
                device_tdp_kwh=device_kw*h, host_inclusive_tdp_kwh=(device_kw+host)*h,
                regulatory_kw=regulatory_kw, regulatory_tdp_hours=regulatory_kw*h,
                parallel_groups=groups, jobs_per_day=groups*86400/t*utilization)

def solver_budget(s, attributable_fraction=None):
    total = s["fte"]*s["loaded_gbp_per_fte"] + s["test_compute_gbp"] + s["external_gbp"]
    if attributable_fraction is not None and not 0 <= attributable_fraction <= 1:
        raise ValueError("fraction outside [0,1]")
    return dict(name=s["name"], total_gbp=total,
                hypothetical_increment_gbp=None if attributable_fraction is None else total*attributable_fraction)

def annual_cpu_hours(auh_per_period, periods, ghz, multiplier=1):
    if ghz <= 0:
        raise ValueError("frequency must be positive")
    return auh_per_period*periods*multiplier/ghz

def annual_gpu_rental(gpus, rate, paid_fraction=1, hours=8760):
    return gpus*rate*paid_fraction*hours

def main():
    rows, cfg = inputs()
    reg = cfg["regulation"]
    print(json.dumps({"benchmarks":[benchmark(r, cap_kw=reg["tdp_cap_kw"],
                    accelerator_weight=reg["accelerator_weight"]) for r in rows],
                      "solver_budgets":[solver_budget(s) for s in cfg["team_solver_scenarios"]],
                      "base_cpu_hours_by_clock":{str(g):annual_cpu_hours(reg["base_auh_per_period"],reg["periods_per_year"],g)
                           for g in cfg["assumptions"]["clock_ghz"]}}, indent=2))

if __name__ == "__main__":
    main()
