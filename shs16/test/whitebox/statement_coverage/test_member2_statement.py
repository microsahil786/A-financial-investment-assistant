"""White-Box Testing: Statement Coverage for Member 2 (US-11..US-20).

Tool: Python unittest + coverage.py
Target Module: investment_assistant.portfolio_manager
"""

import unittest

from investment_assistant.portfolio_manager import (
    apply_corporate_action,
    calculate_portfolio_valuation,
    check_rebalancing_needed,
    create_portfolio,
    evaluate_concentration_risk,
    execute_buy_order,
    execute_sell_order,
    generate_rebalance_plan,
    process_dividend_payout,
    simulate_dca_schedule,
)


class TestMember2StatementCoverage(unittest.TestCase):
    """Statement coverage tests for Member 2."""

    def test_all_portfolio_statements(self):
        # Technique: Statement Coverage
        p = create_portfolio("ST1", "I1", "Stmt", "GBP", 10000.0, {"equities": 0.6, "bonds": 0.4}, "STANDARD")
        execute_buy_order(p, "VWRL", "equities", 50.0, 100.0, sector="GLOBAL", wrapper="ISA")
        execute_buy_order(p, "IGLT", "bonds", 20.0, 50.0, sector="GOV", wrapper="TAXABLE")
        p.holdings["VWRL"].holding_days = 400
        tx_sell = execute_sell_order(p, "VWRL", 10.0, 110.0)
        self.assertIn("LONG_TERM", tx_sell.notes)

        prices = {"VWRL": 115.0, "IGLT": 48.0}
        val = calculate_portfolio_valuation(p, prices)
        self.assertGreater(val["total_value"], 0.0)
        chk = check_rebalancing_needed(p, prices, 0.05)
        self.assertIn("drifts", chk)
        plan = generate_rebalance_plan(p, prices, 0.05, 50.0)
        self.assertIn("actions", plan)

        process_dividend_payout(p, "VWRL", 2.0, 115.0, 0.15, reinvest=True)
        apply_corporate_action(p, "IGLT", "REVERSE_SPLIT", 0.15, 48.0)
        conc = evaluate_concentration_risk(p, prices, 0.25, 0.40)
        self.assertIn("currency_exposure", conc)
        dca = simulate_dca_schedule(300.0, 12, 0.06, 0.002, 500.0)
        self.assertGreater(dca["return_multiple"], 1.0)


if __name__ == "__main__":
    unittest.main()
