"""US-07 (compute_savings_capacity) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import compute_savings_capacity


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS07(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-07."""

    def test_us07_compute_savings_capacity_partitions(self):
        # Technique: Category-Partition (Deficit vs Strong savings rate)
        # Expected: Negative surplus yields DEFICIT; high surplus yields STRONG.
        deficit = compute_savings_capacity(24000, 2200, 300, 0.15, 0.0)
        strong = compute_savings_capacity(120000, 2500, 0, 0.25, 0.0)
        self.assertEqual(deficit["capacity_status"], "DEFICIT")
        self.assertEqual(strong["capacity_status"], "STRONG")


if __name__ == "__main__":
    unittest.main()
