"""Black-Box Testing: Random-Based Testing for Member 1 (US-01..US-10).

Tool: Python unittest + random (seeded) + coverage.py
Target Module: investment_assistant.profile_manager
"""

import random
import unittest

from investment_assistant.models import RISK_CATEGORIES, InvestmentGoal
from investment_assistant.profile_manager import (
    adjust_profile_for_life_event,
    assess_risk_tolerance,
    calculate_debt_to_income_readiness,
    calculate_emergency_fund_target,
    compute_savings_capacity,
    create_investor_profile,
    evaluate_investment_goal,
    generate_investor_summary,
    recommend_asset_allocation,
    validate_kyc_suitability,
)


class TestMember1RandomTesting(unittest.TestCase):
    """Seeded random-based invariant tests across Member 1 functions."""

    def setUp(self):
        self.rng = random.Random(70951)

    def test_random_profiles_risk_and_allocations_invariants(self):
        # Technique: Random-Based Testing (25 randomized valid investor profiles)
        # Expected: Risk scores stay in [0, 100], allocation weights always sum to 1.0.
        emp_types = ["SALARIED", "SELF_EMPLOYED", "CONTRACTOR", "RETIRED", "STUDENT"]
        knowledge = ["NOVICE", "INTERMEDIATE", "ADVANCED"]
        reactions = ["SELL_ALL", "SELL_SOME", "HOLD", "BUY_MORE"]

        for i in range(25):
            age = self.rng.randint(18, 95)
            income = self.rng.uniform(12000, 300000)
            expenses = self.rng.uniform(500, 8000)
            savings = self.rng.uniform(0, 400000)
            deps = self.rng.randint(0, 5)
            emp = self.rng.choice(emp_types)
            know = self.rng.choice(knowledge)

            profile = create_investor_profile(f"R-{i}", f"User {i}", age, income, expenses, savings, deps, emp, know)
            risk = assess_risk_tolerance(
                age,
                self.rng.randint(1, 40),
                self.rng.randint(1, 10),
                self.rng.choice(reactions),
                know,
            )
            self.assertGreaterEqual(risk["risk_score"], 0)
            self.assertLessEqual(risk["risk_score"], 100)
            self.assertIn(risk["risk_category"], RISK_CATEGORIES)

            profile.risk_score = risk["risk_score"]
            profile.risk_category = risk["risk_category"]

            alloc = recommend_asset_allocation(profile.risk_category, age, self.rng.randint(1, 30), self.rng.choice([True, False]))
            self.assertAlmostEqual(sum(alloc.values()), 1.0, places=3)
            self.assertTrue(all(v >= 0.0 for v in alloc.values()))

            ef = calculate_emergency_fund_target(expenses, emp, deps, savings, self.rng.choice([True, False]))
            self.assertGreaterEqual(ef["target_amount"], expenses * 3)

            dti = calculate_debt_to_income_readiness(
                max(1000.0, income / 12.0),
                self.rng.uniform(0, 2000),
                self.rng.uniform(0, 0.25),
                self.rng.uniform(0.02, 0.12),
                ef["status"],
            )
            self.assertGreaterEqual(dti["suggested_surplus_invest_share"], 0.0)
            self.assertLessEqual(dti["suggested_surplus_invest_share"], 1.0)

            cap = compute_savings_capacity(income, expenses, self.rng.uniform(0, 1000), self.rng.uniform(0.0, 0.45), ef["shortfall"])
            self.assertGreaterEqual(cap["investable_monthly_capacity"], 0.0)

            goal = InvestmentGoal(
                f"G-{i}",
                "RandomGoal",
                self.rng.uniform(10000, 500000),
                self.rng.uniform(0, 50000),
                self.rng.uniform(100, 2000),
                self.rng.randint(1, 35),
                self.rng.uniform(-0.05, 0.12),
            )
            goal_res = evaluate_investment_goal(goal)
            self.assertGreaterEqual(goal_res["funding_ratio"], 0.0)
            profile.goals.append(goal)

            validate_kyc_suitability(profile, self.rng.randint(1, 5), self.rng.randint(0, 15), self.rng.uniform(100, 50000))
            adjust_profile_for_life_event(profile, self.rng.choice(["MARRIAGE", "WINDFALL", "RETIREMENT_NEAR"]), self.rng.uniform(0, 20000))
            summary = generate_investor_summary(profile, self.rng.uniform(0, 1000), self.rng.uniform(0, 0.2))
            self.assertGreaterEqual(summary["health_score"], 0)
            self.assertLessEqual(summary["health_score"], 100)


if __name__ == "__main__":
    unittest.main()
