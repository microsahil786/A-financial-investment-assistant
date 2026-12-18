"""US-13 (execute_sell_order) - whitebox/symbolic_execution tests for shs16."""

import unittest

from investment_assistant.models import (
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)
from investment_assistant.portfolio_manager import execute_sell_order


def create_portfolio(portfolio_id, owner_id, name, currency, initial_cash, target_allocation, fee_tier='STANDARD'):
    return Portfolio(portfolio_id=portfolio_id, owner_id=owner_id, name=name, currency=currency, cash_balance=float(initial_cash), target_allocation=dict(target_allocation), fee_tier=fee_tier)


def execute_buy_order(portfolio, ticker, asset_class, quantity, price, allow_fractional=True, sector='GENERAL', wrapper='TAXABLE'):
    if not allow_fractional and quantity != int(quantity):
        raise ValidationError('Fractional shares disallowed.')
    val = quantity * price
    fee = round((max(2.0, val * 0.0025) + val * 0.005) if portfolio.fee_tier == 'STANDARD' else 0.0, 2)
    cost = round(val + fee, 2)
    portfolio.cash_balance = round(portfolio.cash_balance - cost, 2)
    portfolio.holdings[ticker] = Holding(ticker=ticker, asset_class=asset_class, quantity=float(quantity), average_cost=round(cost / quantity, 4), sector=sector, currency=portfolio.currency, wrapper=wrapper)
    return Transaction(tx_id='TX-0001', tx_type='BUY', ticker=ticker, quantity=float(quantity), price=float(price), fee=fee)


class TestMember2SymbolicExecution(unittest.TestCase):
    """Symbolic Execution path-condition verification for Member 2."""

    def test_symbolic_us13_sell_order_tree(self):
        # Symbolic vars: held_qty=10, sell_qty=alpha_sq, days=alpha_d
        # PC1: alpha_sq < 10 AND alpha_d < 365 -> partial SHORT_TERM sale
        # PC2: alpha_sq == 10 AND alpha_d >= 365 -> full LONG_TERM sale & holding deleted
        p = create_portfolio("SY2", "O1", "SymSell", "GBP", 1000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "T", "equities", 10.0, 100.0)
        tx1 = execute_sell_order(p, "T", 4.0, 110.0)
        self.assertIn("SHORT_TERM", tx1.notes)
        p.holdings["T"].holding_days = 365
        tx2 = execute_sell_order(p, "T", 6.0, 110.0)
        self.assertIn("LONG_TERM", tx2.notes)
        self.assertNotIn("T", p.holdings)


if __name__ == "__main__":
    unittest.main()
