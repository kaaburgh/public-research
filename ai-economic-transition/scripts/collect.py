"""Weekly public-data snapshots. Indeed Hiring Lab CC BY 4.0; Eurostat attribution."""
import csv
import hashlib
import io
import json
import math
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
INDEED = "https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/"
EURO = {
    "unemployment": ("une_rt_m", dict(freq="M", s_adj="SA", age="Y15-74", sex="T", unit="PC_ACT", geo="DE", sinceTimePeriod="2015")),
    "employment": ("namq_10_a10_e", dict(freq="Q", s_adj="NSA", unit="THS_PER", na_item="EMP_DC", nace_r2="J", geo="DE", sinceTimePeriod="2015")),
    "output": ("namq_10_a10", dict(freq="Q", s_adj="NSA", unit="CLV_PCH_PRE", na_item="B1G", nace_r2="J", geo="DE", sinceTimePeriod="2015")),
}
# Output quarter-on-previous-quarter change is not used for YoY pairing.
# Collect separately until the appropriate volume-level series is validated.

def download(url):
    with urlopen(Request(url, headers={"User-Agent":"public-research/1.0"}), timeout=90) as response:
        return response.read()

def parse_indeed(raw, country, sector):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    field = "indeed_job_postings_index" if sector else "indeed_job_postings_index_SA"
    required = {"date", "jobcountry", "variable", field} | ({"display_name"} if sector else set())
    if not required <= set(reader.fieldnames or []):
        raise ValueError("Indeed schema changed")
    rows = {}
    for r in reader:
        if r["jobcountry"].upper() != country or r["variable"].strip().lower() != "total":
            continue
        if sector and r["display_name"].strip().casefold() != "software development":
            continue
        if r[field] in ("", "NA", "NaN"):
            continue
        d = date.fromisoformat(r["date"])
        value = float(r[field])
        if d in rows or not math.isfinite(value):
            raise ValueError("Duplicate or invalid Indeed observation")
        rows[d] = value
    if not rows:
        raise ValueError("No matching Indeed observations")
    return [{"date": d.isoformat(), "index": rows[d]} for d in sorted(rows)]

def parse_euro(raw, filters):
    obj = json.loads(raw)
    if obj.get("class") != "dataset" or not obj.get("value"):
        raise ValueError("Empty or invalid Eurostat response")
    for k,v in filters.items():
        if k in ("sinceTimePeriod",):
            continue
        categories = obj["dimension"][k]["category"]["index"]
        if set(categories) != {v}:
            raise ValueError(f"Unexpected Eurostat dimension {k}: {categories}")
    return obj

def latest(rows):
    return rows[-1]

def main():
    # Do not publish FRED's restricted redistribution feed. Indeed's direct data is CC BY.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    payload = {}
    manifest = []
    errors = []
    def record(name, url, parse, attribution):
        try:
            raw = download(url)
            payload[name] = parse(raw)
            manifest.append({"name":name,"url":url,"source_sha256":hashlib.sha256(raw).hexdigest(),"attribution":attribution})
        except Exception as exc:
            errors.append({"name":name,"error":str(exc)})
    for c in ("DE","US"):
        for sector in (False,True):
            name = c + ("_software" if sector else "_total")
            path = f"job_postings_by_sector_{c}.csv" if sector else f"aggregate_job_postings_{c}.csv"
            record(name, INDEED+c+"/"+path, lambda raw,c=c,sector=sector:parse_indeed(raw,c,sector),
                   "Indeed Hiring Lab, https://github.com/hiring-lab/job_postings_tracker, CC BY 4.0")
    for name,(dataset,filters) in EURO.items():
        record(name,API+dataset+"?"+urlencode(filters),lambda raw,filters=filters:parse_euro(raw,filters),
               "Eurostat, "+dataset)
    if not payload:
        raise RuntimeError(f"All downloads failed: {errors}")
    target=ROOT/"data"/"snapshots"/stamp
    target.mkdir(parents=True,exist_ok=False)
    for name, obj in payload.items():
        (target/(name+".json")).write_text(json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n")
    summary={"retrieved_utc":stamp,"sources":manifest,"errors":errors,
             "latest_indeed":{k:latest(v) for k,v in payload.items() if k.startswith(("DE_","US_"))}}
    (target/"manifest.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
    if errors:
        print("PARTIAL COLLECTION: review missing feeds; valid snapshots preserved.")

if __name__=="__main__":
    main()
