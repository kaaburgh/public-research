import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from collect import parse_indeed, parse_euro
from series_config import EURO_SPECS, PAIRS, pair_names

class CollectTests(unittest.TestCase):
    def test_indeed(self):
        raw=b"date,jobcountry,variable,display_name,indeed_job_postings_index\n2026-01-01,DE,total postings,Software Development,45\n2026-01-02,DE,new postings,Software Development,99\n"
        self.assertEqual(parse_indeed(raw,"DE",True),[{"date":"2026-01-01","index":45.0}])
        with self.assertRaises(ValueError):
            parse_indeed(raw,"US",True)
    def test_euro_reject(self):
        with self.assertRaises(ValueError):
            parse_euro(b'{"class":"dataset","value":{}}',{})

    def test_professional_services_eurostat_code(self):
        # The stable panel/file key uses a hyphen, but Eurostat requires M_N.
        self.assertEqual(PAIRS["DE_M-N"], ("DE", "M_N"))
        self.assertEqual(pair_names("DE_M-N"),
                         ("employment_DE_M-N", "output_DE_M-N"))
        for name in pair_names("DE_M-N"):
            with self.subTest(feed=name):
                _, filters = EURO_SPECS[name]
                self.assertEqual(filters["nace_r2"], "M_N")
