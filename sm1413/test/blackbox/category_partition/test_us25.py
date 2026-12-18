"""US-25 (calculate_max_drawdown) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_max_drawdown


class TestUS25(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-25."""

    def test_us25_max_drawdown_partitions(self):
        # Technique: Category-Partition (drawdown with recovery vs unrecovered)
        rec = calculate_max_drawdown([100.0, 120.0, 90.0, 125.0])
        unrec = calculate_max_drawdown([100.0, 120.0, 84.0, 100.0])
        self.assertTrue(rec["recovered"])
        self.assertAlmostEqual(rec["max_drawdown_pct"], 0.25, places=4)
        self.assertFalse(unrec["recovered"])


if __name__ == "__main__":
    unittest.main()
