"""White-Box Research Component: Symbolic Execution for Member 2 (US-11..US-20).

Tool: Python unittest + coverage.py
Methodology:
    Symbolic execution derives Path Conditions (PC) over symbolic inputs
    (alpha_cash, alpha_qty, alpha_price, alpha_drift, etc.) and solves each
    feasible branch condition in the symbolic execution tree.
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


class TestMember2SymbolicExecution(unittest.TestCase):
    """Symbolic Execution path-condition verification for Member 2."""

    def test_symbolic_us12_buy_order_tree(self):
        # Symbolic vars: cash=alpha_c, qty=alpha_q, price=alpha_p, tier='ZERO'
        # PC1: alpha_q * alpha_p > alpha_c -> InsufficientFundsError
        # PC2: alpha_q * alpha_p <= alpha_c AND ticker NOT in holdings -> creates new Holding
        # PC3: alpha_q * alpha_p <= alpha_c AND ticker IN holdings -> weighted average cost update
        p = create_portfolio("SY1", "O1", "Sym", "GBP", 1000.0, {"equities": 1.0}, "ZERO")
        with self.assertRaises(InsufficientFundsError):
            execute_buy_order(p, "T", "equities", 11.0, 100.0)
        execute_buy_order(p, "T", "equities", 4.0, 100.0)
        execute_buy_order(p, "T", "equities", 6.0, 100.0)
        self.assertEqual(p.holdings["T"].quantity, 10.0)
        self.assertEqual(p.cash_balance, 0.0)

    def test_symbolic_us13_sell_order_tree(self):
        # Symbolic vars: held_qty=10, sell_qty=alpha_sq, days=alpha_d
        # PC1: alpha_sq < 10 AND alpha_d < 365 -> partial SHORT_TERM sale
        # PC2: alpha_sq == 10 AND alpha_d >= 365 -> full LONG_TERM sale & holding deleted
        p = create_portfolio("SY2", "O1", "SymSell", "GBP", 1000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "T", "equities", 10.0, 100.0)
        tx1 = execute_sell_order(p, "T", 4.0, 110.0)
        self.assertIn("SHORT_TERM", tx1.notes)
        p.holdings["T"].holding_days = 365
        tx2 = execute_sell_order(p, "T", 6.0, 110.0)
        self.assertIn("LONG_TERM", tx2.notes)
        self.assertNotIn("T", p.holdings)

    def test_symbolic_us11_us14_to_us20_tree(self):
        # PC across US-11, US-14..US-20
        p = create_portfolio("SY3", "O1", "SymAll", "GBP", 10000.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        execute_buy_order(p, "E", "equities", 80.0, 100.0, sector="TECH")
        val = calculate_portfolio_valuation(p, {"E": 100.0})
        self.assertEqual(val["total_value"], 10000.0)
        chk = check_rebalancing_needed(p, {"E": 100.0}, 0.05)
        self.assertTrue(chk["needs_rebalance"])
        plan = generate_rebalance_plan(p, {"E": 100.0}, 0.05, 50.0)
        self.assertEqual(plan["actions"][0]["action"], "SELL")
        div = process_dividend_payout(p, "E", 1.0, 100.0, 0.2, reinvest=True)
        self.assertEqual(div["mode"], "DRIP")
        corp = apply_corporate_action(p, "E", "SPLIT", 2.0, 100.0)
        self.assertEqual(corp["action_type"], "SPLIT")
        conc = evaluate_concentration_risk(p, {"E": 50.0}, 0.25, 0.40)
        self.assertEqual(conc["risk_level"], "HIGH")
        dca = simulate_dca_schedule(100.0, 12, 0.05, 0.0, 0.0)
        self.assertGreater(dca["ending_balance"], 1200.0)


if __name__ == "__main__":
    unittest.main()
