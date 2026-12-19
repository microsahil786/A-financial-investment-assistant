"""White-Box Testing: Statement Coverage for Member 3 (US-21..US-30).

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


class TestMember3StatementCoverage(unittest.TestCase):
    """Statement coverage tests for Member 3."""

    def test_all_analytics_statements(self):
        # Technique: Statement Coverage
        p = [100.0, 105.0, 102.0, 108.0, 104.0, 112.0]
        simple = calculate_periodic_returns(p, False)
        calculate_periodic_returns(p, True)
        calculate_cagr_and_twr(100.0, 112.0, 1.0, simple["periodic_returns"])
        calculate_volatility_and_var(simple["periodic_returns"], 0.95, 12, 10000.0)
        calculate_sharpe_and_sortino(simple["periodic_returns"], 0.02, 12)
        calculate_max_drawdown(p)
        compute_beta_and_alpha(simple["periodic_returns"], [0.02, -0.01, 0.03, -0.01, 0.04], 0.02, 12)
        score_asset_fundamentals(18.0, 2.2, 0.14, 0.8, 0.02)
        run_stress_test_scenario({"equities": 5000.0, "bonds": 3000.0, "real_estate": 2000.0}, "RATE_HIKE")
        calculate_correlation_diversification(
            {
                "A": [0.01, 0.02, -0.01, 0.03],
                "B": [0.02, 0.01, 0.00, 0.04],
                "C": [-0.01, 0.02, 0.01, -0.02],
            }
        )
        ranked = rank_investment_opportunities(
            [{"ticker": "ETF1", "risk_tier": 2, "expected_return": 0.07, "volatility": 0.12, "fundamental_score": 75}],
            "BALANCED",
        )
        self.assertEqual(len(ranked), 1)


if __name__ == "__main__":
    unittest.main()
