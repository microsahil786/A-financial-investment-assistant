"""US-03 (calculate_emergency_fund_target) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import calculate_emergency_fund_target


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS03(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-03."""

    def test_us03_emergency_fund_ratio_boundaries(self):
        # Technique: BVA (coverage_ratio exactly 1.0 and 0.5)
        exact_one = calculate_emergency_fund_target(1000, "SALARIED", 0, 4000)
        self.assertEqual(exact_one["status"], "ADEQUATE")
        exact_half = calculate_emergency_fund_target(1000, "SALARIED", 0, 2000)
        self.assertEqual(exact_half["status"], "PARTIAL")
        just_below_half = calculate_emergency_fund_target(1000, "SALARIED", 0, 1999.99)
        self.assertEqual(just_below_half["status"], "CRITICAL")


if __name__ == "__main__":
    unittest.main()
