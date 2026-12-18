"""US-17 (process_dividend_payout) - blackbox/category_partition tests for shs16."""

import unittest

from investment_assistant.models import (
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)
from investment_assistant.portfolio_manager import process_dividend_payout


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


class TestMember2CategoryPartition(unittest.TestCase):
    """Category-Partition specification tests for Member 2 (US-11..US-20)."""

    def _base_portfolio(self, fee_tier="STANDARD", cash=10000.0):
        return create_portfolio(
            "P1",
            "INV1",
            "Balanced Core",
            "GBP",
            cash,
            {"equities": 0.6, "bonds": 0.3, "cash": 0.1},
            fee_tier,
        )

    def test_us17_process_dividend_payout_partitions(self):
        # Technique: Category-Partition (CASH dividend vs DRIP reinvestment)
        p = self._base_portfolio("ZERO", 1000.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 100.0)
        cash_div = process_dividend_payout(p, "VWRL", 10.0, 100.0, 0.10, reinvest=False)
        self.assertEqual(cash_div["mode"], "CASH")
        self.assertEqual(cash_div["net_dividend"], 90.0)
        drip_div = process_dividend_payout(p, "VWRL", 10.0, 100.0, 0.10, reinvest=True)
        self.assertEqual(drip_div["mode"], "DRIP")
        self.assertGreater(drip_div["shares_added"], 0.0)


if __name__ == "__main__":
    unittest.main()
