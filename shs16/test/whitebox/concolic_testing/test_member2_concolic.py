"""White-Box Research Component: Concolic Testing for Member 2 (US-11..US-20).

Tool: Python unittest + coverage.py
Methodology:
    Starts with concrete seed execution, records branch predicates along the path,
    and iteratively negates branch conditions to generate concrete inputs covering
    alternative paths.
"""

import unittest

from investment_assistant.models import InsufficientFundsError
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


class TestMember2ConcolicTesting(unittest.TestCase):
    """Concolic testing trace suites for Member 2."""

    def test_concolic_portfolio_and_trade_negation_chain(self):
        # Seed 0 (US-11/12): cash=500, buy qty=2 @ 100 -> PC: total_cost <= cash -> succeeds
        # Negate (total_cost <= cash): buy qty=10 @ 100 -> InsufficientFundsError
        p = create_portfolio("CC1", "O1", "Concolic", "GBP", 500.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        execute_buy_order(p, "A", "equities", 2.0, 100.0)
        with self.assertRaises(InsufficientFundsError):
            execute_buy_order(p, "A", "equities", 10.0, 100.0)

        # Seed 0 (US-13): sell qty=1 (<2 held) -> partial sell (holding stays)
        # Negate (remaining > 1e-6): sell qty=1 -> full sell (holding removed)
        execute_sell_order(p, "A", 1.0, 110.0)
        self.assertIn("A", p.holdings)
        execute_sell_order(p, "A", 1.0, 110.0)
        self.assertNotIn("A", p.holdings)

    def test_concolic_rebalance_dividend_concentration_chain(self):
        # Seed 0 (US-14/15/16): 50% eq, 50% bd -> needs_rebalance == False
        # Negate drift condition: price of EQ jumps -> needs_rebalance == True -> rebalance_required == True
        p = create_portfolio("CC2", "O1", "Rebal", "GBP", 10000.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        execute_buy_order(p, "EQ", "equities", 50.0, 100.0, sector="TECH")
        execute_buy_order(p, "BD", "bonds", 50.0, 100.0, sector="GOV")
        self.assertFalse(check_rebalancing_needed(p, {"EQ": 100.0, "BD": 100.0}, 0.05)["needs_rebalance"])
        self.assertTrue(check_rebalancing_needed(p, {"EQ": 150.0, "BD": 100.0}, 0.05)["needs_rebalance"])
        self.assertTrue(generate_rebalance_plan(p, {"EQ": 150.0, "BD": 100.0}, 0.05)["rebalance_required"])
        self.assertGreater(calculate_portfolio_valuation(p, {"EQ": 150.0, "BD": 100.0})["unrealized_pnl"], 0.0)

        # US-17 Seed 0 (reinvest=False) -> negate -> True
        self.assertEqual(process_dividend_payout(p, "EQ", 2.0, 150.0, 0.1, False)["mode"], "CASH")
        self.assertEqual(process_dividend_payout(p, "EQ", 2.0, 150.0, 0.1, True)["mode"], "DRIP")

        # US-18..US-20 concolic variations
        apply_corporate_action(p, "EQ", "SPLIT", 2.0, 150.0)
        self.assertEqual(evaluate_concentration_risk(p, {"EQ": 75.0, "BD": 100.0}, 0.25, 0.40)["risk_level"], "HIGH")
        self.assertGreater(simulate_dca_schedule(250.0, 24, 0.07, 0.002)["ending_balance"], 6000.0)


if __name__ == "__main__":
    unittest.main()
