"""White-Box Research Component: Concolic Testing for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py
Methodology:
    Concrete seed execution records branch predicates, then systematically negates
    each predicate to generate concrete test inputs covering alternative branches.
"""

import os
import tempfile
import unittest

from investment_assistant.cli import create_sample_state, export_investment_report_text, process_cli_command
from investment_assistant.models import StorageError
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


class TestMember4ConcolicTesting(unittest.TestCase):
    """Concolic testing trace suites for Member 4."""

    def test_concolic_tax_and_advisory_negation_chain(self):
        # US-31 Seed 0 (is_tax_free_wrapper=True) -> negate -> False (BASIC) -> negate band -> HIGHER
        self.assertEqual(calculate_capital_gains_tax(10000.0, 0.0, 0.0, "BASIC", 3000.0, True)["tax_due"], 0.0)
        self.assertEqual(calculate_capital_gains_tax(10000.0, 0.0, 0.0, "BASIC", 3000.0, False)["tax_due"], 1260.0)
        self.assertEqual(calculate_capital_gains_tax(10000.0, 0.0, 0.0, "HIGHER", 3000.0, False)["tax_due"], 1680.0)

        # US-32 Seed 0 (gain -> excluded) -> negate (unrealized_pnl < 0) -> included
        p = create_portfolio("CC4", "I1", "Conc4", "GBP", 5000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "X", "equities", 10.0, 100.0, wrapper="TAXABLE")
        self.assertEqual(identify_tax_loss_harvesting(p, {"X": 120.0}), [])
        self.assertEqual(len(identify_tax_loss_harvesting(p, {"X": 60.0})), 1)

        # US-33..US-36 negation chains
        self.assertEqual(
            optimize_account_wrapper_allocation([{"ticker": "A", "amount": 1000.0, "expected_yield": 0.02, "expected_growth": 0.04}], 0.0, 0.0)["allocations"][0]["wrapper"],
            "TAXABLE",
        )
        self.assertEqual(evaluate_fee_impact(10000.0, 0.01, 0.002, 0.06, 5)["fee_rating"], "HIGH_COST")
        self.assertTrue(any(a.category == "TAKE_PROFIT" for a in generate_market_alerts(p, {"X": 145.0})))
        self.assertEqual(recommend_retirement_withdrawal(500000.0, 30, 20000.0, 0.02, 0.05)["rule_applied"], "INFLATION_ADJUSTED")

    def test_concolic_storage_and_cli_negation_chain(self):
        # US-37/38 Seed 0 (missing file -> StorageError) -> negate os.path.exists -> valid state loaded
        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            fp = os.path.join(tmpdir, "cc_state.json")
            with self.assertRaises(StorageError):
                load_application_state(fp)
            save_application_state(state, fp)
            loaded = load_application_state(fp)
            self.assertIn("INV-001", loaded.investors)

            # US-39/40 Seed 0 (output_path=None) -> negate -> output_path set
            export_investment_report_text(loaded, "INV-001", "PORT-001", None)
            out_fp = os.path.join(tmpdir, "cc_rep.txt")
            process_cli_command(loaded, "REPORT", {"investor_id": "INV-001", "portfolio_id": "PORT-001", "output_path": out_fp})
            self.assertTrue(os.path.exists(out_fp))


if __name__ == "__main__":
    unittest.main()
