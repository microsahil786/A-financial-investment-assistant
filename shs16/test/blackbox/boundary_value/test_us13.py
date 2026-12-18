"""US-13 (execute_sell_order) - blackbox/boundary_value tests for shs16."""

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


class TestMember2BoundaryValue(unittest.TestCase):
    """Boundary Value Analysis tests for Member 2."""

    def test_us12_us13_quantity_and_exact_cash_boundaries(self):
        # Technique: BVA (exact cash consumption, full share sell, over-sell by epsilon)
        p = create_portfolio("B3", "I1", "Exact", "GBP", 1000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "ABC", "equities", 10.0, 100.0, allow_fractional=False)
        self.assertEqual(p.cash_balance, 0.0)
        with self.assertRaises(ValidationError):
            execute_buy_order(p, "ABC", "equities", 1.5, 10.0, allow_fractional=False)
        with self.assertRaises(InsufficientHoldingsError):
            execute_sell_order(p, "ABC", 10.01, 100.0)
        execute_sell_order(p, "ABC", 10.0, 100.0)
        self.assertEqual(p.cash_balance, 1000.0)


if __name__ == "__main__":
    unittest.main()
