"""US-11 (create_portfolio) - blackbox/boundary_value tests for shs16."""

import unittest

from investment_assistant.models import (
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)
from investment_assistant.portfolio_manager import create_portfolio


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

    def test_us11_allocation_sum_tolerance_boundaries(self):
        # Technique: BVA (sum == 0.99 valid, sum == 0.989 invalid, cash == 0.0 valid)
        p_ok = create_portfolio("B1", "I1", "Tol", "USD", 0.0, {"equities": 0.99, "bonds": 0.0})
        self.assertEqual(p_ok.cash_balance, 0.0)
        with self.assertRaises(ValidationError):
            create_portfolio("B2", "I1", "BadTol", "USD", 0.0, {"equities": 0.98})


if __name__ == "__main__":
    unittest.main()
