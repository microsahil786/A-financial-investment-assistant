"""US-04 (evaluate_investment_goal) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import evaluate_investment_goal


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS04(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-04."""

    def test_us04_evaluate_investment_goal_partitions(self):
        # Technique: Category-Partition (ON_TRACK vs ADJUST_CONTRIBUTION vs UNREALISTIC)
        # Expected: Correct feasibility label computed from projected funding ratio.
        on_track = evaluate_investment_goal(InvestmentGoal("G1", "Retire", 100000, 40000, 800, 15, 0.07, 0.02))
        unrealistic = evaluate_investment_goal(InvestmentGoal("G2", "House", 500000, 1000, 100, 5, 0.04, 0.03))
        self.assertEqual(on_track["feasibility"], "ON_TRACK")
        self.assertEqual(unrealistic["feasibility"], "UNREALISTIC")


if __name__ == "__main__":
    unittest.main()
