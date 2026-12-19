"""Black-Box Testing: Category-Partition (Specification-Based) for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py
Target Modules: tax_and_advisory, storage, cli
"""

import os
import tempfile
import unittest

from investment_assistant.cli import (
    create_sample_state,
    export_investment_report_text,
    process_cli_command,
)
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


class TestMember4CategoryPartition(unittest.TestCase):
    """Category-Partition specification tests for Member 4 (US-31..US-40)."""

    def test_us31_capital_gains_tax_partitions(self):
        # Technique: Category-Partition (BASIC, HIGHER, tax-free ISA, net loss carryforward)
        basic = calculate_capital_gains_tax(10000.0, 1000.0, 0.0, "BASIC", 3000.0, False)
        higher = calculate_capital_gains_tax(10000.0, 1000.0, 0.0, "HIGHER", 3000.0, False)
        isa = calculate_capital_gains_tax(10000.0, 0.0, 0.0, "HIGHER", 3000.0, True)
        loss = calculate_capital_gains_tax(2000.0, 5000.0, 1000.0, "BASIC")
        self.assertEqual(basic["tax_due"], 1080.0)
        self.assertEqual(higher["tax_due"], 1440.0)
        self.assertEqual(isa["tax_due"], 0.0)
        self.assertEqual(loss["remaining_carryforward_loss"], 4000.0)

    def test_us32_tax_loss_harvesting_partitions(self):
        # Technique: Category-Partition (taxable loser vs ISA loser vs winner)
        p = create_portfolio("T1", "I1", "Tax", "GBP", 15000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "LOSER_TAX", "equities", 50.0, 100.0, wrapper="TAXABLE")
        execute_buy_order(p, "LOSER_ISA", "equities", 50.0, 100.0, wrapper="ISA")
        execute_buy_order(p, "WINNER", "equities", 10.0, 100.0, wrapper="TAXABLE")
        res = identify_tax_loss_harvesting(p, {"LOSER_TAX": 80.0, "LOSER_ISA": 80.0, "WINNER": 120.0})
        self.assertEqual([r["ticker"] for r in res], ["LOSER_TAX"])
        self.assertTrue(res[0]["wash_sale_warning"])

    def test_us33_optimize_account_wrapper_partitions(self):
        # Technique: Category-Partition (assets overflowing Pension -> ISA -> Taxable)
        assets = [
            {"ticker": "HI_YIELD", "amount": 15000.0, "expected_yield": 0.06, "expected_growth": 0.05},
            {"ticker": "LOW_DRAG", "amount": 10000.0, "expected_yield": 0.01, "expected_growth": 0.03},
        ]
        res = optimize_account_wrapper_allocation(assets, isa_remaining_allowance=8000.0, pension_remaining_allowance=10000.0)
        wrappers = [a["wrapper"] for a in res["allocations"]]
        self.assertIn("PENSION", wrappers)
        self.assertIn("ISA", wrappers)
        self.assertIn("TAXABLE", wrappers)

    def test_us34_evaluate_fee_impact_partitions(self):
        # Technique: Category-Partition (LOW_COST, MODERATE_COST, HIGH_COST)
        low = evaluate_fee_impact(50000.0, 0.0015, 0.0015, 0.07, 10)
        high = evaluate_fee_impact(50000.0, 0.0080, 0.0040, 0.07, 10)
        self.assertEqual(low["fee_rating"], "LOW_COST")
        self.assertEqual(high["fee_rating"], "HIGH_COST")

    def test_us35_generate_market_alerts_partitions(self):
        # Technique: Category-Partition (STOP_LOSS, TAKE_PROFIT, MISSING_PRICE, REBALANCE_DRIFT)
        p = create_portfolio("A1", "I1", "Alerts", "GBP", 10000.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        execute_buy_order(p, "DROP", "equities", 40.0, 100.0)
        execute_buy_order(p, "BOOM", "equities", 20.0, 100.0)
        execute_buy_order(p, "NOPRICE", "bonds", 10.0, 100.0)
        alerts = generate_market_alerts(p, {"DROP": 70.0, "BOOM": 150.0})
        cats = {a.category for a in alerts}
        self.assertIn("STOP_LOSS", cats)
        self.assertIn("TAKE_PROFIT", cats)
        self.assertIn("MISSING_PRICE", cats)

    def test_us36_retirement_withdrawal_partitions(self):
        # Technique: Category-Partition (INITIAL_SWR, LOWER_GUARDRAIL_CUT, UPPER_GUARDRAIL_RAISE)
        init = recommend_retirement_withdrawal(500000.0, 30, 0.0, 0.025, 0.05)
        cut = recommend_retirement_withdrawal(400000.0, 25, 25000.0, 0.03, -0.15)
        raise_w = recommend_retirement_withdrawal(800000.0, 25, 20000.0, 0.02, 0.12)
        self.assertEqual(init["rule_applied"], "INITIAL_SWR")
        self.assertEqual(cut["rule_applied"], "LOWER_GUARDRAIL_CUT")
        self.assertEqual(raise_w["rule_applied"], "UPPER_GUARDRAIL_RAISE")

    def test_us37_and_us38_storage_save_and_load_partitions(self):
        # Technique: Category-Partition (valid round-trip vs missing file)
        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            fpath = os.path.join(tmpdir, "state.json")
            meta = save_application_state(state, fpath)
            self.assertEqual(meta["investor_count"], 1)
            loaded = load_application_state(fpath)
            self.assertIn("INV-001", loaded.investors)
            self.assertIn("PORT-001", loaded.portfolios)
            with self.assertRaises(StorageError):
                load_application_state(os.path.join(tmpdir, "missing.json"))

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
