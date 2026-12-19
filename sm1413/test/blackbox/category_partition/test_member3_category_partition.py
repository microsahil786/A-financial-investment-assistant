"""Black-Box Testing: Category-Partition (Specification-Based) for Member 3 (US-21..US-30).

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


class TestMember3CategoryPartition(unittest.TestCase):
    """Category-Partition specification tests for Member 3 (US-21..US-30)."""

    def test_us21_periodic_returns_partitions(self):
        # Technique: Category-Partition (SIMPLE vs LOG returns + invalid input)
        simple = calculate_periodic_returns([100.0, 110.0, 99.0], use_log=False)
        log_r = calculate_periodic_returns([100.0, 110.0, 99.0], use_log=True)
        self.assertEqual(simple["return_type"], "SIMPLE")
        self.assertAlmostEqual(simple["periodic_returns"][0], 0.10, places=4)
        self.assertEqual(log_r["return_type"], "LOG")
        with self.assertRaises(ValidationError):
            calculate_periodic_returns([100.0])

    def test_us22_cagr_and_twr_partitions(self):
        # Technique: Category-Partition (CAGR only vs CAGR + subperiod TWR)
        res1 = calculate_cagr_and_twr(10000.0, 12100.0, 2.0)
        self.assertAlmostEqual(res1["cagr"], 0.10, places=4)
        self.assertIsNone(res1["twr"])
        res2 = calculate_cagr_and_twr(10000.0, 12100.0, 2.0, [0.10, 0.10])
        self.assertAlmostEqual(res2["twr"], 0.21, places=4)

    def test_us23_volatility_and_var_partitions(self):
        # Technique: Category-Partition (confidence levels 0.90, 0.95, 0.99 vs invalid)
        rets = [0.01, -0.02, 0.015, -0.005, 0.02, -0.03, 0.005]
        v95 = calculate_volatility_and_var(rets, 0.95, 252, 50000.0)
        v99 = calculate_volatility_and_var(rets, 0.99, 252, 50000.0)
        self.assertGreater(v99["parametric_var_amount"], v95["parametric_var_amount"])
        with self.assertRaises(ValidationError):
            calculate_volatility_and_var(rets, 0.85)

    def test_us24_sharpe_and_sortino_partitions(self):
        # Technique: Category-Partition (EXCELLENT vs POOR risk-adjusted return)
        strong = calculate_sharpe_and_sortino([0.02, 0.025, 0.018, 0.022, 0.03], 0.03, 12)
        poor = calculate_sharpe_and_sortino([-0.03, -0.01, 0.005, -0.02], 0.04, 12)
        self.assertEqual(strong["risk_adjusted_rating"], "EXCELLENT")
        self.assertEqual(poor["risk_adjusted_rating"], "POOR")

    def test_us25_max_drawdown_partitions(self):
        # Technique: Category-Partition (drawdown with recovery vs unrecovered)
        rec = calculate_max_drawdown([100.0, 120.0, 90.0, 125.0])
        unrec = calculate_max_drawdown([100.0, 120.0, 84.0, 100.0])
        self.assertTrue(rec["recovered"])
        self.assertAlmostEqual(rec["max_drawdown_pct"], 0.25, places=4)
        self.assertFalse(unrec["recovered"])

    def test_us26_beta_and_alpha_partitions(self):
        # Technique: Category-Partition (AGGRESSIVE vs DEFENSIVE beta)
        bench = [0.01, -0.02, 0.03, 0.00, 0.02]
        aggr_p = [0.02, -0.035, 0.05, 0.005, 0.035]
        def_p = [0.005, -0.005, 0.01, 0.002, 0.008]
        self.assertEqual(compute_beta_and_alpha(aggr_p, bench)["market_sensitivity"], "AGGRESSIVE")
        self.assertEqual(compute_beta_and_alpha(def_p, bench)["market_sensitivity"], "DEFENSIVE")

    def test_us27_score_asset_fundamentals_partitions(self):
        # Technique: Category-Partition (UNDERVALUED, FAIR, OVERVALUED)
        under = score_asset_fundamentals(11.0, 1.2, 0.22, 0.3, 0.04)
        over = score_asset_fundamentals(45.0, 5.5, 0.03, 2.0, 0.0)
        self.assertEqual(under["valuation_label"], "UNDERVALUED")
        self.assertEqual(over["valuation_label"], "OVERVALUED")

    def test_us28_stress_test_scenario_partitions(self):
        # Technique: Category-Partition (MARKET_CRASH vs INFLATION_SURGE)
        holdings = {"equities": 70000.0, "bonds": 20000.0, "commodities": 10000.0}
        crash = run_stress_test_scenario(holdings, "MARKET_CRASH")
        infl = run_stress_test_scenario(holdings, "INFLATION_SURGE")
        self.assertEqual(crash["severity"], "SEVERE")
        self.assertGreater(infl["class_impacts"]["commodities"], 0.0)

    def test_us29_correlation_diversification_partitions(self):
        # Technique: Category-Partition (HIGH vs LOW diversification)
        high_div = calculate_correlation_diversification(
            {"A": [0.02, -0.01, 0.03, -0.02], "B": [-0.02, 0.01, -0.03, 0.02]}
        )
        low_div = calculate_correlation_diversification(
            {"A": [0.01, 0.02, 0.03, 0.04], "B": [0.02, 0.04, 0.06, 0.08]}
        )
        self.assertEqual(high_div["diversification_quality"], "HIGH_DIVERSIFICATION")
        self.assertEqual(low_div["diversification_quality"], "LOW_DIVERSIFICATION")

    def test_us30_rank_investment_opportunities_partitions(self):
        # Technique: Category-Partition (risk tier filtering by investor category)
        cands = [
            {"ticker": "SAFE", "risk_tier": 1, "expected_return": 0.04, "volatility": 0.05, "fundamental_score": 70},
            {"ticker": "GROW", "risk_tier": 4, "expected_return": 0.11, "volatility": 0.18, "fundamental_score": 80},
        ]
        cons = rank_investment_opportunities(cands, "CONSERVATIVE")
        aggr = rank_investment_opportunities(cands, "AGGRESSIVE")
        self.assertEqual([c["ticker"] for c in cons], ["SAFE"])
        self.assertEqual(len(aggr), 2)


if __name__ == "__main__":
    unittest.main()
