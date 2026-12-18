"""US-31 (calculate_capital_gains_tax) - blackbox/category_partition tests for krk13."""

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

from investment_assistant.tax_and_advisory import calculate_capital_gains_tax


class TestUS31(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-31."""

    def test_us31_capital_gains_tax_partitions(self):
        # Technique: Category-Partition (BASIC, HIGHER, tax-free ISA, net loss carryforward)
        basic = calculate_capital_gains_tax(10000.0, 1000.0, 0.0, "BASIC", 3000.0, False)
        higher = calculate_capital_gains_tax(10000.0, 1000.0, 0.0, "HIGHER", 3000.0, False)
        isa = calculate_capital_gains_tax(10000.0, 0.0, 0.0, "HIGHER", 3000.0, True)
        loss = calculate_capital_gains_tax(2000.0, 5000.0, 1000.0, "BASIC")
        self.assertEqual(basic["tax_due"], 1080.0)
        self.assertEqual(higher["tax_due"], 1440.0)
        self.assertEqual(isa["tax_due"], 0.0)
        self.assertEqual(loss["remaining_carryforward_loss"], 4000.0)


if __name__ == "__main__":
    unittest.main()
