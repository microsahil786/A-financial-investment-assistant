"""US-26 (compute_beta_and_alpha) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import compute_beta_and_alpha


class TestUS26(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-26."""

    def test_us26_beta_and_alpha_partitions(self):
        # Technique: Category-Partition (AGGRESSIVE vs DEFENSIVE beta)
        bench = [0.01, -0.02, 0.03, 0.00, 0.02]
        aggr_p = [0.02, -0.035, 0.05, 0.005, 0.035]
        def_p = [0.005, -0.005, 0.01, 0.002, 0.008]
        self.assertEqual(compute_beta_and_alpha(aggr_p, bench)["market_sensitivity"], "AGGRESSIVE")
        self.assertEqual(compute_beta_and_alpha(def_p, bench)["market_sensitivity"], "DEFENSIVE")


if __name__ == "__main__":
    unittest.main()
