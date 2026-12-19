"""White-Box Research Component: Symbolic Execution for Member 3 (US-21..US-30).

Tool: Python unittest + coverage.py
Methodology:
    Symbolic Execution derives Path Conditions (PC) over symbolic inputs
    (alpha_p, alpha_r, alpha_pe, alpha_pb, alpha_roe, alpha_dd) and solves
    concrete test inputs covering each symbolic path.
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


class TestMember3SymbolicExecution(unittest.TestCase):
    """Symbolic Execution path-condition verification for Member 3."""

    def test_symbolic_us21_to_us25_trees(self):
        # US-21 PC_log: use_log == True -> math.log(p_t / p_{t-1})
        self.assertAlmostEqual(calculate_periodic_returns([100.0, 110.0], True)["periodic_returns"][0], 0.09531, places=4)
        # US-22 PC_twr: subperiod_returns != None -> compounded TWR
        self.assertAlmostEqual(calculate_cagr_and_twr(100.0, 121.0, 2.0, [0.1, 0.1])["twr"], 0.21, places=4)
        # US-23 PC_var99: confidence == 0.99 -> z=2.3263
        self.assertGreater(calculate_volatility_and_var([0.01, -0.02, 0.015, -0.01], 0.99)["parametric_var_pct"], 0.0)
        # US-24 PC_zero_down: downside_dev <= 1e-12 AND avg_excess > 0 -> sortino = 10.0
        self.assertEqual(calculate_sharpe_and_sortino([0.03, 0.03, 0.03], 0.02, 12)["sortino_ratio"], 10.0)
        # US-25 PC_unrecovered: max_dd > 0 AND all post-trough < prior_peak -> recovered=False
        self.assertFalse(calculate_max_drawdown([100.0, 120.0, 90.0, 110.0])["recovered"])

    def test_symbolic_us26_to_us30_trees(self):
        # US-26 PC_defensive: cov / var_b < 0.85 -> DEFENSIVE
        b = [0.02, -0.02, 0.03, -0.01]
        p = [0.01, -0.01, 0.015, -0.005]
        self.assertEqual(compute_beta_and_alpha(p, b)["market_sensitivity"], "DEFENSIVE")
        # US-27 PC_undervalued: 0<pe<=15 AND 0<pb<=1.5 AND roe>=0.18 AND dte<=0.5 AND dy>=0.03 -> score=100
        self.assertEqual(score_asset_fundamentals(12.0, 1.0, 0.25, 0.2, 0.04)["fundamental_score"], 100)
        # US-28 PC_severe: impact_pct <= -0.20 -> SEVERE
        self.assertEqual(run_stress_test_scenario({"equities": 10000.0}, "MARKET_CRASH")["severity"], "SEVERE")
        # US-29 PC_zero_std: s1 <= 1e-12 -> corr=0.0
        self.assertEqual(calculate_correlation_diversification({"A": [0.01, 0.01, 0.01], "B": [0.01, 0.02, 0.03]})["correlation_matrix"]["A"]["B"], 0.0)
        # US-30 PC_filtered: risk_tier > max_risk -> candidate excluded
        self.assertEqual(rank_investment_opportunities([{"ticker": "HI", "risk_tier": 5, "expected_return": 0.12, "volatility": 0.25}], "CONSERVATIVE"), [])


if __name__ == "__main__":
    unittest.main()
