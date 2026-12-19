"""Black-Box Testing: Category-Partition (Specification-Based) for Member 2 (US-11..US-20).

Tool: Python unittest + coverage.py
Target Module: investment_assistant.portfolio_manager
"""

import unittest

from investment_assistant.models import (
    InsufficientFundsError,
    InsufficientHoldingsError,
    ValidationError,
)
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


class TestMember2CategoryPartition(unittest.TestCase):
    """Category-Partition specification tests for Member 2 (US-11..US-20)."""

    def _base_portfolio(self, fee_tier="STANDARD", cash=10000.0):
        return create_portfolio(
            "P1",
            "INV1",
            "Balanced Core",
            "GBP",
            cash,
            {"equities": 0.6, "bonds": 0.3, "cash": 0.1},
            fee_tier,
        )

    def test_us11_create_portfolio_partitions(self):
        # Technique: Category-Partition (valid currencies/tiers vs invalid weights/currency)
        p = self._base_portfolio("ZERO", 5000.0)
        self.assertEqual(p.fee_tier, "ZERO")
        with self.assertRaises(ValidationError):
            create_portfolio("P2", "I1", "BadCur", "JPY", 1000, {"equities": 1.0})
        with self.assertRaises(ValidationError):
            create_portfolio("P3", "I1", "BadSum", "GBP", 1000, {"equities": 0.5})

    def test_us12_execute_buy_order_partitions(self):
        # Technique: Category-Partition (new holding, existing holding average-up, insufficient funds)
        p = self._base_portfolio("ZERO", 5000.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 100.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 120.0)
        self.assertEqual(p.holdings["VWRL"].quantity, 20.0)
        self.assertEqual(p.holdings["VWRL"].average_cost, 110.0)
        with self.assertRaises(InsufficientFundsError):
            execute_buy_order(p, "VWRL", "equities", 100.0, 100.0)

    def test_us13_execute_sell_order_partitions(self):
        # Technique: Category-Partition (partial sell, full sell, unheld ticker)
        p = self._base_portfolio("ZERO", 5000.0)
        execute_buy_order(p, "VWRL", "equities", 20.0, 100.0)
        tx1 = execute_sell_order(p, "VWRL", 5.0, 120.0)
        self.assertEqual(tx1.realized_pnl, 100.0)
        execute_sell_order(p, "VWRL", 15.0, 120.0)
        self.assertNotIn("VWRL", p.holdings)
        with self.assertRaises(InsufficientHoldingsError):
            execute_sell_order(p, "MISSING", 1.0, 10.0)

    def test_us14_calculate_portfolio_valuation_partitions(self):
        # Technique: Category-Partition (supplied market price vs fallback average cost)
        p = self._base_portfolio("ZERO", 2000.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 100.0)
        val = calculate_portfolio_valuation(p, {"VWRL": 120.0})
        self.assertEqual(val["total_value"], 2200.0)
        self.assertEqual(val["unrealized_pnl"], 200.0)

    def test_us15_and_us16_rebalance_partitions(self):
        # Technique: Category-Partition (balanced vs drifted portfolio -> rebalance plan)
        p = self._base_portfolio("ZERO", 10000.0)
        execute_buy_order(p, "VWRL", "equities", 85.0, 100.0)
        check = check_rebalancing_needed(p, {"VWRL": 100.0}, 0.05)
        self.assertTrue(check["needs_rebalance"])
        plan = generate_rebalance_plan(p, {"VWRL": 100.0}, 0.05, 100.0)
        self.assertTrue(plan["rebalance_required"])
        self.assertTrue(any(a["action"] == "SELL" for a in plan["actions"]))

    def test_us17_process_dividend_payout_partitions(self):
        # Technique: Category-Partition (CASH dividend vs DRIP reinvestment)
        p = self._base_portfolio("ZERO", 1000.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 100.0)
        cash_div = process_dividend_payout(p, "VWRL", 10.0, 100.0, 0.10, reinvest=False)
        self.assertEqual(cash_div["mode"], "CASH")
        self.assertEqual(cash_div["net_dividend"], 90.0)
        drip_div = process_dividend_payout(p, "VWRL", 10.0, 100.0, 0.10, reinvest=True)
        self.assertEqual(drip_div["mode"], "DRIP")
        self.assertGreater(drip_div["shares_added"], 0.0)

    def test_us18_apply_corporate_action_partitions(self):
        # Technique: Category-Partition (SPLIT, REVERSE_SPLIT, MERGER)
        p = self._base_portfolio("ZERO", 5000.0)
        execute_buy_order(p, "AAPL", "equities", 5.0, 200.0)
        apply_corporate_action(p, "AAPL", "SPLIT", 2.0, 200.0)
        self.assertEqual(p.holdings["AAPL"].quantity, 10.0)
        apply_corporate_action(p, "AAPL", "REVERSE_SPLIT", 0.3, 100.0)
        self.assertEqual(p.holdings["AAPL"].quantity, 3.0)
        res_m = apply_corporate_action(p, "AAPL", "MERGER", 1.5, 100.0, "AAPL_NEW")
        self.assertEqual(res_m["target_ticker"], "AAPL_NEW")

    def test_us19_evaluate_concentration_risk_partitions(self):
        # Technique: Category-Partition (LOW vs MEDIUM/HIGH concentration risk)
        p = self._base_portfolio("ZERO", 10000.0)
        execute_buy_order(p, "TECH1", "equities", 80.0, 100.0, sector="TECH")
        risk = evaluate_concentration_risk(p, {"TECH1": 100.0}, 0.25, 0.40)
        self.assertEqual(risk["risk_level"], "HIGH")

    def test_us20_simulate_dca_schedule_partitions(self):
        # Technique: Category-Partition (positive return vs zero fee)
        res = simulate_dca_schedule(500.0, 24, 0.08, 0.005, 1000.0)
        self.assertEqual(res["total_contributed"], 13000.0)
        self.assertGreater(res["ending_balance"], 13000.0)


if __name__ == "__main__":
    unittest.main()
