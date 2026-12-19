"""White-Box Testing: Statement Coverage for Member 4 (US-31..US-40).

Tool: Python unittest + coverage.py
Target Modules: tax_and_advisory, storage, cli
"""

import os
import tempfile
import unittest
from io import StringIO
from unittest.mock import patch

from investment_assistant.cli import (
    create_sample_state,
    export_investment_report_text,
    process_cli_command,
    run_interactive_cli,
)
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


class TestMember4StatementCoverage(unittest.TestCase):
    """Statement coverage tests for Member 4."""

    def test_all_member4_statements(self):
        # Technique: Statement Coverage
        calculate_capital_gains_tax(15000.0, 2000.0, 500.0, "ADDITIONAL", 3000.0, False)
        p = create_portfolio("ST4", "I1", "TaxStmt", "GBP", 10000.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        execute_buy_order(p, "A", "equities", 50.0, 100.0, wrapper="TAXABLE")
        identify_tax_loss_harvesting(p, {"A": 70.0})
        optimize_account_wrapper_allocation(
            [{"ticker": "A", "amount": 5000.0, "expected_yield": 0.04, "expected_growth": 0.05}],
            3000.0,
            1000.0,
        )
        evaluate_fee_impact(25000.0, 0.005, 0.002, 0.06, 5)
        generate_market_alerts(p, {"A": 140.0})
        recommend_retirement_withdrawal(500000.0, 20, 18000.0, 0.02, 0.06)

        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            fp = os.path.join(tmpdir, "stmt.json")
            save_application_state(state, fp, False)
            load_application_state(fp)
            export_investment_report_text(state, "INV-001", "PORT-001", os.path.join(tmpdir, "rep.txt"))

            process_cli_command(state, "LIST_INVESTORS")
            process_cli_command(state, "LIST_PORTFOLIOS")
            process_cli_command(
                state,
                "CREATE_INVESTOR",
                {
                    "investor_id": "INV-002",
                    "name": "Sam",
                    "age": 29,
                    "annual_income": 55000,
                    "monthly_expenses": 1800,
                    "liquid_savings": 12000,
                },
            )
            process_cli_command(
                state,
                "CREATE_PORTFOLIO",
                {
                    "portfolio_id": "PORT-002",
                    "owner_id": "INV-002",
                    "name": "Starter",
                    "initial_cash": 4000,
                    "target_allocation": {"equities": 0.7, "bonds": 0.3},
                },
            )
            process_cli_command(state, "BUY", {"portfolio_id": "PORT-002", "ticker": "VWRL", "asset_class": "equities", "quantity": 10, "price": 100})
            process_cli_command(state, "SELL", {"portfolio_id": "PORT-002", "ticker": "VWRL", "quantity": 2, "price": 110})
            process_cli_command(state, "REBALANCE_CHECK", {"portfolio_id": "PORT-002"})
            process_cli_command(state, "TAX_CALC", {"realized_gains": 8000})
            process_cli_command(
                state,
                "RANK_CANDIDATES",
                {"candidates": [{"ticker": "VWRL", "risk_tier": 3, "expected_return": 0.08, "volatility": 0.14}], "risk_category": "BALANCED"},
            )
            process_cli_command(state, "SAVE", {"file_path": fp})
            process_cli_command(state, "LOAD", {"file_path": fp})
            process_cli_command(state, "REPORT", {"investor_id": "INV-002", "portfolio_id": "PORT-002"})

            # Exercise interactive CLI menu loop with mocked stdin/stdout
            inputs = [
                "1",
                "2", "INV-003", "Dana", "31", "65000", "2000", "15000", "0",
                "3", "PORT-001", "AAPL", "equities", "2", "150",
                "4", "PORT-001", "AAPL", "1", "155",
                "5", "PORT-001",
                "6", "INV-001", "PORT-001",
                "7",
                "8",
                "99",
                "0",
            ]
            with patch("builtins.input", side_effect=inputs), patch("sys.stdout", new_callable=StringIO) as buf:
                run_interactive_cli(os.path.join(tmpdir, "interactive_state.json"))
                self.assertIn("Goodbye.", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
