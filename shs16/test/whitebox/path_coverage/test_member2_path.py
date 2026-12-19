"""White-Box Testing: Basis Path & Condition Coverage for Member 2 (US-11..US-20).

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


class TestMember2PathCoverage(unittest.TestCase):
    """Independent path and compound condition coverage for Member 2."""

    def test_us12_us13_fee_tier_and_lot_paths(self):
        # Path 1: STANDARD fee tier applies min commission 2.0 + 0.5% stamp duty on buy, no stamp duty on sell
        p = create_portfolio("PT1", "O1", "StdFee", "GBP", 1000.0, {"equities": 1.0}, "STANDARD")
        tx_buy = execute_buy_order(p, "SMALL", "equities", 2.0, 50.0)
        self.assertEqual(tx_buy.fee, 2.5)  # 2.0 min commission + 0.50 stamp duty
        tx_sell = execute_sell_order(p, "SMALL", 1.0, 50.0)
        self.assertEqual(tx_sell.fee, 2.0)  # 2.0 min commission, no stamp duty

    def test_us15_us16_relative_drift_and_min_trade_filter_path(self):
        # Path: abs_drift <= drift_threshold (0.05) BUT relative_drift > 0.25 on target >= 0.10 -> triggers breach!
        p = create_portfolio("PT2", "O1", "RelDrift", "GBP", 10000.0, {"equities": 0.80, "bonds": 0.16, "cash": 0.04}, "ZERO")
        execute_buy_order(p, "EQ", "equities", 84.0, 100.0)
        execute_buy_order(p, "BD", "bonds", 11.5, 100.0)  # actual bonds = 0.115; abs drift = -0.045 <= 0.05; rel = 0.281 > 0.25
        chk = check_rebalancing_needed(p, {"EQ": 100.0, "BD": 100.0}, drift_threshold=0.05)
        self.assertTrue(chk["needs_rebalance"])
        self.assertIn("bonds", chk["breached_classes"])
        # Path: min_trade_value filters out all small actions -> rebalance_required becomes False
        plan_filtered = generate_rebalance_plan(p, {"EQ": 100.0, "BD": 100.0}, drift_threshold=0.05, min_trade_value=5000.0)
        self.assertFalse(plan_filtered["rebalance_required"])

    def test_us17_us18_us19_us20_remaining_paths(self):
        # Path: merger into brand new ticker (target_ticker not previously in holdings)
        p = create_portfolio("PT3", "O1", "MergeNew", "USD", 5000.0, {"equities": 1.0}, "PREMIUM")
        execute_buy_order(p, "OLD", "equities", 10.0, 100.0)
        res = apply_corporate_action(p, "OLD", "MERGER", 2.0, 100.0, "NEW")
        self.assertEqual(res["target_ticker"], "NEW")
        self.assertEqual(p.holdings["NEW"].quantity, 20.0)

        # Path: empty portfolio concentration check (total_val == 0)
        p_empty = create_portfolio("PT4", "O1", "Empty", "USD", 0.0, {"equities": 1.0}, "ZERO")
        self.assertEqual(evaluate_concentration_risk(p_empty, {})["risk_level"], "LOW")

        # Additional valuation, dividend, and DCA paths
        self.assertGreater(calculate_portfolio_valuation(p, {"NEW": 55.0})["total_value"], 0.0)
        self.assertEqual(process_dividend_payout(p, "NEW", 1.0, 55.0, 0.0, False)["tax_withheld"], 0.0)
        self.assertGreater(simulate_dca_schedule(200.0, 10, 0.05, 0.001, 1000.0)["ending_balance"], 3000.0)


if __name__ == "__main__":
    unittest.main()
