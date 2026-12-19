"""US-10 (generate_investor_summary) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import calculate_debt_to_income_readiness, calculate_emergency_fund_target, evaluate_investment_goal, generate_investor_summary, recommend_asset_allocation


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS10(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-10."""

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
