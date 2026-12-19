"""Black-Box Testing: Category-Partition (Specification-Based) for Member 1 (US-01..US-10).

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


class TestMember1CategoryPartition(unittest.TestCase):
    """Specification-based Category-Partition tests for US-01 through US-10."""

    def test_us01_create_investor_profile_partitions(self):
        # Technique: Category-Partition (Tier partitions: RETAIL, AFFLUENT, HNW + invalid category)
        # Expected: Correct tier assigned; invalid employment_type raises ValidationError.
        retail = create_investor_profile("I1", "Alice", 28, 35000, 1800, 5000, 0, "SALARIED", "NOVICE")
        affluent = create_investor_profile("I2", "Bob", 40, 85000, 3000, 20000, 1, "SELF_EMPLOYED", "INTERMEDIATE")
        hnw = create_investor_profile("I3", "Carol", 50, 180000, 5000, 120000, 2, "CONTRACTOR", "ADVANCED")
        self.assertEqual(retail.investor_tier, "RETAIL")
        self.assertEqual(affluent.investor_tier, "AFFLUENT")
        self.assertEqual(hnw.investor_tier, "HIGH_NET_WORTH")
        with self.assertRaises(ValidationError):
            create_investor_profile("I4", "Dan", 30, 40000, 1500, 5000, 0, "FREELANCER", "NOVICE")

    def test_us02_assess_risk_tolerance_partitions(self):
        # Technique: Category-Partition (Conservative vs Aggressive vs invalid reaction)
        # Expected: Conservative score <25, Aggressive >=82, invalid raises ValidationError.
        cons = assess_risk_tolerance(70, 2, 2, "SELL_ALL", "NOVICE")
        aggr = assess_risk_tolerance(25, 20, 10, "BUY_MORE", "ADVANCED")
        self.assertEqual(cons["risk_category"], "CONSERVATIVE")
        self.assertEqual(aggr["risk_category"], "AGGRESSIVE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 10, 5, "PANIC", "INTERMEDIATE")

    def test_us03_calculate_emergency_fund_target_partitions(self):
        # Technique: Category-Partition (Employment types x adequacy status)
        # Expected: ADEQUATE, PARTIAL, and CRITICAL classifications match coverage ratio.
        adq = calculate_emergency_fund_target(2000, "SALARIED", 0, 10000, False)
        part = calculate_emergency_fund_target(2000, "CONTRACTOR", 1, 8000, False)
        crit = calculate_emergency_fund_target(2000, "RETIRED", 0, 3000, True)
        self.assertEqual(adq["status"], "ADEQUATE")
        self.assertEqual(part["status"], "PARTIAL")
        self.assertEqual(crit["status"], "CRITICAL")

    def test_us04_evaluate_investment_goal_partitions(self):
        # Technique: Category-Partition (ON_TRACK vs ADJUST_CONTRIBUTION vs UNREALISTIC)
        # Expected: Correct feasibility label computed from projected funding ratio.
        on_track = evaluate_investment_goal(InvestmentGoal("G1", "Retire", 100000, 40000, 800, 15, 0.07, 0.02))
        unrealistic = evaluate_investment_goal(InvestmentGoal("G2", "House", 500000, 1000, 100, 5, 0.04, 0.03))
        self.assertEqual(on_track["feasibility"], "ON_TRACK")
        self.assertEqual(unrealistic["feasibility"], "UNREALISTIC")

    def test_us05_recommend_asset_allocation_partitions(self):
        # Technique: Category-Partition (Risk categories with/without alternatives)
        # Expected: Weights sum to 1.0; alternatives=False zeroes real_estate & commodities.
        alloc = recommend_asset_allocation("BALANCED", 35, 12, include_alternatives=False)
        self.assertAlmostEqual(sum(alloc.values()), 1.0, places=4)
        self.assertEqual(alloc["real_estate"], 0.0)
        self.assertEqual(alloc["commodities"], 0.0)

    def test_us06_debt_to_income_readiness_partitions(self):
        # Technique: Category-Partition (Emergency status x APR vs market return)
        # Expected: CRITICAL -> BUILD_EMERGENCY_FUND_FIRST; low DTI -> READY_TO_INVEST.
        crit = calculate_debt_to_income_readiness(5000, 500, 0.05, 0.07, "CRITICAL")
        ready = calculate_debt_to_income_readiness(5000, 500, 0.04, 0.07, "ADEQUATE")
        self.assertEqual(crit["recommendation"], "BUILD_EMERGENCY_FUND_FIRST")
        self.assertEqual(ready["recommendation"], "READY_TO_INVEST")

    def test_us07_compute_savings_capacity_partitions(self):
        # Technique: Category-Partition (Deficit vs Strong savings rate)
        # Expected: Negative surplus yields DEFICIT; high surplus yields STRONG.
        deficit = compute_savings_capacity(24000, 2200, 300, 0.15, 0.0)
        strong = compute_savings_capacity(120000, 2500, 0, 0.25, 0.0)
        self.assertEqual(deficit["capacity_status"], "DEFICIT")
        self.assertEqual(strong["capacity_status"], "STRONG")

    def test_us08_adjust_profile_for_life_event_partitions(self):
        # Technique: Category-Partition (Life event types: CHILD, WINDFALL, JOB_LOSS)
        # Expected: Dependents/savings/risk_score update per specification.
        p = create_investor_profile("I5", "Eve", 33, 70000, 2000, 15000, 0)
        res_child = adjust_profile_for_life_event(p, "CHILD", 500.0)
        self.assertEqual(res_child["updated_dependents"], 1)
        res_wind = adjust_profile_for_life_event(p, "WINDFALL", 120000.0)
        self.assertEqual(p.investor_tier, "HIGH_NET_WORTH")
        self.assertGreater(res_wind["updated_liquid_savings"], 100000.0)

    def test_us09_validate_kyc_suitability_partitions(self):
        # Technique: Category-Partition (Suitable vs Unsuitable due to tier/knowledge)
        # Expected: Returns suitable=True for aligned product, False with reasons otherwise.
        p = create_investor_profile("I6", "Fay", 35, 90000, 2000, 40000, 0, knowledge_level="NOVICE")
        p.risk_category = "GROWTH"
        res_bad = validate_kyc_suitability(p, 4, 2, 5000)
        self.assertFalse(res_bad["suitable"])
        res_ok = validate_kyc_suitability(p, 2, 2, 5000)
        self.assertTrue(res_ok["suitable"])

    def test_us10_generate_investor_summary_partitions(self):
        # Technique: Category-Partition (Healthy profile vs Underfunded profile)
        # Expected: Healthy profile yields EXCELLENT; underfunded yields lower rating & actions.
        healthy = create_investor_profile("I7", "Gus", 30, 100000, 2000, 25000, 0)
        healthy.goals.append(InvestmentGoal("G1", "Goal", 50000, 30000, 500, 10, 0.06, 0.02))
        sum_h = generate_investor_summary(healthy, 300, 0.04)
        self.assertEqual(sum_h["health_rating"], "EXCELLENT")

        weak = create_investor_profile("I8", "Hank", 40, 36000, 2500, 500, 2)
        sum_w = generate_investor_summary(weak, 1500, 0.18)
        self.assertIn(sum_w["health_rating"], ("FAIR", "NEEDS_ATTENTION"))
        self.assertTrue(len(sum_w["action_items"]) > 0)


if __name__ == "__main__":
    unittest.main()
