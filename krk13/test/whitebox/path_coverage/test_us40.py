"""US-40 (process_cli_command) - whitebox/path_coverage tests for krk13."""

import json
import os
import tempfile
import unittest

from investment_assistant.models import ApplicationState, Holding, Portfolio, StorageError, ValidationError
from investment_assistant.portfolio_manager import create_portfolio, execute_buy_order
from investment_assistant.cli import create_sample_state, export_investment_report_text, process_cli_command
from investment_assistant.storage import load_application_state, save_application_state
from investment_assistant.tax_and_advisory import (
    calculate_capital_gains_tax,
    evaluate_fee_impact,
    generate_market_alerts,
    identify_tax_loss_harvesting,
    optimize_account_wrapper_allocation,
    recommend_retirement_withdrawal,
)


class TestUS40(unittest.TestCase):
    """Isolated whitebox/path_coverage tests for US-40."""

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
