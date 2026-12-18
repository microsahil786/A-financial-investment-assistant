"""US-29 (calculate_correlation_diversification) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_correlation_diversification


class TestUS29(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-29."""

    def test_us29_correlation_diversification_partitions(self):
        # Technique: Category-Partition (HIGH vs LOW diversification)
        high_div = calculate_correlation_diversification(
            {"A": [0.02, -0.01, 0.03, -0.02], "B": [-0.02, 0.01, -0.03, 0.02]}
        )
        low_div = calculate_correlation_diversification(
            {"A": [0.01, 0.02, 0.03, 0.04], "B": [0.02, 0.04, 0.06, 0.08]}
        )
        self.assertEqual(high_div["diversification_quality"], "HIGH_DIVERSIFICATION")
        self.assertEqual(low_div["diversification_quality"], "LOW_DIVERSIFICATION")


if __name__ == "__main__":
    unittest.main()
