"""US-24 (calculate_sharpe_and_sortino) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_sharpe_and_sortino


class TestUS24(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-24."""

    def test_us24_sharpe_and_sortino_partitions(self):
        # Technique: Category-Partition (EXCELLENT vs POOR risk-adjusted return)
        strong = calculate_sharpe_and_sortino([0.02, 0.025, 0.018, 0.022, 0.03], 0.03, 12)
        poor = calculate_sharpe_and_sortino([-0.03, -0.01, 0.005, -0.02], 0.04, 12)
        self.assertEqual(strong["risk_adjusted_rating"], "EXCELLENT")
        self.assertEqual(poor["risk_adjusted_rating"], "POOR")


if __name__ == "__main__":
    unittest.main()
