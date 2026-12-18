"""US-21 (calculate_periodic_returns) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_periodic_returns


class TestUS21(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-21."""

    def test_us21_periodic_returns_partitions(self):
        # Technique: Category-Partition (SIMPLE vs LOG returns + invalid input)
        simple = calculate_periodic_returns([100.0, 110.0, 99.0], use_log=False)
        log_r = calculate_periodic_returns([100.0, 110.0, 99.0], use_log=True)
        self.assertEqual(simple["return_type"], "SIMPLE")
        self.assertAlmostEqual(simple["periodic_returns"][0], 0.10, places=4)
        self.assertEqual(log_r["return_type"], "LOG")
        with self.assertRaises(ValidationError):
            calculate_periodic_returns([100.0])


if __name__ == "__main__":
    unittest.main()
