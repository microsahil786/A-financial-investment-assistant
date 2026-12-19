"""US-09 (validate_kyc_suitability) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import validate_kyc_suitability


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS09(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-09."""

    def test_us09_kyc_age68_lockup5_boundary(self):
        # Technique: BVA (age == 68 and lockup_years == 5 vs 6)
        p = create_investor_profile("B7", "Senior", 68, 80000, 2000, 50000, 0)
        p.risk_category = "BALANCED"
        self.assertTrue(validate_kyc_suitability(p, 3, 5, 5000)["suitable"])
        self.assertFalse(validate_kyc_suitability(p, 3, 6, 5000)["suitable"])


if __name__ == "__main__":
    unittest.main()
