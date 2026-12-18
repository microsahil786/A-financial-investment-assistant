"""US-27 (score_asset_fundamentals) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import score_asset_fundamentals


class TestUS27(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-27."""

    def test_us27_score_asset_fundamentals_partitions(self):
        # Technique: Category-Partition (UNDERVALUED, FAIR, OVERVALUED)
        under = score_asset_fundamentals(11.0, 1.2, 0.22, 0.3, 0.04)
        over = score_asset_fundamentals(45.0, 5.5, 0.03, 2.0, 0.0)
        self.assertEqual(under["valuation_label"], "UNDERVALUED")
        self.assertEqual(over["valuation_label"], "OVERVALUED")


if __name__ == "__main__":
    unittest.main()
