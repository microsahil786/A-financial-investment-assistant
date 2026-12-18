"""US-40 (process_cli_command) - blackbox/boundary_value tests for krk13."""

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
    """Isolated blackbox/boundary_value tests for US-40."""

    def test_us37_to_us40_boundaries(self):
        # Technique: BVA (corrupt JSON, invalid schema_version, empty command)
        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_json = os.path.join(tmpdir, "bad.json")
            with open(bad_json, "w", encoding="utf-8") as h:
                h.write("{bad json")
            with self.assertRaises(StorageError):
                load_application_state(bad_json)

            bad_ver = os.path.join(tmpdir, "ver.json")
            with open(bad_ver, "w", encoding="utf-8") as h:
                h.write('{"schema_version": "9.9"}')
            with self.assertRaises(StorageError):
                load_application_state(bad_ver)

            # Save twice to verify backup creation path
            good = os.path.join(tmpdir, "state.json")
            save_application_state(state, good, create_backup=True)
            save_application_state(state, good, create_backup=True)
            self.assertTrue(os.path.exists(f"{good}.bak"))

        with self.assertRaises(ValidationError):
            export_investment_report_text(state, "UNKNOWN", "PORT-001")
        with self.assertRaises(ValidationError):
            process_cli_command(state, "   ")


if __name__ == "__main__":
    unittest.main()
