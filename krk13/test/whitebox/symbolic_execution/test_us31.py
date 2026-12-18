"""US-31 (calculate_capital_gains_tax) - whitebox/symbolic_execution tests for krk13."""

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
    """Isolated whitebox/symbolic_execution tests for US-31."""

    def test_symbolic_us31_cgt_tree(self):
        # Symbolic vars: g=alpha_gains, l=alpha_losses, c=alpha_carry, free=alpha_free
        # PC1: free == True -> tax_due = 0, carryforward = l + c
        # PC2: free == False AND g - (l + c) <= 0 -> tax_due = 0, carryforward = |(g - l - c)|
        # PC3: free == False AND g - (l + c) > allowance AND band == 'HIGHER' -> tax_due = (net - allow) * 0.24
        self.assertEqual(calculate_capital_gains_tax(5000.0, 100.0, 50.0, "BASIC", 3000.0, True)["remaining_carryforward_loss"], 150.0)
        self.assertEqual(calculate_capital_gains_tax(1000.0, 1500.0, 500.0, "BASIC", 3000.0, False)["remaining_carryforward_loss"], 1000.0)
        self.assertEqual(calculate_capital_gains_tax(8000.0, 0.0, 0.0, "HIGHER", 3000.0, False)["tax_due"], 1200.0)


if __name__ == "__main__":
    unittest.main()
