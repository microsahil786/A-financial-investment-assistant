"""US-11 (create_portfolio) - blackbox/category_partition tests for shs16."""

import unittest

from investment_assistant.models import (
    InsufficientFundsError,
    InsufficientHoldingsError,
    ValidationError,
)
from investment_assistant.portfolio_manager import create_portfolio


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

    def test_us11_create_portfolio_partitions(self):
        # Technique: Category-Partition (valid currencies/tiers vs invalid weights/currency)
        p = self._base_portfolio("ZERO", 5000.0)
        self.assertEqual(p.fee_tier, "ZERO")
        with self.assertRaises(ValidationError):
            create_portfolio("P2", "I1", "BadCur", "JPY", 1000, {"equities": 1.0})
        with self.assertRaises(ValidationError):
            create_portfolio("P3", "I1", "BadSum", "GBP", 1000, {"equities": 0.5})


if __name__ == "__main__":
    unittest.main()
