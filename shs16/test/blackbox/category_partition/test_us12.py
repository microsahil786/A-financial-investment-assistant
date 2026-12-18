"""US-12 (execute_buy_order) - blackbox/category_partition tests for shs16."""

import unittest

from investment_assistant.models import (
    Holding,
    InsufficientFundsError,
    InsufficientHoldingsError,
    Portfolio,
    Transaction,
    ValidationError,
)
from investment_assistant.portfolio_manager import execute_buy_order


def create_portfolio(portfolio_id, owner_id, name, currency, initial_cash, target_allocation, fee_tier='STANDARD'):
    return Portfolio(portfolio_id=portfolio_id, owner_id=owner_id, name=name, currency=currency, cash_balance=float(initial_cash), target_allocation=dict(target_allocation), fee_tier=fee_tier)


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

    def test_us12_execute_buy_order_partitions(self):
        # Technique: Category-Partition (new holding, existing holding average-up, insufficient funds)
        p = self._base_portfolio("ZERO", 5000.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 100.0)
        execute_buy_order(p, "VWRL", "equities", 10.0, 120.0)
        self.assertEqual(p.holdings["VWRL"].quantity, 20.0)
        self.assertEqual(p.holdings["VWRL"].average_cost, 110.0)
        with self.assertRaises(InsufficientFundsError):
            execute_buy_order(p, "VWRL", "equities", 100.0, 100.0)


if __name__ == "__main__":
    unittest.main()
