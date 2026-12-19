"""US-06 (calculate_debt_to_income_readiness) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import calculate_debt_to_income_readiness


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS06(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-06."""

    def test_us06_debt_to_income_readiness_partitions(self):
        # Technique: Category-Partition (Emergency status x APR vs market return)
        # Expected: CRITICAL -> BUILD_EMERGENCY_FUND_FIRST; low DTI -> READY_TO_INVEST.
        crit = calculate_debt_to_income_readiness(5000, 500, 0.05, 0.07, "CRITICAL")
        ready = calculate_debt_to_income_readiness(5000, 500, 0.04, 0.07, "ADEQUATE")
        self.assertEqual(crit["recommendation"], "BUILD_EMERGENCY_FUND_FIRST")
        self.assertEqual(ready["recommendation"], "READY_TO_INVEST")


if __name__ == "__main__":
    unittest.main()
