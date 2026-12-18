"""US-30 (rank_investment_opportunities) - blackbox/category_partition tests for sm1413."""

import unittest

from investment_assistant.models import ValidationError
from investment_assistant.analytics_engine import rank_investment_opportunities


class TestUS30(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-30."""

    def test_us30_rank_investment_opportunities_partitions(self):
        # Technique: Category-Partition (risk tier filtering by investor category)
        cands = [
            {"ticker": "SAFE", "risk_tier": 1, "expected_return": 0.04, "volatility": 0.05, "fundamental_score": 70},
            {"ticker": "GROW", "risk_tier": 4, "expected_return": 0.11, "volatility": 0.18, "fundamental_score": 80},
        ]
        cons = rank_investment_opportunities(cands, "CONSERVATIVE")
        aggr = rank_investment_opportunities(cands, "AGGRESSIVE")
        self.assertEqual([c["ticker"] for c in cons], ["SAFE"])
        self.assertEqual(len(aggr), 2)


if __name__ == "__main__":
    unittest.main()
