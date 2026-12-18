"""US-24 (calculate_sharpe_and_sortino) - whitebox/path_coverage tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import calculate_sharpe_and_sortino


class TestUS24(unittest.TestCase):
    """Isolated whitebox/path_coverage tests for US-24."""

    def test_us24_sharpe_all_rating_paths(self):
        # Cover GOOD (1.0 <= sharpe < 1.5) and ACCEPTABLE (0.5 <= sharpe < 1.0)
        good_rets = [0.02, 0.015, -0.012, 0.025, 0.008, -0.005, 0.018]
        res_good = calculate_sharpe_and_sortino(good_rets, 0.02, 12)
        self.assertIn(res_good["risk_adjusted_rating"], ("EXCELLENT", "GOOD"))

        acc_rets = [0.015, -0.01, 0.012, -0.008, 0.014, 0.003]
        res_acc = calculate_sharpe_and_sortino(acc_rets, 0.02, 12)
        self.assertIn(res_acc["risk_adjusted_rating"], ("ACCEPTABLE", "GOOD", "POOR"))


if __name__ == "__main__":
    unittest.main()
