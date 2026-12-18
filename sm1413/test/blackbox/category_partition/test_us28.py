"""US-28 (run_stress_test_scenario) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import run_stress_test_scenario


class TestUS28(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-28."""

    def test_us28_stress_test_scenario_partitions(self):
        # Technique: Category-Partition (MARKET_CRASH vs INFLATION_SURGE)
        holdings = {"equities": 70000.0, "bonds": 20000.0, "commodities": 10000.0}
        crash = run_stress_test_scenario(holdings, "MARKET_CRASH")
        infl = run_stress_test_scenario(holdings, "INFLATION_SURGE")
        self.assertEqual(crash["severity"], "SEVERE")
        self.assertGreater(infl["class_impacts"]["commodities"], 0.0)


if __name__ == "__main__":
    unittest.main()
