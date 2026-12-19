"""US-04 (evaluate_investment_goal) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import evaluate_investment_goal


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS04(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-04."""

    def test_us04_goal_return_zero_and_bounds(self):
        # Technique: BVA (expected_annual_return == 0.0, horizon == 1 and 60)
        zero_ret = evaluate_investment_goal(InvestmentGoal("G0", "CashGoal", 12000, 0, 1000, 1, 0.0, 0.0))
        self.assertEqual(zero_ret["projected_value"], 12000.0)
        self.assertEqual(zero_ret["feasibility"], "ON_TRACK")
        with self.assertRaises(ValidationError):
            evaluate_investment_goal(InvestmentGoal("G1", "Bad", 1000, 0, 100, 0, 0.05, 0.02))


if __name__ == "__main__":
    unittest.main()
