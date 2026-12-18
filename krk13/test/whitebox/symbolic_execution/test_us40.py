"""US-40 (process_cli_command) - whitebox/symbolic_execution tests for krk13."""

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
    """Isolated whitebox/symbolic_execution tests for US-40."""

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
