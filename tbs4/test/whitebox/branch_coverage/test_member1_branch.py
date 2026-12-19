"""White-Box Testing: Branch / Decision Coverage for Member 1 (US-01..US-10).

Tool: Python unittest + coverage.py (--branch)
Target Module: investment_assistant.profile_manager
Goal: Ensure every True/False branch outcome is tested.
"""

import unittest

from investment_assistant.models import InvestmentGoal, ValidationError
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


class TestMember1BranchCoverage(unittest.TestCase):
    """White-box branch/decision coverage tests for Member 1."""

    def test_us01_validation_and_tier_branches(self):
        # Technique: Branch Coverage (all negative validation branches + 3 tiers)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "   ", 30, 50000, 1000, 1000, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, -1, 1000, 1000, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, 50000, -1, 1000, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, 50000, 1000, -1, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, 50000, 1000, 1000, 0, "SALARIED", "EXPERT")
        self.assertEqual(create_investor_profile("I1", "N", 30, 60000, 1000, 260000, 0).investor_tier, "HIGH_NET_WORTH")
        self.assertEqual(create_investor_profile("I2", "N", 30, 40000, 1000, 60000, 0).investor_tier, "AFFLUENT")

    def test_us02_all_age_horizon_category_branches(self):
        # Technique: Branch Coverage (age <30, <45, <60, >=60; horizon tiers; all 5 categories)
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(15, 5, 5, "HOLD", "NOVICE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 5, 5, "HOLD", "BAD")
        self.assertEqual(assess_risk_tolerance(25, 16, 8, "BUY_MORE", "ADVANCED")["risk_category"], "AGGRESSIVE")
        self.assertEqual(assess_risk_tolerance(35, 10, 8, "HOLD", "ADVANCED")["risk_category"], "GROWTH")
        self.assertEqual(assess_risk_tolerance(50, 4, 2, "SELL_SOME", "INTERMEDIATE")["risk_category"], "MODERATE")
        self.assertEqual(assess_risk_tolerance(65, 2, 2, "SELL_ALL", "NOVICE")["risk_category"], "CONSERVATIVE")

    def test_us03_us04_us05_branches(self):
        # Technique: Branch Coverage
        with self.assertRaises(ValidationError):
            calculate_emergency_fund_target(0, "SALARIED", 0, 1000)
        with self.assertRaises(ValidationError):
            calculate_emergency_fund_target(1000, "SALARIED", 0, -5)
        with self.assertRaises(ValidationError):
            calculate_emergency_fund_target(1000, "SALARIED", -1, 1000)
        with self.assertRaises(ValidationError):
            calculate_emergency_fund_target(1000, "UNKNOWN", 0, 1000)

        with self.assertRaises(ValidationError):
            evaluate_investment_goal(InvestmentGoal("G", "N", 0, 0, 10, 5, 0.05))
        with self.assertRaises(ValidationError):
            evaluate_investment_goal(InvestmentGoal("G", "N", 1000, -1, 10, 5, 0.05))
        with self.assertRaises(ValidationError):
            evaluate_investment_goal(InvestmentGoal("G", "N", 1000, 0, 10, 5, 0.9))
        with self.assertRaises(ValidationError):
            evaluate_investment_goal(InvestmentGoal("G", "N", 1000, 0, 10, 5, 0.05, 0.5))

        adj = evaluate_investment_goal(InvestmentGoal("G2", "N", 100000, 65000, 200, 5, 0.07, 0.02))
        ext = evaluate_investment_goal(InvestmentGoal("G3", "N", 100000, 45000, 200, 5, 0.07, 0.02))
        self.assertEqual(adj["feasibility"], "ADJUST_CONTRIBUTION")
        self.assertEqual(ext["feasibility"], "EXTEND_HORIZON")

        with self.assertRaises(ValidationError):
            recommend_asset_allocation("INVALID", 30, 5)
        with self.assertRaises(ValidationError):
            recommend_asset_allocation("BALANCED", 17, 5)
        with self.assertRaises(ValidationError):
            recommend_asset_allocation("BALANCED", 30, 0)

    def test_us06_to_us10_branches(self):
        # Technique: Branch Coverage
        with self.assertRaises(ValidationError):
            calculate_debt_to_income_readiness(0, 100, 0.05, 0.07, "ADEQUATE")
        with self.assertRaises(ValidationError):
            calculate_debt_to_income_readiness(3000, -10, 0.05, 0.07, "ADEQUATE")
        with self.assertRaises(ValidationError):
            calculate_debt_to_income_readiness(3000, 100, 0.05, 0.9, "ADEQUATE")
        with self.assertRaises(ValidationError):
            calculate_debt_to_income_readiness(3000, 100, 0.05, 0.07, "BAD")
        self.assertEqual(calculate_debt_to_income_readiness(5000, 500, 0.11, 0.07, "ADEQUATE")["recommendation"], "SPLIT_DEBT_AND_INVEST")
        self.assertEqual(calculate_debt_to_income_readiness(5000, 2500, 0.05, 0.07, "PARTIAL")["suggested_surplus_invest_share"], 0.0)

        with self.assertRaises(ValidationError):
            compute_savings_capacity(-100, 1000, 0, 0.2)
        self.assertEqual(compute_savings_capacity(60000, 3700, 0, 0.2)["capacity_status"], "CONSTRAINED")
        self.assertEqual(compute_savings_capacity(60000, 3400, 0, 0.2)["capacity_status"], "MODERATE")

        p = create_investor_profile("B9", "Val", 70, 50000, 2000, 10000, 0)
        with self.assertRaises(ValidationError):
            adjust_profile_for_life_event(p, "UNKNOWN", 0)
        with self.assertRaises(ValidationError):
            adjust_profile_for_life_event(p, "MARRIAGE", -5)
        adjust_profile_for_life_event(p, "WINDFALL", 45000)
        self.assertEqual(p.investor_tier, "AFFLUENT")

        with self.assertRaises(ValidationError):
            validate_kyc_suitability(p, 0, 2, 1000)
        with self.assertRaises(ValidationError):
            validate_kyc_suitability(p, 2, 41, 1000)
        with self.assertRaises(ValidationError):
            validate_kyc_suitability(p, 2, 2, 0)
        self.assertFalse(validate_kyc_suitability(p, 1, 6, 52000)["suitable"])
        self.assertIn("GOOD", (
            generate_investor_summary(create_investor_profile("G10", "G", 35, 60000, 2000, 15000, 0), 1200, 0.05)["health_rating"],
            "FAIR",
        ))


if __name__ == "__main__":
    unittest.main()
