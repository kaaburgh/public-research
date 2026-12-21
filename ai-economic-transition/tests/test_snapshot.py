import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from analyze_snapshot import compare, decode, quarterly, report, summarize, EURO

def point(v,status=None): return {"value":v,"status":status}
def dataset(name, dates, vals, status=None):
    dims={k:{"category":{"index":{v:0}}} for k,v in EURO[name].items()}
    dims["time"]={"category":{"index":{d:i for i,d in enumerate(dates)}}}
    return {"id":list(dims),"size":[1]*(len(dims)-1)+[len(dates)],"dimension":dims,
            "value":{str(i):v for i,v in enumerate(vals) if v is not None},"status":status or {}}

class SnapshotTests(unittest.TestCase):
    def test_decode_sparse(self):
        d=dataset("employment",["2025-Q1","2025-Q2","2025-Q3"],[100,None,90],{"2":"p"})
        self.assertEqual(decode("employment",d),{"2025-Q1":point(100),"2025-Q3":point(90,"p")})
        d["dimension"]["unit"]["category"]["index"]={"WRONG":0}
        with self.assertRaises(ValueError): decode("employment",d)
    def test_quarterly_gap(self):
        e={"2024-Q1":point(100),"2024-Q3":point(100),"2025-Q1":point(98),"2025-Q3":point(99)}
        o={"2025-Q1":point(3),"2025-Q3":point(2)}
        r=quarterly({"employment":e,"output":o})
        self.assertEqual(r["consecutive_latest_divergence_quarters"],1)
        self.assertAlmostEqual(r["history"][-1]["real_gva_per_worker_yoy_pct"],3.0303030303)
    def test_revisions(self):
        old={"a":{"1":point(1),"2":point(2)}}
        new={"a":{"1":point(1,"p"),"3":point(3)}}
        r=compare(new,old)["a"]
        self.assertEqual(r["added_periods"],["3"])
        self.assertEqual(r["removed_periods"],["2"])
        self.assertEqual(len(r["revisions"]),1)
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for stamp,last in [("a",90),("b",80)]:
                p=root/stamp;p.mkdir()
                m={"retrieved_utc":stamp,"sources":[{"name":"DE_software"}],"errors":[]}
                (p/"manifest.json").write_text(json.dumps(m))
                (p/"DE_software.json").write_text(json.dumps([{"date":"2025-12-04","index":100},{"date":"2026-12-04","index":last}]))
            r=report(root/"b",root/"a")
            self.assertAlmostEqual(r["indicators"]["indeed"]["DE_software"]["yoy_pct"],-20)
            self.assertEqual(len(r["changes_since_previous_snapshot"]["DE_software"]["revisions"]),1)
            self.assertIn("employment",r["missing_feeds"])
            self.assertIsNone(report(root/"a")["changes_since_previous_snapshot"])
