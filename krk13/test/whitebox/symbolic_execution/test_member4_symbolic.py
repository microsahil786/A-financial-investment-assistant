"""White-Box Research Component: Symbolic Execution for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py
Methodology:
    Symbolic Execution derives Path Conditions (PC) over symbolic variables
    (alpha_gains, alpha_losses, alpha_carry, alpha_isa, alpha_pension, alpha_wr)
    and solves concrete inputs verifying each path condition.
"""

import os
import tempfile
import unittest

from investment_assistant.cli import create_sample_state, export_investment_report_text, process_cli_command
from investment_assistant.portfolio_manager import create_portfolio, execute_buy_order
from investment_assistant.storage import load_application_state, save_application_state
from investment_assistant.tax_and_advisory import (
    calculate_capital_gains_tax,
    evaluate_fee_impact,
    generate_market_alerts,
    identify_tax_loss_harvesting,
    optimize_account_wrapper_allocation,
    recommend_retirement_withdrawal,
)


class TestMember4SymbolicExecution(unittest.TestCase):
    """Symbolic Execution path-condition verification for Member 4."""

    def test_symbolic_us31_cgt_tree(self):
        # Symbolic vars: g=alpha_gains, l=alpha_losses, c=alpha_carry, free=alpha_free
        # PC1: free == True -> tax_due = 0, carryforward = l + c
        # PC2: free == False AND g - (l + c) <= 0 -> tax_due = 0, carryforward = |(g - l - c)|
        # PC3: free == False AND g - (l + c) > allowance AND band == 'HIGHER' -> tax_due = (net - allow) * 0.24
        self.assertEqual(calculate_capital_gains_tax(5000.0, 100.0, 50.0, "BASIC", 3000.0, True)["remaining_carryforward_loss"], 150.0)
        self.assertEqual(calculate_capital_gains_tax(1000.0, 1500.0, 500.0, "BASIC", 3000.0, False)["remaining_carryforward_loss"], 1000.0)
        self.assertEqual(calculate_capital_gains_tax(8000.0, 0.0, 0.0, "HIGHER", 3000.0, False)["tax_due"], 1200.0)

    def test_symbolic_us32_to_us36_trees(self):
        # US-32 PC: wrapper=='TAXABLE' AND (price - avg_cost)*qty <= -min_loss AND saving > cost
        p = create_portfolio("SY4", "I1", "Sym4", "GBP", 10000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "S", "equities", 10.0, 100.0, wrapper="TAXABLE")
        self.assertEqual(len(identify_tax_loss_harvesting(p, {"S": 60.0})), 1)
        # US-33 PC: amount > pension_left AND (amount - pension_left) > isa_left -> splits across PENSION, ISA, TAXABLE
        res = optimize_account_wrapper_allocation([{"ticker": "X", "amount": 10000.0, "expected_yield": 0.05, "expected_growth": 0.05}], 3000.0, 4000.0)
        self.assertEqual(len(res["allocations"]), 3)
        # US-34 PC: total_fee_rate <= 0.0035 -> LOW_COST
        self.assertEqual(evaluate_fee_impact(10000.0, 0.002, 0.001, 0.07, 10)["fee_rating"], "LOW_COST")
        # US-35 PC: change_pct <= -stop_loss_pct -> STOP_LOSS
        self.assertTrue(any(a.category == "STOP_LOSS" for a in generate_market_alerts(p, {"S": 80.0})))
        # US-36 PC: prior > 0 AND wr < 0.032 AND return > 0.08 -> UPPER_GUARDRAIL_RAISE
        self.assertEqual(recommend_retirement_withdrawal(1000000.0, 25, 25000.0, 0.02, 0.12)["rule_applied"], "UPPER_GUARDRAIL_RAISE")

    def test_symbolic_us37_to_us40_trees(self):
        # PC across save -> load -> report -> CLI
        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            fp = os.path.join(tmpdir, "sym.json")
            save_application_state(state, fp)
            loaded = load_application_state(fp)
            txt = export_investment_report_text(loaded, "INV-001", "PORT-001")
            self.assertIn("INV-001", txt)
            self.assertEqual(process_cli_command(loaded, "HELP")["status"], "OK")


if __name__ == "__main__":
    unittest.main()
