"""US-32 (identify_tax_loss_harvesting) - blackbox/category_partition tests for krk13."""

import json
import os
import tempfile
import unittest

from investment_assistant.models import ApplicationState, Holding, Portfolio, StorageError, ValidationError

def create_portfolio(portfolio_id, owner_id, name, currency, initial_cash, target_allocation, fee_tier='STANDARD'):
    return Portfolio(portfolio_id=portfolio_id, owner_id=owner_id, name=name, currency=currency, cash_balance=float(initial_cash), target_allocation=dict(target_allocation), fee_tier=fee_tier)

def execute_buy_order(portfolio, ticker, asset_class, quantity, price, allow_fractional=True, sector='GENERAL', wrapper='TAXABLE'):
    cost = round(quantity * price, 2)
    portfolio.cash_balance = round(portfolio.cash_balance - cost, 2)
    portfolio.holdings[ticker] = Holding(ticker=ticker, asset_class=asset_class, quantity=float(quantity), average_cost=float(price), sector=sector, currency=portfolio.currency, wrapper=wrapper)

from investment_assistant.tax_and_advisory import identify_tax_loss_harvesting


class TestUS32(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-32."""

    def test_us32_tax_loss_harvesting_partitions(self):
        # Technique: Category-Partition (taxable loser vs ISA loser vs winner)
        p = create_portfolio("T1", "I1", "Tax", "GBP", 15000.0, {"equities": 1.0}, "ZERO")
        execute_buy_order(p, "LOSER_TAX", "equities", 50.0, 100.0, wrapper="TAXABLE")
        execute_buy_order(p, "LOSER_ISA", "equities", 50.0, 100.0, wrapper="ISA")
        execute_buy_order(p, "WINNER", "equities", 10.0, 100.0, wrapper="TAXABLE")
        res = identify_tax_loss_harvesting(p, {"LOSER_TAX": 80.0, "LOSER_ISA": 80.0, "WINNER": 120.0})
        self.assertEqual([r["ticker"] for r in res], ["LOSER_TAX"])
        self.assertTrue(res[0]["wash_sale_warning"])


if __name__ == "__main__":
    unittest.main()
