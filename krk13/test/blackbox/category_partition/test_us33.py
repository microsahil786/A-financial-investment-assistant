"""US-33 (optimize_account_wrapper_allocation) - blackbox/category_partition tests for krk13."""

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

from investment_assistant.tax_and_advisory import optimize_account_wrapper_allocation


class TestUS33(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-33."""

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


if __name__ == "__main__":
    unittest.main()
