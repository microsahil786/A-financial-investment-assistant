"""US-02 (assess_risk_tolerance) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import assess_risk_tolerance


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS02(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-02."""

    def test_us02_assess_risk_tolerance_partitions(self):
        # Technique: Category-Partition (Conservative vs Aggressive vs invalid reaction)
        # Expected: Conservative score <25, Aggressive >=82, invalid raises ValidationError.
        cons = assess_risk_tolerance(70, 2, 2, "SELL_ALL", "NOVICE")
        aggr = assess_risk_tolerance(25, 20, 10, "BUY_MORE", "ADVANCED")
        self.assertEqual(cons["risk_category"], "CONSERVATIVE")
        self.assertEqual(aggr["risk_category"], "AGGRESSIVE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 10, 5, "PANIC", "INTERMEDIATE")


if __name__ == "__main__":
    unittest.main()
