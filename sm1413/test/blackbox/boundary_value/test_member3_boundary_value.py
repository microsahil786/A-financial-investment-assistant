"""Black-Box Testing: Boundary Value Analysis for Member 3 (US-21..US-30).

Tool: Python unittest + coverage.py
Target Module: investment_assistant.analytics_engine
"""

import unittest

from investment_assistant.analytics_engine import (
    calculate_cagr_and_twr,
    calculate_correlation_diversification,
    calculate_max_drawdown,
    calculate_periodic_returns,
    calculate_sharpe_and_sortino,
    calculate_volatility_and_var,
    compute_beta_and_alpha,
    rank_investment_opportunities,
    run_stress_test_scenario,
    score_asset_fundamentals,
)
from investment_assistant.models import ValidationError


class TestMember3BoundaryValue(unittest.TestCase):
    """Boundary Value Analysis tests for Member 3."""

    def test_us21_us22_minimum_length_and_zero_boundaries(self):
        # Technique: BVA (2 observations valid, 1 invalid; subperiod return == -1.0 invalid)
        self.assertEqual(calculate_periodic_returns([100.0, 100.0])["cumulative_return"], 0.0)
        with self.assertRaises(ValidationError):
            calculate_periodic_returns([100.0, 0.0])
        with self.assertRaises(ValidationError):
            calculate_cagr_and_twr(100.0, 110.0, 0.0)
        with self.assertRaises(ValidationError):
            calculate_cagr_and_twr(100.0, 110.0, 1.0, [-1.0])

    def test_us23_us24_us25_boundaries(self):
        # Technique: BVA (3 observations min for VaR, zero volatility / downside dev, monotonic curve)
        var_min = calculate_volatility_and_var([0.01, 0.02, -0.01], 0.90)
        self.assertGreaterEqual(var_min["annualized_volatility"], 0.0)
        with self.assertRaises(ValidationError):
            calculate_volatility_and_var([0.01, 0.02])

        # Constant positive returns -> zero std, zero downside deviation -> capped sortino 10.0
        zero_down = calculate_sharpe_and_sortino([0.02, 0.02, 0.02], 0.02, 12)
        self.assertEqual(zero_down["sortino_ratio"], 10.0)

        # Monotonically increasing curve -> 0% drawdown, recovered=True
        mono = calculate_max_drawdown([100.0, 110.0, 120.0])
        self.assertEqual(mono["max_drawdown_pct"], 0.0)
        self.assertTrue(mono["recovered"])

    def test_us26_to_us30_boundaries(self):
        # Technique: BVA
        with self.assertRaises(ValidationError):
            compute_beta_and_alpha([0.01, 0.02], [0.01, 0.02])
        with self.assertRaises(ValidationError):
            compute_beta_and_alpha([0.01, 0.02, 0.03], [0.01, 0.01, 0.01])

        # Fundamentals boundary: all zero ratios
        f0 = score_asset_fundamentals(0.0, 0.0, 0.0, 0.0, 0.0)
        self.assertEqual(f0["fundamental_score"], 15)

        # Stress test boundary: -10% and -20% severity edges
        mild = run_stress_test_scenario({"cash": 1000.0}, "MARKET_CRASH")
        self.assertEqual(mild["severity"], "MILD")

        # Correlation boundary: 3 observations minimum
        corr = calculate_correlation_diversification({"X": [0.01, 0.01, 0.01], "Y": [0.01, 0.02, 0.03]})
        self.assertEqual(corr["correlation_matrix"]["X"]["Y"], 0.0)

        # Ranking boundary: empty candidate list
        self.assertEqual(rank_investment_opportunities([], "BALANCED"), [])


if __name__ == "__main__":
    unittest.main()
