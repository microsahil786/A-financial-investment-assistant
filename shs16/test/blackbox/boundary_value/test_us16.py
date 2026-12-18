"""US-16 (generate_rebalance_plan) - blackbox/boundary_value tests for shs16."""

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


class TestMember2BoundaryValue(unittest.TestCase):
    """Boundary Value Analysis tests for Member 2."""

    def test_us14_to_us16_zero_portfolio_and_drift_boundaries(self):
        # Technique: BVA (zero total value, drift_threshold edges 0.0 and 0.5)
        p = create_portfolio("B4", "I1", "Empty", "EUR", 0.0, {"equities": 0.5, "bonds": 0.5}, "PREMIUM")
        val = calculate_portfolio_valuation(p, {})
        self.assertEqual(val["total_value"], 0.0)
        with self.assertRaises(ValidationError):
            check_rebalancing_needed(p, {}, 0.0)
        with self.assertRaises(ValidationError):
            check_rebalancing_needed(p, {}, 0.5)
        plan = generate_rebalance_plan(p, {}, 0.05, 0.0)
        self.assertFalse(plan["rebalance_required"])


if __name__ == "__main__":
    unittest.main()
