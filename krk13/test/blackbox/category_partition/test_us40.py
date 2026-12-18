"""US-40 (process_cli_command) - blackbox/category_partition tests for krk13."""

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
    """Isolated blackbox/category_partition tests for US-40."""

    def test_us39_and_us40_report_and_cli_partitions(self):
        # Technique: Category-Partition (REPORT export + CLI command dispatch)
        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            out_txt = os.path.join(tmpdir, "report.txt")
            report = export_investment_report_text(state, "INV-001", "PORT-001", out_txt)
            self.assertTrue(os.path.exists(out_txt))
            self.assertIn("FINANCIAL INVESTMENT ASSISTANT REPORT", report)

        help_res = process_cli_command(state, "HELP")
        self.assertEqual(help_res["status"], "OK")
        with self.assertRaises(ValidationError):
            process_cli_command(state, "NONEXISTENT_CMD")


if __name__ == "__main__":
    unittest.main()
