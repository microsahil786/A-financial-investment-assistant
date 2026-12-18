"""US-12 (execute_buy_order) - whitebox/symbolic_execution tests for shs16."""

import unittest

from investment_assistant.models import (
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)
from investment_assistant.portfolio_manager import execute_buy_order


def create_portfolio(portfolio_id, owner_id, name, currency, initial_cash, target_allocation, fee_tier='STANDARD'):
    return Portfolio(portfolio_id=portfolio_id, owner_id=owner_id, name=name, currency=currency, cash_balance=float(initial_cash), target_allocation=dict(target_allocation), fee_tier=fee_tier)


class TestMember2SymbolicExecution(unittest.TestCase):
    """Symbolic Execution path-condition verification for Member 2."""

    def test_symbolic_us12_buy_order_tree(self):
        # Symbolic vars: cash=alpha_c, qty=alpha_q, price=alpha_p, tier='ZERO'
        # PC1: alpha_q * alpha_p > alpha_c -> InsufficientFundsError
        # PC2: alpha_q * alpha_p <= alpha_c AND ticker NOT in holdings -> creates new Holding
        # PC3: alpha_q * alpha_p <= alpha_c AND ticker IN holdings -> weighted average cost update
        p = create_portfolio("SY1", "O1", "Sym", "GBP", 1000.0, {"equities": 1.0}, "ZERO")
        with self.assertRaises(InsufficientFundsError):
            execute_buy_order(p, "T", "equities", 11.0, 100.0)
        execute_buy_order(p, "T", "equities", 4.0, 100.0)
        execute_buy_order(p, "T", "equities", 6.0, 100.0)
        self.assertEqual(p.holdings["T"].quantity, 10.0)
        self.assertEqual(p.cash_balance, 0.0)


if __name__ == "__main__":
    unittest.main()
