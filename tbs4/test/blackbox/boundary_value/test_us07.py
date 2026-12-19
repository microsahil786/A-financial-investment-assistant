"""US-07 (compute_savings_capacity) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import compute_savings_capacity


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS07(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-07."""

    def test_us07_tax_rate_boundaries(self):
        # Technique: BVA (effective_tax_rate 0.0, break-even surplus, 0.75 invalid)
        br_even = compute_savings_capacity(24000, 2000, 0, 0.0, 0.0)
        self.assertEqual(br_even["capacity_status"], "BREAK_EVEN")
        with self.assertRaises(ValidationError):
            compute_savings_capacity(50000, 1000, 0, 0.75, 0.0)


if __name__ == "__main__":
    unittest.main()
