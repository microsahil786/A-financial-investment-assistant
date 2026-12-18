"""US-40 (process_cli_command) - whitebox/branch_coverage tests for krk13."""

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
    """Isolated whitebox/branch_coverage tests for US-40."""

    def test_us37_to_us40_branches(self):
        # Technique: Branch Coverage
        with self.assertRaises(ValidationError):
            save_application_state("not_state", "data/x.json")
        with self.assertRaises(ValidationError):
            save_application_state(ApplicationState(), " ")
        with self.assertRaises(ValidationError):
            load_application_state("")

        with tempfile.TemporaryDirectory() as tmpdir:
            list_json = os.path.join(tmpdir, "list.json")
            with open(list_json, "w", encoding="utf-8") as h:
                h.write("[1, 2, 3]")
            with self.assertRaises(StorageError):
                load_application_state(list_json)

            bad_struct = os.path.join(tmpdir, "bad_struct.json")
            with open(bad_struct, "w", encoding="utf-8") as h:
                h.write('{"schema_version": "1.0", "investors": {"I1": {"investor_id": "I1"}}}')
            with self.assertRaises(StorageError):
                load_application_state(bad_struct)

        state = create_sample_state()
        with self.assertRaises(ValidationError):
            export_investment_report_text(state, "INV-001", "NOPE")
        for cmd in ("BUY", "SELL", "VALUATION", "REBALANCE_CHECK"):
            with self.assertRaises(ValidationError):
                process_cli_command(state, cmd, {"portfolio_id": "MISSING", "ticker": "A", "asset_class": "equities", "quantity": 1, "price": 10})


if __name__ == "__main__":
    unittest.main()
