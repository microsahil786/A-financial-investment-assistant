"""Black-Box Testing: Random-Based Testing for Member 4 (US-31..US-40).

Tool: Python unittest + random (seeded) + coverage.py
Target Modules: tax_and_advisory, storage, cli
"""

import os
import random
import tempfile
import unittest

from investment_assistant.cli import create_sample_state, process_cli_command
from investment_assistant.portfolio_manager import create_portfolio, execute_buy_order
from investment_assistant.storage import load_application_state, save_application_state
from investment_assistant.tax_and_advisory import (
    calculate_capital_gains_tax,
    evaluate_fee_impact,
    generate_market_alerts,
    identify_tax_loss_harvesting,
    optimize_account_wrapper_allocation,
    recommend_retirement_withdrawal,
)


class TestMember4RandomTesting(unittest.TestCase):
    """Seeded random-based testing verifying tax, storage, and CLI invariants."""

    def setUp(self):
        self.rng = random.Random(70954)

    def test_random_tax_wrapper_fee_and_withdrawal_invariants(self):
        # Technique: Random-Based Testing (20 randomized tax/wrapper/withdrawal scenarios)
        for _ in range(20):
            gains = self.rng.uniform(0, 50000)
            losses = self.rng.uniform(0, 20000)
            carry = self.rng.uniform(0, 5000)
            band = self.rng.choice(["BASIC", "HIGHER", "ADDITIONAL"])
            tax = calculate_capital_gains_tax(gains, losses, carry, band, 3000.0, self.rng.choice([True, False]))
            self.assertGreaterEqual(tax["tax_due"], 0.0)
            self.assertGreaterEqual(tax["remaining_carryforward_loss"], 0.0)

            assets = [
                {"ticker": "A", "amount": self.rng.uniform(1000, 15000), "expected_yield": self.rng.uniform(0, 0.08), "expected_growth": self.rng.uniform(0, 0.10)},
                {"ticker": "B", "amount": self.rng.uniform(1000, 15000), "expected_yield": self.rng.uniform(0, 0.08), "expected_growth": self.rng.uniform(0, 0.10)},
            ]
            alloc = optimize_account_wrapper_allocation(assets, self.rng.uniform(0, 20000), self.rng.uniform(0, 20000))
            total_allocated = sum(a["amount"] for a in alloc["allocations"])
            self.assertAlmostEqual(total_allocated, sum(x["amount"] for x in assets), places=1)

            fee_res = evaluate_fee_impact(
                self.rng.uniform(5000, 200000),
                self.rng.uniform(0.0, 0.02),
                self.rng.uniform(0.0, 0.01),
                self.rng.uniform(0.02, 0.10),
                self.rng.randint(1, 30),
            )
            self.assertGreaterEqual(fee_res["gross_future_value"], fee_res["net_future_value"])

            wd = recommend_retirement_withdrawal(
                self.rng.uniform(100000, 1000000),
                self.rng.randint(10, 40),
                self.rng.uniform(0, 40000),
                self.rng.uniform(0.0, 0.05),
                self.rng.uniform(-0.20, 0.20),
            )
            self.assertGreater(wd["recommended_annual_withdrawal"], 0.0)

    def test_random_portfolio_alerts_and_storage_roundtrip(self):
        # Technique: Random-Based Testing (alerts + TLH + JSON save/load roundtrip)
        p = create_portfolio("RND", "INV", "Rnd", "GBP", 20000.0, {"equities": 0.7, "bonds": 0.3}, "ZERO")
        execute_buy_order(p, "T1", "equities", 50.0, 100.0, wrapper="TAXABLE")
        execute_buy_order(p, "T2", "bonds", 50.0, 100.0, wrapper="TAXABLE")
        prices = {"T1": round(self.rng.uniform(60, 150), 2), "T2": round(self.rng.uniform(70, 130), 2)}
        identify_tax_loss_harvesting(p, prices)
        generate_market_alerts(p, prices)

        state = create_sample_state()
        with tempfile.TemporaryDirectory() as tmpdir:
            fp = os.path.join(tmpdir, "rnd_state.json")
            save_application_state(state, fp)
            loaded = load_application_state(fp)
            self.assertEqual(loaded.schema_version, state.schema_version)
            res = process_cli_command(loaded, "VALUATION", {"portfolio_id": "PORT-001"})
            self.assertEqual(res["status"], "OK")


if __name__ == "__main__":
    unittest.main()
