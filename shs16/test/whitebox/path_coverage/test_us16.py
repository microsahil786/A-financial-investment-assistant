"""US-16 (generate_rebalance_plan) - whitebox/path_coverage tests for shs16."""

import unittest

from investment_assistant.models import (
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)
from investment_assistant.portfolio_manager import calculate_portfolio_valuation, check_rebalancing_needed, generate_rebalance_plan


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

    def test_us15_us16_relative_drift_and_min_trade_filter_path(self):
        # Path: abs_drift <= drift_threshold (0.05) BUT relative_drift > 0.25 on target >= 0.10 -> triggers breach!
        p = create_portfolio("PT2", "O1", "RelDrift", "GBP", 10000.0, {"equities": 0.80, "bonds": 0.16, "cash": 0.04}, "ZERO")
        execute_buy_order(p, "EQ", "equities", 84.0, 100.0)
        execute_buy_order(p, "BD", "bonds", 11.5, 100.0)  # actual bonds = 0.115; abs drift = -0.045 <= 0.05; rel = 0.281 > 0.25
        chk = check_rebalancing_needed(p, {"EQ": 100.0, "BD": 100.0}, drift_threshold=0.05)
        self.assertTrue(chk["needs_rebalance"])
        self.assertIn("bonds", chk["breached_classes"])
        # Path: min_trade_value filters out all small actions -> rebalance_required becomes False
        plan_filtered = generate_rebalance_plan(p, {"EQ": 100.0, "BD": 100.0}, drift_threshold=0.05, min_trade_value=5000.0)
        self.assertFalse(plan_filtered["rebalance_required"])


if __name__ == "__main__":
    unittest.main()
