"""Black-Box Testing: Boundary Value Analysis for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py
Target Modules: tax_and_advisory, storage, cli
"""

import os
import tempfile
import unittest

from investment_assistant.cli import create_sample_state, export_investment_report_text, process_cli_command
from investment_assistant.models import StorageError, ValidationError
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


class TestMember4BoundaryValue(unittest.TestCase):
    """Boundary Value Analysis tests for Member 4."""

    def test_us31_us32_tax_boundaries(self):
        # Technique: BVA (net_gain == annual_allowance -> 0 tax; loss == min_loss_threshold)
        at_allow = calculate_capital_gains_tax(3000.0, 0.0, 0.0, "BASIC", 3000.0)
        above_allow = calculate_capital_gains_tax(3001.0, 0.0, 0.0, "BASIC", 3000.0)
        self.assertEqual(at_allow["tax_due"], 0.0)
        self.assertGreater(above_allow["tax_due"], 0.0)

        p = create_portfolio("TB1", "I1", "BVA", "GBP", 5000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "EDGE", "equities", 10.0, 100.0, wrapper="TAXABLE")
        # Loss = 250.0 exactly == min_loss_threshold -> tax_saving=50 > cost=10 -> included
        res = identify_tax_loss_harvesting(p, {"EDGE": 75.0}, min_loss_threshold=250.0, estimated_trade_cost=10.0)
        self.assertEqual(len(res), 1)
        # Loss = 249.90 < 250 -> excluded
        res_below = identify_tax_loss_harvesting(p, {"EDGE": 75.01}, min_loss_threshold=250.0, estimated_trade_cost=10.0)
        self.assertEqual(len(res_below), 0)

    def test_us33_to_us36_boundaries(self):
        # Technique: BVA
        res_zero = optimize_account_wrapper_allocation(
            [{"ticker": "A", "amount": 500.0, "expected_yield": 0.0, "expected_growth": 0.0}],
            0.0,
            0.0,
        )
        self.assertEqual(res_zero["allocations"][0]["wrapper"], "TAXABLE")

        # Fee boundaries: 0.0035 LOW_COST vs 0.0085 MODERATE_COST vs 0.15 invalid
        self.assertEqual(evaluate_fee_impact(10000.0, 0.0035, 0.0, 0.06, 1)["fee_rating"], "LOW_COST")
        self.assertEqual(evaluate_fee_impact(10000.0, 0.0085, 0.0, 0.06, 1)["fee_rating"], "MODERATE_COST")
        with self.assertRaises(ValidationError):
            evaluate_fee_impact(10000.0, 0.10, 0.05, 0.06, 1)

        # Alerts exact threshold edges (-15% stop loss, +30% take profit)
        p = create_portfolio("AB1", "I1", "AlertBVA", "GBP", 5000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "A", "equities", 10.0, 100.0)
        alerts_edge = generate_market_alerts(p, {"A": 85.0}, stop_loss_pct=0.15, take_profit_pct=0.30, drift_threshold=0.45)
        self.assertTrue(any(a.category == "STOP_LOSS" for a in alerts_edge))

        # Withdrawal boundary: years == 1 and 60
        w1 = recommend_retirement_withdrawal(100000.0, 1, 0.0, 0.0, 0.05)
        self.assertEqual(w1["effective_withdrawal_rate"], 0.045)
        with self.assertRaises(ValidationError):
            recommend_retirement_withdrawal(100000.0, 61, 0.0, 0.0, 0.05)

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
