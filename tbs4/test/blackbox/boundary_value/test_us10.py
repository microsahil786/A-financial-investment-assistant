"""US-10 (generate_investor_summary) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import calculate_debt_to_income_readiness, calculate_emergency_fund_target, evaluate_investment_goal, generate_investor_summary, recommend_asset_allocation


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS10(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-10."""

    def test_us10_summary_boundaries(self):
        # Technique: BVA (zero debt payments, negative debt error)
        p = create_investor_profile("B8", "ZeroDebt", 35, 60000, 2000, 10000, 0)
        res = generate_investor_summary(p, 0.0, 0.0)
        self.assertIn("health_score", res)
        with self.assertRaises(ValidationError):
            generate_investor_summary(p, -1.0, 0.0)


if __name__ == "__main__":
    unittest.main()
