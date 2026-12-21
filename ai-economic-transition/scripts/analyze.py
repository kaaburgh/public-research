from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]

def per_worker(output_yoy, employment_yoy):
    if employment_yoy <= -100:
        raise ValueError("Employment denominator must be positive")
    return ((1 + output_yoy / 100) / (1 + employment_yoy / 100) - 1) * 100

def load_observations(root=ROOT):
    with (root / "data/sources.csv").open(newline="", encoding="utf-8") as f:
        sources = {r["source_id"] for r in csv.DictReader(f)}
    with (root / "data/observations.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for r in rows:
        key = tuple(r[k] for k in ("country", "scope", "period", "metric", "vintage"))
        if key in seen or r["source_id"] not in sources:
            raise ValueError(f"Duplicate or unknown source: {key}")
        seen.add(key)
        r["value"] = float(r["value"])
    return rows

def signals(rows):
    groups = {}
    for r in rows:
        key = tuple(r[k] for k in ("country", "scope", "period", "vintage"))
        groups.setdefault(key, {})[r["metric"]] = r
    out = []
    for key, m in sorted(groups.items()):
        if not {"real_gva_yoy", "employment_yoy"} <= m.keys():
            continue
        a, b = m["real_gva_yoy"], m["employment_yoy"]
        if a["unit"] != "percent" or b["unit"] != "percent":
            raise ValueError("Expected percent changes")
        out.append(dict(zip(("country", "scope", "period", "vintage"), key)) |
                   {"real_gva_yoy": a["value"], "employment_yoy": b["value"],
                    "real_gva_per_worker_yoy": per_worker(a["value"], b["value"]),
                    "output_up_employment_down": a["value"] > 0 > b["value"]})
    return out

if __name__ == "__main__":
    print(json.dumps(signals(load_observations()), indent=2))
