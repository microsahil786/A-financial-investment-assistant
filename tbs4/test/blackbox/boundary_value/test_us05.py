"""US-05 (recommend_asset_allocation) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import recommend_asset_allocation


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS05(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-05."""

    def test_us05_allocation_age60_and_horizon3_boundaries(self):
        # Technique: BVA (age 59 vs 60, horizon 3 vs 4)
        a59 = recommend_asset_allocation("GROWTH", 59, 4)
        a60 = recommend_asset_allocation("GROWTH", 60, 4)
        self.assertLess(a60["equities"], a59["equities"])
        h3 = recommend_asset_allocation("GROWTH", 40, 3)
        self.assertGreater(h3["cash"], 0.02)


if __name__ == "__main__":
    unittest.main()
