"""White-Box Testing: Statement Coverage for Member 1 (US-01..US-10).

Tool: Python unittest + coverage.py
Target Module: investment_assistant.profile_manager
Goal: Exercise every executable statement across all 10 functions.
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


class TestMember1StatementCoverage(unittest.TestCase):
    """White-box statement coverage suite for Member 1."""

    def test_us01_to_us05_statements(self):
        # Technique: Statement Coverage
        p = create_investor_profile("S1", "Alice", 62, 45000, 2000, 8000, 1, "SALARIED", "INTERMEDIATE")
        self.assertEqual(p.investor_tier, "RETAIL")
        risk = assess_risk_tolerance(46, 6, 5, "HOLD", "INTERMEDIATE")
        self.assertEqual(risk["risk_category"], "BALANCED")
        ef = calculate_emergency_fund_target(2000, "SELF_EMPLOYED", 2, 12000, True)
        self.assertEqual(ef["recommended_months"], 8)
        goal_res = evaluate_investment_goal(InvestmentGoal("G1", "Edu", 50000, 10000, 400, 6, 0.06, 0.02))
        self.assertIn(goal_res["feasibility"], ("ADJUST_CONTRIBUTION", "EXTEND_HORIZON", "ON_TRACK", "UNREALISTIC"))
        alloc = recommend_asset_allocation("MODERATE", 62, 2, include_alternatives=False)
        self.assertAlmostEqual(sum(alloc.values()), 1.0, places=4)

    def test_us06_to_us10_statements(self):
        # Technique: Statement Coverage
        dti = calculate_debt_to_income_readiness(4000, 1200, 0.08, 0.07, "ADEQUATE")
        self.assertEqual(dti["recommendation"], "BALANCED_INVEST_WITH_EXTRA_DEBT_PAY")
        cap = compute_savings_capacity(80000, 2000, 500, 0.20, 3000)
        self.assertGreater(cap["emergency_allocation"], 0.0)

        p = create_investor_profile("S2", "Bob", 35, 90000, 2500, 20000, 0)
        adjust_profile_for_life_event(p, "MARRIAGE")
        adjust_profile_for_life_event(p, "JOB_LOSS", 5000)
        adjust_profile_for_life_event(p, "RETIREMENT_NEAR")
        kyc = validate_kyc_suitability(p, 5, 10, 25000)
        self.assertFalse(kyc["suitable"])
        p.goals.append(InvestmentGoal("G2", "Retire", 200000, 5000, 100, 5, 0.05))
        summary = generate_investor_summary(p, 1600, 0.15)
        self.assertIsInstance(summary["action_items"], list)

        with self.assertRaises(ValidationError):
            create_investor_profile("", "X", 25, 1000, 100, 100, 0)


if __name__ == "__main__":
    unittest.main()
