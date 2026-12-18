"""US-22 (calculate_cagr_and_twr) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_cagr_and_twr


class TestUS22(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-22."""

    def test_us22_cagr_and_twr_partitions(self):
        # Technique: Category-Partition (CAGR only vs CAGR + subperiod TWR)
        res1 = calculate_cagr_and_twr(10000.0, 12100.0, 2.0)
        self.assertAlmostEqual(res1["cagr"], 0.10, places=4)
        self.assertIsNone(res1["twr"])
        res2 = calculate_cagr_and_twr(10000.0, 12100.0, 2.0, [0.10, 0.10])
        self.assertAlmostEqual(res2["twr"], 0.21, places=4)


if __name__ == "__main__":
    unittest.main()
