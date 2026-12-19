"""White-Box Testing: Branch Coverage for Member 3 (US-21..US-30).

Tool: Python unittest + coverage.py (--branch)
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


class TestMember3BranchCoverage(unittest.TestCase):
    """Branch coverage tests for Member 3."""

    def test_us21_to_us25_branches(self):
        # Technique: Branch Coverage
        with self.assertRaises(ValidationError):
            calculate_cagr_and_twr(100.0, 120.0, 1.0, [])
        with self.assertRaises(ValidationError):
            calculate_volatility_and_var([0.01, 0.02, 0.03], 0.95, 0, 1000.0)
        with self.assertRaises(ValidationError):
            calculate_sharpe_and_sortino([0.01], 0.04, 12)
        with self.assertRaises(ValidationError):
            calculate_sharpe_and_sortino([0.01, 0.02], 0.04, 0)
        with self.assertRaises(ValidationError):
            calculate_sharpe_and_sortino([0.01, 0.02], 0.50, 12)

        # GOOD and ACCEPTABLE Sharpe ratings + zero excess / zero downside dev
        period_rf = (1.04 ** (1.0 / 12.0)) - 1.0
        self.assertEqual(calculate_sharpe_and_sortino([period_rf, period_rf, period_rf], 0.04, 12)["sortino_ratio"], 0.0)
        self.assertIn(calculate_sharpe_and_sortino([0.015, -0.002, 0.012, 0.018, 0.005], 0.03, 12)["risk_adjusted_rating"], ("EXCELLENT", "GOOD", "ACCEPTABLE"))
        self.assertIn(calculate_sharpe_and_sortino([0.01, -0.008, 0.012, 0.002, 0.005], 0.03, 12)["risk_adjusted_rating"], ("ACCEPTABLE", "GOOD", "POOR"))

        with self.assertRaises(ValidationError):
            calculate_max_drawdown([100.0])
        with self.assertRaises(ValidationError):
            calculate_max_drawdown([100.0, -5.0])

    def test_us26_to_us30_branches(self):
        # Technique: Branch Coverage
        with self.assertRaises(ValidationError):
            compute_beta_and_alpha([0.01, 0.02, 0.03], [0.01, 0.02, 0.03], 0.03, 0)
        bench = [0.01, -0.01, 0.02, -0.02, 0.03]
        neutral = compute_beta_and_alpha(bench, bench, 0.03, 12)
        self.assertEqual(neutral["market_sensitivity"], "MARKET_NEUTRAL")

        with self.assertRaises(ValidationError):
            score_asset_fundamentals(-1.0, 1.0, 0.1, 0.5, 0.02)
        with self.assertRaises(ValidationError):
            score_asset_fundamentals(10.0, 1.0, 3.0, 0.5, 0.02)
        self.assertEqual(score_asset_fundamentals(30.0, 4.0, 0.05, 1.0, 0.015)["valuation_label"], "OVERVALUED")
        self.assertEqual(score_asset_fundamentals(20.0, 2.0, 0.12, 0.4, 0.02)["valuation_label"], "FAIR")

        with self.assertRaises(ValidationError):
            run_stress_test_scenario({}, "MARKET_CRASH")
        with self.assertRaises(ValidationError):
            run_stress_test_scenario({"equities": 1000.0}, "ALIEN_INVASION")
        with self.assertRaises(ValidationError):
            run_stress_test_scenario({"equities": -100.0}, "MARKET_CRASH")
        with self.assertRaises(ValidationError):
            run_stress_test_scenario({"equities": 0.0}, "MARKET_CRASH")
        self.assertEqual(run_stress_test_scenario({"equities": 1000.0}, "RATE_HIKE")["severity"], "MODERATE")

        with self.assertRaises(ValidationError):
            calculate_correlation_diversification({"A": [0.01, 0.02, 0.03]})
        with self.assertRaises(ValidationError):
            calculate_correlation_diversification({"A": [0.01, 0.02], "B": [0.01, 0.02]})
        with self.assertRaises(ValidationError):
            calculate_correlation_diversification({"A": [0.01, 0.02, 0.03], "B": [0.01, 0.02, 0.03, 0.04]})
        self.assertEqual(
            calculate_correlation_diversification(
                {"A": [0.01, 0.02, -0.01, 0.03], "B": [0.02, 0.01, 0.02, 0.04]}
            )["diversification_quality"],
            "MODERATE_DIVERSIFICATION",
        )

        with self.assertRaises(ValidationError):
            rank_investment_opportunities([], "INVALID")
        with self.assertRaises(ValidationError):
            rank_investment_opportunities("not_a_list", "BALANCED")
        with self.assertRaises(ValidationError):
            rank_investment_opportunities([{"ticker": "", "risk_tier": 2, "volatility": 0.1}], "BALANCED")


if __name__ == "__main__":
    unittest.main()
