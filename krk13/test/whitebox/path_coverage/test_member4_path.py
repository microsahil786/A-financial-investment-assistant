"""White-Box Testing: Basis Path & Condition Coverage for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py
Target Modules: tax_and_advisory, storage, cli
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


class TestMember4PathCoverage(unittest.TestCase):
    """Independent path and compound condition coverage for Member 4."""

    def test_us32_us33_us35_compound_paths(self):
        # US-32 Path: holding_days >= 30 -> wash_sale_warning is False
        p = create_portfolio("PT4", "I1", "Path4", "GBP", 10000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "OLD_LOSER", "equities", 50.0, 100.0, wrapper="TAXABLE")
        p.holdings["OLD_LOSER"].holding_days = 45
        tlh = identify_tax_loss_harvesting(p, {"OLD_LOSER": 70.0})
        self.assertFalse(tlh[0]["wash_sale_warning"])

        # US-33 Path: single asset fits entirely into pension allowance without overflowing to ISA/TAXABLE
        alloc = optimize_account_wrapper_allocation(
            [{"ticker": "A", "amount": 4000.0, "expected_yield": 0.05, "expected_growth": 0.04}],
            isa_remaining_allowance=10000.0,
            pension_remaining_allowance=10000.0,
        )
        self.assertEqual(len(alloc["allocations"]), 1)
        self.assertEqual(alloc["allocations"][0]["wrapper"], "PENSION")

        # US-35 Path: price within (-stop_loss, +take_profit) and no drift -> empty alerts
        p_ok = create_portfolio("PT4B", "I1", "Calm", "GBP", 10000.0, {"equities": 0.5, "cash": 0.5}, "ZERO")
        execute_buy_order(p_ok, "EQ", "equities", 50.0, 100.0)
        self.assertEqual(generate_market_alerts(p_ok, {"EQ": 102.0}, 0.15, 0.30, 0.05), [])

    def test_us31_us34_us36_to_us40_paths(self):
        # US-31: gain below annual allowance -> taxable_gain == 0
        self.assertEqual(calculate_capital_gains_tax(2500.0, 0.0, 0.0, "HIGHER", 3000.0)["tax_due"], 0.0)
        # US-34: negative gross return -> fee_rating still computed cleanly
        self.assertEqual(evaluate_fee_impact(10000.0, 0.005, 0.002, -0.05, 3)["fee_rating"], "MODERATE_COST")
        # US-36: withdrawal rate > 0.055 even with positive return triggers LOWER_GUARDRAIL_CUT
        self.assertEqual(
            recommend_retirement_withdrawal(100000.0, 25, 7000.0, 0.03, 0.06)["rule_applied"],
            "LOWER_GUARDRAIL_CUT",
        )
        # US-37..US-40: empty portfolio report path (no holdings branch)
        state = create_sample_state()
        empty_p = create_portfolio("EMPTY", "INV-001", "Cash Only", "GBP", 1000.0, {"cash": 1.0}, "ZERO")
        state.portfolios["EMPTY"] = empty_p
        report = export_investment_report_text(state, "INV-001", "EMPTY", output_path=None)
        self.assertIn("(No active asset holdings)", report)

        with tempfile.TemporaryDirectory() as tmpdir:
            fp = os.path.join(tmpdir, "p.json")
            save_application_state(state, fp, create_backup=False)
            loaded = load_application_state(fp)
            self.assertIn("EMPTY", loaded.portfolios)
            self.assertEqual(process_cli_command(loaded, "LIST_INVESTORS")["status"], "OK")


if __name__ == "__main__":
    unittest.main()
