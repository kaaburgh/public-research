"""Gate core data after preserving the diagnostic artifact."""
import json
from pathlib import Path
from series_config import CORE
from analyze_snapshot import ROOT

def failures(report):
    q=report["quality"]
    return [k for k in CORE if q.get(k,{}).get("state")!="ok"]

if __name__=="__main__":
    path=max((ROOT/"data/snapshots").glob("*/analysis.json"))
    report=json.loads(path.read_text())
    bad=failures(report)
    print("Core quality failures:",bad)
    raise SystemExit(bool(bad))
