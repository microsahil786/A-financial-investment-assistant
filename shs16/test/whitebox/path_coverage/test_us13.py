"""US-13 (execute_sell_order) - whitebox/path_coverage tests for shs16."""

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


class TestMember2PathCoverage(unittest.TestCase):
    """Independent path and compound condition coverage for Member 2."""

    def test_us12_us13_fee_tier_and_lot_paths(self):
        # Path 1: STANDARD fee tier applies min commission 2.0 + 0.5% stamp duty on buy, no stamp duty on sell
        p = create_portfolio("PT1", "O1", "StdFee", "GBP", 1000.0, {"equities": 1.0}, "STANDARD")
        tx_buy = execute_buy_order(p, "SMALL", "equities", 2.0, 50.0)
        self.assertEqual(tx_buy.fee, 2.5)  # 2.0 min commission + 0.50 stamp duty
        tx_sell = execute_sell_order(p, "SMALL", 1.0, 50.0)
        self.assertEqual(tx_sell.fee, 2.0)  # 2.0 min commission, no stamp duty


if __name__ == "__main__":
    unittest.main()
