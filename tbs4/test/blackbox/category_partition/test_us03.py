"""US-03 (calculate_emergency_fund_target) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import calculate_emergency_fund_target


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS03(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-03."""

    def test_us03_calculate_emergency_fund_target_partitions(self):
        # Technique: Category-Partition (Employment types x adequacy status)
        # Expected: ADEQUATE, PARTIAL, and CRITICAL classifications match coverage ratio.
        adq = calculate_emergency_fund_target(2000, "SALARIED", 0, 10000, False)
        part = calculate_emergency_fund_target(2000, "CONTRACTOR", 1, 8000, False)
        crit = calculate_emergency_fund_target(2000, "RETIRED", 0, 3000, True)
        self.assertEqual(adq["status"], "ADEQUATE")
        self.assertEqual(part["status"], "PARTIAL")
        self.assertEqual(crit["status"], "CRITICAL")


if __name__ == "__main__":
    unittest.main()
