"""Analyze collected snapshots without mixing vintages or silently imputing gaps."""
import argparse
import json
import math
from datetime import date, timedelta
from pathlib import Path
from analyze import per_worker

ROOT = Path(__file__).resolve().parents[1]
from series_config import FEEDS, CORE, INDEED, EURO_SPECS, PAIRS, pair_names, quality
EURO = {k:{a:b for a,b in f.items() if a!='sinceTimePeriod'} for k,(_,f) in EURO_SPECS.items()}

def number(v):
    if isinstance(v, bool) or not isinstance(v, (int,float)) or not math.isfinite(v):
        raise ValueError(f"Invalid numeric observation: {v}")
    return v

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def decode(name, obj):
    if name not in EURO:
        out = {}
        for r in obj:
            d = date.fromisoformat(r["date"]).isoformat()
            if d in out:
                raise ValueError(f"Duplicate date: {d}")
            out[d] = {"value":number(r["index"]),"status":None}
        return out
    dims = obj["dimension"]
    if set(obj["id"]) != set(EURO[name]) | {"time"}:
        raise ValueError(f"Unexpected dimensions: {name}")
    for key, wanted in EURO[name].items():
        if set(dims[key]["category"]["index"]) != {wanted}:
            raise ValueError(f"Unexpected {name}/{key}")
    if any(size != 1 for dim,size in zip(obj["id"],obj["size"]) if dim != "time"):
        raise ValueError("Expected a single series")
    index = dims["time"]["category"]["index"]
    if isinstance(index,list):
        index = {v:i for i,v in enumerate(index)}
    def lookup(container, i):
        if isinstance(container,list):
            return container[i] if i < len(container) else None
        return container.get(str(i))
    out = {}
    for t,i in index.items():
        v = lookup(obj["value"],i)
        if v is not None:
            out[t] = {"value":number(v),"status":lookup(obj.get("status",{}),i)}
    return out

def load(path):
    manifest = read_json(path/"manifest.json")
    names = [s["name"] for s in manifest["sources"]]
    if len(names)!=len(set(names)) or not set(names)<=set(FEEDS):
        raise ValueError("Unknown or duplicate manifest feeds")
    series = {name:decode(name,read_json(path/(name+".json"))) for name in names}
    if any(not v for v in series.values()):
        raise ValueError("Empty series")
    return manifest,series

def yoy(series,t,old):
    if t not in series or old not in series or series[old]["value"] <= 0:
        return None
    return (series[t]["value"]/series[old]["value"]-1)*100

def previous_year(t):
    d=date.fromisoformat(t)
    try:
        return d.replace(year=d.year-1).isoformat()
    except ValueError:
        return None  # no equivalent calendar date for leap day

def quarterly(series):
    e,o=series.get("employment",{}),series.get("output",{})
    result=[]
    for t in sorted(set(e)&set(o)):
        old=str(int(t[:4])-1)+t[4:]
        change=yoy(e,t,old)
        if change is None:
            continue
        g=o[t]["value"]
        result.append({"period":t,"employment_yoy_pct":change,"real_gva_yoy_pct":g,
                       "real_gva_per_worker_yoy_pct":per_worker(g,change),
                       "output_up_employment_down":g>0>change,
                       "status":{"employment":e[t]["status"],"employment_prior_year":e[old]["status"],"output":o[t]["status"]}})
    streak=0
    last=None
    for r in reversed(result):
        t=r["period"]
        q=int(t[:4])*4+int(t[-1])
        if not r["output_up_employment_down"] or (last is not None and q!=last-1):
            break
        streak+=1
        last=q
    return {"history":result,"consecutive_latest_divergence_quarters":streak}

def summarize(series):
    indeed={}
    for name in INDEED:
        s=series.get(name)
        if not s: continue
        t=max(s)
        indeed[name]={"date":t,"index":s[t]["value"],"yoy_pct":yoy(s,t,previous_year(t)),
                      "seven_day_pct":yoy(s,t,(date.fromisoformat(t)-timedelta(days=7)).isoformat())}
    u=series.get("unemployment",{})
    unemployment=None
    if u:
        t=max(u)
        old=str(int(t[:4])-1)+t[4:]
        unemployment={"period":t,"rate_pct":u[t]["value"],"status":u[t]["status"],
                      "yoy_pp":u[t]["value"]-u[old]["value"] if old in u else None}
    return {"indeed":indeed,"quarterly_ict":quarterly(series),"unemployment":unemployment}

def compare(current, previous):
    changes={}
    for name,s in current.items():
        if name not in previous:
            changes[name]={"prior_available":False}
            continue
        old=previous[name]
        revisions=[{"period":t,"previous":old[t],"current":s[t]} for t in sorted(set(s)&set(old)) if s[t]!=old[t]]
        changes[name]={"prior_available":True,"previous_latest":max(old),"current_latest":max(s),
                       "added_periods":sorted(set(s)-set(old)),"removed_periods":sorted(set(old)-set(s)),
                       "revisions":revisions}
    for name in previous.keys()-current.keys():
        changes[name]={"current_available":False}
    return changes

def comparisons(series):
    panels={}
    for key in PAIRS:
        e,o=pair_names(key)
        q=quarterly({"employment":series.get(e,{}),"output":series.get(o,{})})
        h=q["history"]
        before=[r for r in h if r["period"]<"2023-Q1"]
        after=[r for r in h if r["period"]>="2023-Q1"]
        def frequency(rows):
            return {"n":len(rows),"divergence_count":sum(r["output_up_employment_down"] for r in rows)}
        panels[key]={"history":h,"streak":q["consecutive_latest_divergence_quarters"],
                     "pre_2023":frequency(before),"since_2023":frequency(after)}
    # Compare only common quarters, not individually latest releases.
    base={r["period"]:r for r in panels["DE_J"]["history"]}
    contrasts={}
    for key,p in panels.items():
        if key=="DE_J":continue
        rows={r["period"]:r for r in p["history"]}
        common=sorted(set(base)&set(rows))
        contrasts[key]={"common_quarters":len(common),"latest":None if not common else {
            "period":common[-1],"DE_J":base[common[-1]],"comparator":rows[common[-1]],
            "employment_yoy_gap_pp":base[common[-1]]["employment_yoy_pct"]-rows[common[-1]]["employment_yoy_pct"],
            "gva_yoy_gap_pp":base[common[-1]]["real_gva_yoy_pct"]-rows[common[-1]]["real_gva_yoy_pct"]}}
    return {"panels":panels,"contrasts":contrasts,"note":"Descriptive controls, not matched causal estimates; EU aggregate includes Germany."}

def report(path, prior=None):
    m,s=load(path)
    pm,ps=load(prior) if prior else (None,{})
    return {"retrieved_utc":m["retrieved_utc"],"previous_retrieved_utc":pm["retrieved_utc"] if pm else None,
            "quality":quality(s,date.fromisoformat(m["retrieved_utc"][:4]+"-"+m["retrieved_utc"][4:6]+"-"+m["retrieved_utc"][6:8])) if len(m["retrieved_utc"])>=8 else {},
            "comparisons":comparisons(s),
            "missing_feeds":sorted(set(FEEDS)-set(s)),"collection_errors":m["errors"],
            "period_counts":{k:len(v) for k,v in s.items()},
            "indicators":summarize(s),"changes_since_previous_snapshot":compare(s,ps) if pm else None,
            "limitations":["Descriptive, not causal.","Indeed series are separately seasonally adjusted; see Hiring Lab methodology.",
                           "No revision inference without a previous snapshot.","ICT is an industry, not a profession."]}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=ROOT/"data"/"snapshots")
    args=p.parse_args()
    paths=sorted(x.parent for x in args.root.glob("*/manifest.json"))
    if not paths:
        p.error("No snapshots")
    current=paths[-1]
    r=report(current,paths[-2] if len(paths)>1 else None)
    (current/"analysis.json").write_text(json.dumps(r,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    i=r["indicators"]
    print(json.dumps({"retrieved_utc":r["retrieved_utc"],"period_counts":r["period_counts"],
                      "missing_feeds":r["missing_feeds"],"indeed":i["indeed"],"unemployment":i["unemployment"],
                      "latest_ict":i["quarterly_ict"]["history"][-1:] ,
                      "divergence_quarters":i["quarterly_ict"]["consecutive_latest_divergence_quarters"],
                      "quality_states":{k:v["state"] for k,v in r["quality"].items()},
                      "comparative_latest":{k:v["latest"] for k,v in r["comparisons"]["contrasts"].items()},
                      "previous_retrieved_utc":r["previous_retrieved_utc"]},indent=2))

if __name__=="__main__":
    main()
