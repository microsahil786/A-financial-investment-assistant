"""Black-Box Testing: Random-Based Testing for Member 3 (US-21..US-30).

Tool: Python unittest + random (seeded) + coverage.py
Target Module: investment_assistant.analytics_engine
"""

import random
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


class TestMember3RandomTesting(unittest.TestCase):
    """Seeded random-based testing verifying analytics invariants."""

    def setUp(self):
        self.rng = random.Random(70953)

    def test_random_analytics_invariants(self):
        # Technique: Random-Based Testing (20 randomized market price/return series)
        for _ in range(20):
            prices = [100.0]
            for _m in range(12):
                prices.append(round(prices[-1] * self.rng.uniform(0.90, 1.12), 4))

            simple = calculate_periodic_returns(prices, False)
            log_r = calculate_periodic_returns(prices, True)
            self.assertEqual(simple["periods"], 12)
            self.assertEqual(log_r["periods"], 12)

            cagr = calculate_cagr_and_twr(prices[0], prices[-1], 1.0, simple["periodic_returns"])
            self.assertAlmostEqual(cagr["cagr"], cagr["twr"], places=2)

            var_res = calculate_volatility_and_var(simple["periodic_returns"], self.rng.choice([0.90, 0.95, 0.99]), 12)
            self.assertGreaterEqual(var_res["annualized_volatility"], 0.0)

            calculate_sharpe_and_sortino(simple["periodic_returns"], 0.03, 12)
            dd = calculate_max_drawdown(prices)
            self.assertGreaterEqual(dd["max_drawdown_pct"], 0.0)
            self.assertLessEqual(dd["max_drawdown_pct"], 1.0)

            bench = [self.rng.uniform(-0.05, 0.06) for _ in range(12)]
            compute_beta_and_alpha(simple["periodic_returns"], bench, 0.03, 12)

            fund = score_asset_fundamentals(
                self.rng.uniform(5, 40),
                self.rng.uniform(0.5, 5.0),
                self.rng.uniform(-0.1, 0.35),
                self.rng.uniform(0.0, 2.5),
                self.rng.uniform(0.0, 0.06),
            )
            self.assertGreaterEqual(fund["fundamental_score"], 0)
            self.assertLessEqual(fund["fundamental_score"], 100)

            run_stress_test_scenario(
                {"equities": self.rng.uniform(1000, 50000), "bonds": self.rng.uniform(1000, 30000)},
                self.rng.choice(["MARKET_CRASH", "RATE_HIKE", "INFLATION_SURGE", "STAGFLATION"]),
            )
            corr = calculate_correlation_diversification({"A": simple["periodic_returns"], "B": bench})
            self.assertGreaterEqual(corr["average_pairwise_correlation"], -1.0)
            self.assertLessEqual(corr["average_pairwise_correlation"], 1.0)

            rank_investment_opportunities(
                [
                    {"ticker": "X", "risk_tier": 2, "expected_return": 0.07, "volatility": 0.12, "fundamental_score": fund["fundamental_score"]},
                    {"ticker": "Y", "risk_tier": 4, "expected_return": 0.10, "volatility": 0.20, "fundamental_score": 60},
                ],
                self.rng.choice(["CONSERVATIVE", "BALANCED", "AGGRESSIVE"]),
            )


if __name__ == "__main__":
    unittest.main()
