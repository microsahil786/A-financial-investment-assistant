"""Black-Box Testing: Boundary Value Analysis (BVA) for Member 1 (US-01..US-10).

Tool: Python unittest + coverage.py
Target Module: investment_assistant.profile_manager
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


class TestMember1BoundaryValue(unittest.TestCase):
    """Boundary Value Analysis tests (min, min-1, max, max+1, threshold edges)."""

    def test_us01_age_and_dependents_boundaries(self):
        # Technique: Boundary Value Analysis (age in [18, 100], dependents in [0, 20])
        self.assertEqual(create_investor_profile("B1", "MinAge", 18, 0, 0, 0, 0).age, 18)
        self.assertEqual(create_investor_profile("B2", "MaxAge", 100, 0, 0, 0, 20).age, 100)
        with self.assertRaises(ValidationError):
            create_investor_profile("B3", "TooYoung", 17, 0, 0, 0, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("B4", "TooOld", 101, 0, 0, 0, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("B5", "TooManyDeps", 30, 10000, 500, 1000, 21)

    def test_us02_horizon_and_stability_boundaries(self):
        # Technique: BVA (horizon in [1, 60], income_stability in [1, 10], cap at horizon=2)
        res_h2 = assess_risk_tolerance(25, 2, 10, "BUY_MORE", "ADVANCED")
        self.assertLessEqual(res_h2["risk_score"], 45)
        res_h60 = assess_risk_tolerance(18, 60, 1, "SELL_ALL", "NOVICE")
        self.assertGreaterEqual(res_h60["risk_score"], 0)
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 0, 5, "HOLD", "INTERMEDIATE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 61, 5, "HOLD", "INTERMEDIATE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 5, 11, "HOLD", "INTERMEDIATE")

    def test_us03_emergency_fund_ratio_boundaries(self):
        # Technique: BVA (coverage_ratio exactly 1.0 and 0.5)
        exact_one = calculate_emergency_fund_target(1000, "SALARIED", 0, 4000)
        self.assertEqual(exact_one["status"], "ADEQUATE")
        exact_half = calculate_emergency_fund_target(1000, "SALARIED", 0, 2000)
        self.assertEqual(exact_half["status"], "PARTIAL")
        just_below_half = calculate_emergency_fund_target(1000, "SALARIED", 0, 1999.99)
        self.assertEqual(just_below_half["status"], "CRITICAL")

    def test_us04_goal_return_zero_and_bounds(self):
        # Technique: BVA (expected_annual_return == 0.0, horizon == 1 and 60)
        zero_ret = evaluate_investment_goal(InvestmentGoal("G0", "CashGoal", 12000, 0, 1000, 1, 0.0, 0.0))
        self.assertEqual(zero_ret["projected_value"], 12000.0)
        self.assertEqual(zero_ret["feasibility"], "ON_TRACK")
        with self.assertRaises(ValidationError):
            evaluate_investment_goal(InvestmentGoal("G1", "Bad", 1000, 0, 100, 0, 0.05, 0.02))

    def test_us05_allocation_age60_and_horizon3_boundaries(self):
        # Technique: BVA (age 59 vs 60, horizon 3 vs 4)
        a59 = recommend_asset_allocation("GROWTH", 59, 4)
        a60 = recommend_asset_allocation("GROWTH", 60, 4)
        self.assertLess(a60["equities"], a59["equities"])
        h3 = recommend_asset_allocation("GROWTH", 40, 3)
        self.assertGreater(h3["cash"], 0.02)

    def test_us06_dti_ratio_boundaries(self):
        # Technique: BVA (dti_ratio around 0.25 and 0.43, apr at 0.12)
        at_43 = calculate_debt_to_income_readiness(10000, 4300, 0.05, 0.07, "ADEQUATE")
        above_43 = calculate_debt_to_income_readiness(10000, 4301, 0.05, 0.07, "ADEQUATE")
        self.assertNotEqual(at_43["recommendation"], "PAY_HIGH_INTEREST_DEBT")
        self.assertEqual(above_43["recommendation"], "PAY_HIGH_INTEREST_DEBT")

    def test_us07_tax_rate_boundaries(self):
        # Technique: BVA (effective_tax_rate 0.0, break-even surplus, 0.75 invalid)
        br_even = compute_savings_capacity(24000, 2000, 0, 0.0, 0.0)
        self.assertEqual(br_even["capacity_status"], "BREAK_EVEN")
        with self.assertRaises(ValidationError):
            compute_savings_capacity(50000, 1000, 0, 0.75, 0.0)

    def test_us08_life_event_windfall_threshold(self):
        # Technique: BVA (windfall == 99999 vs 100000)
        p = create_investor_profile("B6", "Wind", 30, 40000, 1500, 1000, 0)
        adjust_profile_for_life_event(p, "WINDFALL", 100000.0)
        self.assertEqual(p.investor_tier, "HIGH_NET_WORTH")

    def test_us09_kyc_age68_lockup5_boundary(self):
        # Technique: BVA (age == 68 and lockup_years == 5 vs 6)
        p = create_investor_profile("B7", "Senior", 68, 80000, 2000, 50000, 0)
        p.risk_category = "BALANCED"
        self.assertTrue(validate_kyc_suitability(p, 3, 5, 5000)["suitable"])
        self.assertFalse(validate_kyc_suitability(p, 3, 6, 5000)["suitable"])

    def test_us10_summary_boundaries(self):
        # Technique: BVA (zero debt payments, negative debt error)
        p = create_investor_profile("B8", "ZeroDebt", 35, 60000, 2000, 10000, 0)
        res = generate_investor_summary(p, 0.0, 0.0)
        self.assertIn("health_score", res)
        with self.assertRaises(ValidationError):
            generate_investor_summary(p, -1.0, 0.0)


if __name__ == "__main__":
    unittest.main()
