"""Black-Box Testing: Boundary Value Analysis for Member 2 (US-11..US-20).

Tool: Python unittest + coverage.py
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


class TestMember2BoundaryValue(unittest.TestCase):
    """Boundary Value Analysis tests for Member 2."""

    def test_us11_allocation_sum_tolerance_boundaries(self):
        # Technique: BVA (sum == 0.99 valid, sum == 0.989 invalid, cash == 0.0 valid)
        p_ok = create_portfolio("B1", "I1", "Tol", "USD", 0.0, {"equities": 0.99, "bonds": 0.0})
        self.assertEqual(p_ok.cash_balance, 0.0)
        with self.assertRaises(ValidationError):
            create_portfolio("B2", "I1", "BadTol", "USD", 0.0, {"equities": 0.98})

    def test_us12_us13_quantity_and_exact_cash_boundaries(self):
        # Technique: BVA (exact cash consumption, full share sell, over-sell by epsilon)
        p = create_portfolio("B3", "I1", "Exact", "GBP", 1000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "ABC", "equities", 10.0, 100.0, allow_fractional=False)
        self.assertEqual(p.cash_balance, 0.0)
        with self.assertRaises(ValidationError):
            execute_buy_order(p, "ABC", "equities", 1.5, 10.0, allow_fractional=False)
        with self.assertRaises(InsufficientHoldingsError):
            execute_sell_order(p, "ABC", 10.01, 100.0)
        execute_sell_order(p, "ABC", 10.0, 100.0)
        self.assertEqual(p.cash_balance, 1000.0)

    def test_us14_to_us16_zero_portfolio_and_drift_boundaries(self):
        # Technique: BVA (zero total value, drift_threshold edges 0.0 and 0.5)
        p = create_portfolio("B4", "I1", "Empty", "EUR", 0.0, {"equities": 0.5, "bonds": 0.5}, "PREMIUM")
        val = calculate_portfolio_valuation(p, {})
        self.assertEqual(val["total_value"], 0.0)
        with self.assertRaises(ValidationError):
            check_rebalancing_needed(p, {}, 0.0)
        with self.assertRaises(ValidationError):
            check_rebalancing_needed(p, {}, 0.5)
        plan = generate_rebalance_plan(p, {}, 0.05, 0.0)
        self.assertFalse(plan["rebalance_required"])

    def test_us17_to_us20_boundaries(self):
        # Technique: BVA (withholding tax 0.0 and 0.5, split ratio == 1.0 invalid, months 1 and 600)
        p = create_portfolio("B5", "I1", "Div", "GBP", 2000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "DIV", "equities", 10.0, 100.0)
        d0 = process_dividend_payout(p, "DIV", 5.0, 100.0, 0.0, False)
        d50 = process_dividend_payout(p, "DIV", 5.0, 100.0, 0.5, False)
        self.assertEqual(d0["tax_withheld"], 0.0)
        self.assertEqual(d50["tax_withheld"], 25.0)

        with self.assertRaises(ValidationError):
            apply_corporate_action(p, "DIV", "SPLIT", 1.0, 100.0)
        with self.assertRaises(ValidationError):
            apply_corporate_action(p, "DIV", "REVERSE_SPLIT", 1.0, 100.0)

        conc = evaluate_concentration_risk(p, {"DIV": 100.0}, 1.0, 1.0)
        self.assertEqual(conc["risk_level"], "LOW")

        dca_1 = simulate_dca_schedule(100.0, 1, 0.0, 0.0, 0.0)
        self.assertEqual(dca_1["ending_balance"], 100.0)
        dca_600 = simulate_dca_schedule(100.0, 600, 0.05, 0.0, 0.0)
        self.assertGreater(dca_600["ending_balance"], 60000.0)
        with self.assertRaises(ValidationError):
            simulate_dca_schedule(100.0, 601, 0.05, 0.0, 0.0)


if __name__ == "__main__":
    unittest.main()
