"""White-Box Testing: Branch Coverage for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py (--branch)
Target Modules: tax_and_advisory, storage, cli
"""

import os
import tempfile
import unittest

from investment_assistant.cli import create_sample_state, export_investment_report_text, process_cli_command
from investment_assistant.models import ApplicationState, StorageError, ValidationError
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


class TestMember4BranchCoverage(unittest.TestCase):
    """Branch coverage tests for Member 4."""

    def test_us31_to_us36_validation_and_decision_branches(self):
        # Technique: Branch Coverage
        with self.assertRaises(ValidationError):
            calculate_capital_gains_tax(-1.0, 0.0, 0.0, "BASIC")
        with self.assertRaises(ValidationError):
            calculate_capital_gains_tax(1000.0, 0.0, 0.0, "CORPORATE")

        p = create_portfolio("BR4", "I1", "TaxBr", "GBP", 5000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "A", "equities", 10.0, 100.0, wrapper="TAXABLE")
        with self.assertRaises(ValidationError):
            identify_tax_loss_harvesting(p, {}, -1.0, 5.0)
        with self.assertRaises(ValidationError):
            identify_tax_loss_harvesting(p, "bad_dict")
        # Loss below trade cost benefit -> skipped
        self.assertEqual(identify_tax_loss_harvesting(p, {"A": 99.0}, min_loss_threshold=5.0, estimated_trade_cost=50.0), [])

        with self.assertRaises(ValidationError):
            optimize_account_wrapper_allocation([], 1000.0, 1000.0)
        with self.assertRaises(ValidationError):
            optimize_account_wrapper_allocation([{"ticker": "A", "amount": 100.0}], -1.0, 1000.0)
        with self.assertRaises(ValidationError):
            optimize_account_wrapper_allocation([{"ticker": "", "amount": 100.0}], 1000.0, 1000.0)

        with self.assertRaises(ValidationError):
            evaluate_fee_impact(0.0, 0.002, 0.001, 0.05, 5)
        with self.assertRaises(ValidationError):
            evaluate_fee_impact(1000.0, 0.002, 0.001, 0.9, 5)
        with self.assertRaises(ValidationError):
            evaluate_fee_impact(1000.0, 0.002, 0.001, 0.05, 0)

        with self.assertRaises(ValidationError):
            generate_market_alerts(p, {"A": 100.0}, stop_loss_pct=0.0)
        with self.assertRaises(ValidationError):
            generate_market_alerts(p, {"A": 100.0}, take_profit_pct=0.0)
        with self.assertRaises(ValidationError):
            generate_market_alerts(p, {"A": -5.0})

        with self.assertRaises(ValidationError):
            recommend_retirement_withdrawal(-100.0, 20, 0.0, 0.02, 0.05)
        with self.assertRaises(ValidationError):
            recommend_retirement_withdrawal(100000.0, 20, -10.0, 0.02, 0.05)
        with self.assertRaises(ValidationError):
            recommend_retirement_withdrawal(100000.0, 20, 0.0, 0.5, 0.05)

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
