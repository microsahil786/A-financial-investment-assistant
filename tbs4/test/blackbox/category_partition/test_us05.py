"""US-05 (recommend_asset_allocation) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import recommend_asset_allocation


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS05(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-05."""

    def test_us05_recommend_asset_allocation_partitions(self):
        # Technique: Category-Partition (Risk categories with/without alternatives)
        # Expected: Weights sum to 1.0; alternatives=False zeroes real_estate & commodities.
        alloc = recommend_asset_allocation("BALANCED", 35, 12, include_alternatives=False)
        self.assertAlmostEqual(sum(alloc.values()), 1.0, places=4)
        self.assertEqual(alloc["real_estate"], 0.0)
        self.assertEqual(alloc["commodities"], 0.0)


if __name__ == "__main__":
    unittest.main()
