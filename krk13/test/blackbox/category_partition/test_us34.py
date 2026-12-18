"""US-34 (evaluate_fee_impact) - blackbox/category_partition tests for krk13."""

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

from investment_assistant.tax_and_advisory import evaluate_fee_impact


class TestUS34(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-34."""

    def test_us34_evaluate_fee_impact_partitions(self):
        # Technique: Category-Partition (LOW_COST, MODERATE_COST, HIGH_COST)
        low = evaluate_fee_impact(50000.0, 0.0015, 0.0015, 0.07, 10)
        high = evaluate_fee_impact(50000.0, 0.0080, 0.0040, 0.07, 10)
        self.assertEqual(low["fee_rating"], "LOW_COST")
        self.assertEqual(high["fee_rating"], "HIGH_COST")


if __name__ == "__main__":
    unittest.main()
