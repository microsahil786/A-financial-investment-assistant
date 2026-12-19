"""White-Box Testing: Basis Path & Condition Coverage for Member 1 (US-01..US-10).

Tool: Python unittest + coverage.py
Target Module: investment_assistant.profile_manager
Goal: Test independent execution paths and compound boolean condition outcomes.
"""

import unittest

from investment_assistant.models import InvestmentGoal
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


class TestMember1PathCoverage(unittest.TestCase):
    """Independent path and compound condition coverage for Member 1."""

    def test_us01_compound_tier_conditions(self):
        # Condition: liquid_savings >= 250k (T/F) OR (annual_income >= 150k AND liquid_savings >= 100k)
        # Path 1: high income alone (<100k savings) -> AFFLUENT, not HNW
        p1 = create_investor_profile("P1", "HighIncLowSav", 35, 200000, 3000, 40000, 0)
        self.assertEqual(p1.investor_tier, "AFFLUENT")
        # Path 2: high income + >=100k savings -> HIGH_NET_WORTH
        p2 = create_investor_profile("P2", "HighIncHighSav", 35, 160000, 3000, 110000, 0)
        self.assertEqual(p2.investor_tier, "HIGH_NET_WORTH")

    def test_us03_us05_compound_paths(self):
        # Path: RETIRED + partner income (does NOT subtract 1 month because emp_key == 'RETIRED')
        ef_ret = calculate_emergency_fund_target(2000, "RETIRED", 0, 18000, has_partner_income=True)
        self.assertEqual(ef_ret["recommended_months"], 9)
        # Path: age >= 60 AND horizon <= 3 AND include_alternatives == True
        alloc = recommend_asset_allocation("AGGRESSIVE", 65, 2, include_alternatives=True)
        self.assertAlmostEqual(sum(alloc.values()), 1.0, places=4)

    def test_us06_us07_independent_paths(self):
        # Path: PARTIAL emergency fund, low DTI, low APR -> share == 0.75
        dti_partial = calculate_debt_to_income_readiness(5000, 500, 0.03, 0.07, "PARTIAL")
        self.assertEqual(dti_partial["suggested_surplus_invest_share"], 0.75)
        # Path: ADEQUATE emergency fund, high DTI > 0.43, low APR -> share == 0.15
        dti_high = calculate_debt_to_income_readiness(5000, 2300, 0.04, 0.07, "ADEQUATE")
        self.assertEqual(dti_high["suggested_surplus_invest_share"], 0.15)
        # Path: positive surplus with zero emergency shortfall
        cap = compute_savings_capacity(72000, 2000, 200, 0.20, 0.0)
        self.assertEqual(cap["emergency_allocation"], 0.0)

    def test_us08_us09_us10_paths(self):
        # Path: KYC fails ONLY because of 3-month emergency buffer rule
        p = create_investor_profile("P3", "BufferCheck", 40, 80000, 2000, 10000, 0, knowledge_level="ADVANCED")
        p.risk_category = "GROWTH"
        kyc = validate_kyc_suitability(p, 2, 1, 5000)  # leaves 5000 < 3*2000
        self.assertFalse(kyc["suitable"])
        self.assertTrue(any("3 months" in r for r in kyc["reasons"]))

        # Path: summary with PARTIAL EF + moderate DTI + mixed goals
        p.liquid_savings = 6000.0
        p.goals.append(InvestmentGoal("G1", "G1", 20000, 15000, 500, 5, 0.06))
        p.goals.append(InvestmentGoal("G2", "G2", 500000, 1000, 50, 5, 0.05))
        summary = generate_investor_summary(p, 1100, 0.05)
        self.assertEqual(summary["emergency_fund_status"], "PARTIAL")

        # Exercise remaining score bands via life events
        adjust_profile_for_life_event(p, "CHILD", 400)
        risk = assess_risk_tolerance(48, 7, 6, "HOLD", "INTERMEDIATE")
        self.assertIn(risk["risk_category"], ("BALANCED", "GROWTH"))


if __name__ == "__main__":
    unittest.main()
