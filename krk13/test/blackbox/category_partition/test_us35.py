"""US-35 (generate_market_alerts) - blackbox/category_partition tests for krk13."""

import json
import os
import tempfile
import unittest

from investment_assistant.models import ApplicationState, Holding, Portfolio, StorageError, ValidationError
from investment_assistant.portfolio_manager import create_portfolio, execute_buy_order
from investment_assistant.tax_and_advisory import generate_market_alerts


class TestUS35(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-35."""

    def test_us35_generate_market_alerts_partitions(self):
        # Technique: Category-Partition (STOP_LOSS, TAKE_PROFIT, MISSING_PRICE, REBALANCE_DRIFT)
        p = create_portfolio("A1", "I1", "Alerts", "GBP", 10000.0, {"equities": 0.5, "bonds": 0.5}, "ZERO")
        execute_buy_order(p, "DROP", "equities", 40.0, 100.0)
        execute_buy_order(p, "BOOM", "equities", 20.0, 100.0)
        execute_buy_order(p, "NOPRICE", "bonds", 10.0, 100.0)
        alerts = generate_market_alerts(p, {"DROP": 70.0, "BOOM": 150.0})
        cats = {a.category for a in alerts}
        self.assertIn("STOP_LOSS", cats)
        self.assertIn("TAKE_PROFIT", cats)
        self.assertIn("MISSING_PRICE", cats)


if __name__ == "__main__":
    unittest.main()
