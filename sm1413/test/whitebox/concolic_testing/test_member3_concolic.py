"""White-Box Research Component: Concolic Testing for Member 3 (US-21..US-30).

Tool: Python unittest + coverage.py
Methodology:
    Concrete seed execution followed by systematic negation of branch predicates
    to synthesize concrete inputs exploring all remaining branches.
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


class TestMember3ConcolicTesting(unittest.TestCase):
    """Concolic testing trace suites for Member 3."""

    def test_concolic_returns_risk_and_drawdown_chain(self):
        # US-21 Seed 0 (use_log=False) -> negate -> use_log=True
        self.assertEqual(calculate_periodic_returns([100.0, 110.0], False)["return_type"], "SIMPLE")
        self.assertEqual(calculate_periodic_returns([100.0, 110.0], True)["return_type"], "LOG")

        # US-22 Seed 0 (subperiod_returns=None) -> negate -> [0.1, 0.1]
        self.assertIsNone(calculate_cagr_and_twr(100.0, 121.0, 2.0)["twr"])
        self.assertIsNotNone(calculate_cagr_and_twr(100.0, 121.0, 2.0, [0.1, 0.1])["twr"])

        # US-23 & US-24 Seed -> negate downside & Sharpe bands
        self.assertGreater(calculate_volatility_and_var([0.02, -0.02, 0.01, -0.03], 0.95)["parametric_var_amount"], 0.0)
        self.assertEqual(calculate_sharpe_and_sortino([0.02, 0.025, 0.018], 0.02, 12)["risk_adjusted_rating"], "EXCELLENT")
        self.assertEqual(calculate_sharpe_and_sortino([-0.02, -0.01, -0.03], 0.04, 12)["risk_adjusted_rating"], "POOR")

        # US-25 Seed 0 (monotone -> max_dd==0) -> negate (val < peak_val) -> drawdown & recovery
        self.assertEqual(calculate_max_drawdown([100.0, 110.0, 120.0])["max_drawdown_pct"], 0.0)
        self.assertTrue(calculate_max_drawdown([100.0, 120.0, 90.0, 130.0])["recovered"])

    def test_concolic_valuation_stress_corr_and_ranking_chain(self):
        # US-26 Seed 0 (beta == 1.0) -> negate beta > 1.15 -> AGGRESSIVE
        b = [0.01, -0.02, 0.03, -0.01]
        self.assertEqual(compute_beta_and_alpha(b, b)["market_sensitivity"], "MARKET_NEUTRAL")
        self.assertEqual(compute_beta_and_alpha([x * 1.5 for x in b], b)["market_sensitivity"], "AGGRESSIVE")

        # US-27 Seed 0 (UNDERVALUED) -> negate -> FAIR -> OVERVALUED
        self.assertEqual(score_asset_fundamentals(10.0, 1.0, 0.25, 0.2, 0.04)["valuation_label"], "UNDERVALUED")
        self.assertEqual(score_asset_fundamentals(20.0, 2.5, 0.12, 0.8, 0.015)["valuation_label"], "FAIR")
        self.assertEqual(score_asset_fundamentals(50.0, 6.0, 0.02, 2.0, 0.0)["valuation_label"], "OVERVALUED")

        # US-28..US-30 concolic chains
        self.assertEqual(run_stress_test_scenario({"cash": 1000.0}, "RATE_HIKE")["severity"], "MILD")
        self.assertEqual(run_stress_test_scenario({"equities": 1000.0}, "MARKET_CRASH")["severity"], "SEVERE")
        self.assertEqual(
            calculate_correlation_diversification({"A": [0.01, -0.01, 0.02], "B": [-0.01, 0.01, -0.02]})["diversification_quality"],
            "HIGH_DIVERSIFICATION",
        )
        self.assertEqual(
            len(rank_investment_opportunities([{"ticker": "T1", "risk_tier": 3, "expected_return": 0.08, "volatility": 0.15}], "BALANCED")),
            1,
        )


if __name__ == "__main__":
    unittest.main()
