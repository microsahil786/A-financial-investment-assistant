"""US-23 (calculate_volatility_and_var) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_volatility_and_var


class TestUS23(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-23."""

    def test_us23_volatility_and_var_partitions(self):
        # Technique: Category-Partition (confidence levels 0.90, 0.95, 0.99 vs invalid)
        rets = [0.01, -0.02, 0.015, -0.005, 0.02, -0.03, 0.005]
        v95 = calculate_volatility_and_var(rets, 0.95, 252, 50000.0)
        v99 = calculate_volatility_and_var(rets, 0.99, 252, 50000.0)
        self.assertGreater(v99["parametric_var_amount"], v95["parametric_var_amount"])
        with self.assertRaises(ValidationError):
            calculate_volatility_and_var(rets, 0.85)


if __name__ == "__main__":
    unittest.main()
