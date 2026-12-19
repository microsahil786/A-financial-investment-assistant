"""Black-Box Testing: Random-Based Testing for Member 2 (US-11..US-20).

Tool: Python unittest + random (seeded) + coverage.py
Target Module: investment_assistant.portfolio_manager
"""

import random
import unittest

from investment_assistant.portfolio_manager import (
    apply_corporate_action,
    calculate_portfolio_valuation,
    check_rebalancing_needed,
    create_portfolio,
    evaluate_concentration_risk,
    execute_buy_order,
    execute_sell_order,
    generate_rebalance_plan,
    process_dividend_payout,
    simulate_dca_schedule,
)


class TestMember2RandomTesting(unittest.TestCase):
    """Seeded random-based testing verifying portfolio invariants."""

    def setUp(self):
        self.rng = random.Random(70952)

    def test_random_trade_and_valuation_invariants(self):
        # Technique: Random-Based Testing (20 randomized trading & analytics cycles)
        tiers = ["ZERO", "STANDARD", "PREMIUM"]
        for i in range(20):
            eq_w = round(self.rng.uniform(0.3, 0.7), 2)
            bd_w = round(1.0 - eq_w, 2)
            p = create_portfolio(
                f"RP-{i}",
                "INV",
                f"Port {i}",
                self.rng.choice(["GBP", "USD", "EUR"]),
                50000.0,
                {"equities": eq_w, "bonds": bd_w},
                self.rng.choice(tiers),
            )
            price_eq = round(self.rng.uniform(20.0, 200.0), 2)
            qty_eq = float(self.rng.randint(5, 50))
            execute_buy_order(p, "EQ1", "equities", qty_eq, price_eq, sector="TECH")

            price_bd = round(self.rng.uniform(20.0, 100.0), 2)
            qty_bd = float(self.rng.randint(5, 40))
            execute_buy_order(p, "BD1", "bonds", qty_bd, price_bd, sector="GOV")

            prices = {
                "EQ1": round(price_eq * self.rng.uniform(0.7, 1.4), 2),
                "BD1": round(price_bd * self.rng.uniform(0.85, 1.15), 2),
            }
            val = calculate_portfolio_valuation(p, prices)
            self.assertAlmostEqual(sum(val["class_weights"].values()), 1.0, places=2)
            self.assertGreater(val["total_value"], 0.0)

            check_rebalancing_needed(p, prices, self.rng.uniform(0.02, 0.15))
            generate_rebalance_plan(p, prices, 0.05, 50.0)
            evaluate_concentration_risk(p, prices, 0.25, 0.40)

            process_dividend_payout(p, "EQ1", self.rng.uniform(0.5, 3.0), prices["EQ1"], 0.15, self.rng.choice([True, False]))
            execute_sell_order(p, "EQ1", 2.0, prices["EQ1"])
            apply_corporate_action(p, "BD1", "SPLIT", 2.0, prices["BD1"])

            dca = simulate_dca_schedule(
                self.rng.uniform(100, 1000),
                self.rng.randint(6, 120),
                self.rng.uniform(0.01, 0.10),
                self.rng.uniform(0.0, 0.02),
            )
            self.assertGreater(dca["ending_balance"], 0.0)


if __name__ == "__main__":
    unittest.main()
