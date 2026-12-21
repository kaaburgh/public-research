import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze import load_observations, per_worker, signals
from fetch_fred import validate

class Tests(unittest.TestCase):
    def test_growth(self):
        self.assertAlmostEqual(per_worker(3.9, -1.6), 5.5894308943)
        self.assertEqual(per_worker(0, 0), 0)
        with self.assertRaises(ValueError):
            per_worker(1, -100)
    def test_baseline(self):
        result = signals(load_observations())
        self.assertTrue(any(r["scope"] == "industry:information_communication"
                            and r["output_up_employment_down"] for r in result))
    def test_csv(self):
        self.assertEqual(validate(b"observation_date,ABC\n2026-01-01,1\n2026-01-02,.\n", "ABC"), 1)
        with self.assertRaises(ValueError):
            validate(b"bad,header\n1,2\n", "ABC")

if __name__ == "__main__":
    unittest.main()
