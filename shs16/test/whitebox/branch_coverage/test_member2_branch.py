"""White-Box Testing: Branch Coverage for Member 2 (US-11..US-20).

Tool: Python unittest + coverage.py (--branch)
Target Module: investment_assistant.portfolio_manager
"""

import unittest

from investment_assistant.models import InsufficientHoldingsError, ValidationError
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


class TestMember2BranchCoverage(unittest.TestCase):
    """Branch/Decision coverage for Member 2."""

    def test_us11_to_us15_error_and_decision_branches(self):
        # Technique: Branch Coverage
        for kwargs in (
            dict(portfolio_id="", owner_id="O", name="N", currency="GBP", initial_cash=10, target_allocation={"equities": 1.0}),
            dict(portfolio_id="P", owner_id="", name="N", currency="GBP", initial_cash=10, target_allocation={"equities": 1.0}),
            dict(portfolio_id="P", owner_id="O", name="", currency="GBP", initial_cash=10, target_allocation={"equities": 1.0}),
            dict(portfolio_id="P", owner_id="O", name="N", currency="GBP", initial_cash=-1, target_allocation={"equities": 1.0}),
            dict(portfolio_id="P", owner_id="O", name="N", currency="GBP", initial_cash=10, target_allocation={"equities": 1.0}, fee_tier="VIP"),
            dict(portfolio_id="P", owner_id="O", name="N", currency="GBP", initial_cash=10, target_allocation={}),
            dict(portfolio_id="P", owner_id="O", name="N", currency="GBP", initial_cash=10, target_allocation={"crypto": 1.0}),
            dict(portfolio_id="P", owner_id="O", name="N", currency="GBP", initial_cash=10, target_allocation={"equities": -0.1}),
        ):
            with self.assertRaises(ValidationError):
                create_portfolio(**kwargs)

        p = create_portfolio("BR1", "O1", "Branch", "GBP", 5000.0, {"equities": 0.5, "bonds": 0.5}, "PREMIUM")
        with self.assertRaises(ValidationError):
            execute_buy_order(p, "", "equities", 1, 10)
        with self.assertRaises(ValidationError):
            execute_buy_order(p, "A", "crypto", 1, 10)
        with self.assertRaises(ValidationError):
            execute_buy_order(p, "A", "equities", 0, 10)
        with self.assertRaises(ValidationError):
            execute_buy_order(p, "A", "equities", 1, 10, wrapper="CRYPTO")

        with self.assertRaises(ValidationError):
            execute_sell_order(p, "", 1, 10)
        with self.assertRaises(ValidationError):
            execute_sell_order(p, "A", -1, 10)

        execute_buy_order(p, "A", "equities", 10, 100)
        with self.assertRaises(ValidationError):
            calculate_portfolio_valuation(p, "not_a_dict")
        with self.assertRaises(ValidationError):
            calculate_portfolio_valuation(p, {"A": -5.0})

    def test_us16_to_us20_branches(self):
        # Technique: Branch Coverage
        p = create_portfolio("BR2", "O1", "Branch2", "GBP", 10050.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        with self.assertRaises(ValidationError):
            generate_rebalance_plan(p, {}, 0.05, -10.0)

        execute_buy_order(p, "EQ", "equities", 50, 100, sector="TECH")
        execute_buy_order(p, "BD", "bonds", 50, 100, sector="GOV")
        # Balanced portfolio: no rebalance needed
        self.assertFalse(generate_rebalance_plan(p, {"EQ": 100.0, "BD": 100.0}, 0.05)["rebalance_required"])

        with self.assertRaises(ValidationError):
            process_dividend_payout(p, "", 1, 10)
        with self.assertRaises(InsufficientHoldingsError):
            process_dividend_payout(p, "NOPE", 1, 10)
        with self.assertRaises(ValidationError):
            process_dividend_payout(p, "EQ", 0, 10)
        with self.assertRaises(ValidationError):
            process_dividend_payout(p, "EQ", 1, 10, 0.8)

        with self.assertRaises(InsufficientHoldingsError):
            apply_corporate_action(p, "NOPE", "SPLIT", 2.0, 10)
        with self.assertRaises(ValidationError):
            apply_corporate_action(p, "EQ", "BUYBACK", 2.0, 10)
        with self.assertRaises(ValidationError):
            apply_corporate_action(p, "EQ", "SPLIT", 2.0, -1)
        with self.assertRaises(ValidationError):
            apply_corporate_action(p, "EQ", "MERGER", 1.0, 10, "")

        # Merger into existing holding & reverse split wiping whole shares
        apply_corporate_action(p, "EQ", "MERGER", 1.0, 100.0, "BD")
        self.assertIn("BD", p.holdings)
        execute_buy_order(p, "TINY", "equities", 1.0, 10.0)
        apply_corporate_action(p, "TINY", "REVERSE_SPLIT", 0.2, 10.0)
        self.assertNotIn("TINY", p.holdings)

        with self.assertRaises(ValidationError):
            evaluate_concentration_risk(p, {}, 0.0, 0.5)
        with self.assertRaises(ValidationError):
            evaluate_concentration_risk(p, {}, 0.5, 1.5)
        self.assertEqual(evaluate_concentration_risk(p, {"BD": 100.0}, 1.0, 0.40)["risk_level"], "MEDIUM")

        with self.assertRaises(ValidationError):
            simulate_dca_schedule(0, 10, 0.05)
        with self.assertRaises(ValidationError):
            simulate_dca_schedule(100, 10, 0.9)
        with self.assertRaises(ValidationError):
            simulate_dca_schedule(100, 10, 0.05, 0.2)
        with self.assertRaises(ValidationError):
            simulate_dca_schedule(100, 10, 0.05, 0.01, -5)


if __name__ == "__main__":
    unittest.main()
