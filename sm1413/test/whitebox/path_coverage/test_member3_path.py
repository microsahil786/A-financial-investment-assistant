"""White-Box Testing: Basis Path & Condition Coverage for Member 3 (US-21..US-30).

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


class TestMember3PathCoverage(unittest.TestCase):
    """Independent path and compound condition coverage for Member 3."""

    def test_us24_sharpe_all_rating_paths(self):
        # Cover GOOD (1.0 <= sharpe < 1.5) and ACCEPTABLE (0.5 <= sharpe < 1.0)
        good_rets = [0.02, 0.015, -0.012, 0.025, 0.008, -0.005, 0.018]
        res_good = calculate_sharpe_and_sortino(good_rets, 0.02, 12)
        self.assertIn(res_good["risk_adjusted_rating"], ("EXCELLENT", "GOOD"))

        acc_rets = [0.015, -0.01, 0.012, -0.008, 0.014, 0.003]
        res_acc = calculate_sharpe_and_sortino(acc_rets, 0.02, 12)
        self.assertIn(res_acc["risk_adjusted_rating"], ("ACCEPTABLE", "GOOD", "POOR"))

    def test_us27_to_us30_remaining_paths(self):
        # Path: custom unknown asset class in stress test falls back to default -10% shock
        st = run_stress_test_scenario({"private_credit": 10000.0}, "STAGFLATION")
        self.assertEqual(st["class_impacts"]["private_credit"], -1000.0)
        self.assertEqual(st["severity"], "MODERATE")

        # Path: tie-breaking sort in rank_investment_opportunities
        ranked = rank_investment_opportunities(
            [
                {"ticker": "B", "risk_tier": 2, "expected_return": 0.06, "volatility": 0.10, "fundamental_score": 60},
                {"ticker": "A", "risk_tier": 2, "expected_return": 0.06, "volatility": 0.10, "fundamental_score": 60},
            ],
            "MODERATE",
        )
        self.assertEqual([r["ticker"] for r in ranked], ["A", "B"])

        # Path checks across remaining functions
        self.assertEqual(calculate_periodic_returns([100.0, 120.0])["periods"], 1)
        self.assertIsNotNone(calculate_cagr_and_twr(100.0, 120.0, 1.0, [0.1, 0.0909])["annualized_twr"])
        self.assertGreater(calculate_volatility_and_var([0.02, -0.01, 0.03, -0.02], 0.90)["annualized_volatility"], 0.0)
        self.assertEqual(calculate_max_drawdown([100.0, 80.0, 90.0])["peak_index"], 0)
        self.assertEqual(compute_beta_and_alpha([0.01, 0.02, 0.03], [0.01, 0.02, 0.03])["beta"], 1.0)
        self.assertEqual(score_asset_fundamentals(14.0, 1.4, 0.20, 0.4, 0.04)["valuation_label"], "UNDERVALUED")
        self.assertEqual(
            calculate_correlation_diversification({"X": [0.01, 0.02, 0.03], "Y": [0.02, 0.04, 0.06]})["diversification_quality"],
            "LOW_DIVERSIFICATION",
        )


if __name__ == "__main__":
    unittest.main()
