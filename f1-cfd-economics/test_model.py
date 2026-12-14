import unittest
from model import inputs, benchmark, solver_budget, annual_cpu_hours, annual_gpu_rental

class ModelTests(unittest.TestCase):
    def setUp(self):
        rows, self.cfg = inputs()
        self.rows = {r["id"]:r for r in rows}

    def test_benchmark(self):
        r = benchmark(self.rows["cpu128"])
        self.assertAlmostEqual(r["speedup"], 1)
        self.assertAlmostEqual(r["rental_usd"], 128*18587/3600*.044)
        self.assertEqual(r["parallel_groups"],125)

    def test_gpu_host_and_cap(self):
        r = benchmark(self.rows["h100x4"])
        self.assertEqual(r["parallel_groups"],65)
        self.assertAlmostEqual(r["host_inclusive_tdp_kwh"],1.9*1755/3600)
        self.assertLessEqual(r["parallel_groups"]*r["regulatory_kw"],125)
        self.assertAlmostEqual(benchmark(self.rows["h100x4"],utilization=.5)["jobs_per_day"], r["jobs_per_day"]/2)
        self.assertEqual(benchmark(self.rows["h200x4"])["parallel_groups"],43)

    def test_budgets(self):
        self.assertEqual([solver_budget(s)["total_gbp"] for s in self.cfg["team_solver_scenarios"]],[220000,725000,1800000])
        self.assertIsNone(solver_budget(self.cfg["team_solver_scenarios"][1])["hypothetical_increment_gbp"])
        self.assertEqual(solver_budget(self.cfg["team_solver_scenarios"][1],.4)["hypothetical_increment_gbp"],290000)

    def test_annual(self):
        self.assertEqual(annual_cpu_hours(6000000,6,3),12000000)
        self.assertEqual(annual_gpu_rental(144,4),5045760)

if __name__ == "__main__":
    unittest.main()
