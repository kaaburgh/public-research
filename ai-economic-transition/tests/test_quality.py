import sys
import unittest
from datetime import date
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from series_config import quality, CORE, expected_next, period_end
from analyze_snapshot import comparisons

def point(v):return {"value":v,"status":None}
class QualityTests(unittest.TestCase):
    def test_lag_and_gaps(self):
        r=quality({"DE_total":{"2026-11-01":point(1),"2026-11-03":point(2)},
                   "unemployment":{"2026-10":point(4.1)}},date(2026,12,14))
        self.assertEqual(r["DE_total"]["state"],"stale")
        self.assertEqual(len(r["DE_total"]["gaps"]),1)
        self.assertEqual(r["unemployment"]["state"],"ok")
        self.assertEqual(r["employment"]["state"],"missing")
    def test_invalid_future(self):
        r=quality({"employment":{"2026-Q4":point(0)}},date(2026,12,14))
        self.assertEqual(r["employment"]["state"],"invalid")
        self.assertEqual(expected_next("2025-Q4"),"2026-Q1")
        self.assertEqual(expected_next("2025-12"),"2026-01")
    def test_comparable_dates(self):
        r=comparisons({"employment":{"2024-Q1":point(100),"2025-Q1":point(90)},
            "output":{"2025-Q1":point(2)},
            "employment_FR_J":{"2024-Q1":point(100),"2025-Q1":point(101),"2026-Q1":point(102)},
            "output_FR_J":{"2025-Q1":point(3),"2026-Q1":point(4)}})
        self.assertEqual(r["contrasts"]["FR_J"]["latest"]["period"],"2025-Q1")
        self.assertEqual(r["panels"]["DE_J"]["since_2023"]["divergence_count"],1)
