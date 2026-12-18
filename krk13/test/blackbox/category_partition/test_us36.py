"""US-36 (recommend_retirement_withdrawal) - blackbox/category_partition tests for krk13."""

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

from investment_assistant.tax_and_advisory import recommend_retirement_withdrawal


class TestUS36(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-36."""

    def test_us36_retirement_withdrawal_partitions(self):
        # Technique: Category-Partition (INITIAL_SWR, LOWER_GUARDRAIL_CUT, UPPER_GUARDRAIL_RAISE)
        init = recommend_retirement_withdrawal(500000.0, 30, 0.0, 0.025, 0.05)
        cut = recommend_retirement_withdrawal(400000.0, 25, 25000.0, 0.03, -0.15)
        raise_w = recommend_retirement_withdrawal(800000.0, 25, 20000.0, 0.02, 0.12)
        self.assertEqual(init["rule_applied"], "INITIAL_SWR")
        self.assertEqual(cut["rule_applied"], "LOWER_GUARDRAIL_CUT")
        self.assertEqual(raise_w["rule_applied"], "UPPER_GUARDRAIL_RAISE")


if __name__ == "__main__":
    unittest.main()
