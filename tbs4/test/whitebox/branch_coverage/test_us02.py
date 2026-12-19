"""US-02 (assess_risk_tolerance) - whitebox/branch_coverage tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import assess_risk_tolerance


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS02(unittest.TestCase):
    """Isolated whitebox/branch_coverage tests for US-02."""

    def test_us02_all_age_horizon_category_branches(self):
        # Technique: Branch Coverage (age <30, <45, <60, >=60; horizon tiers; all 5 categories)
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(15, 5, 5, "HOLD", "NOVICE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 5, 5, "HOLD", "BAD")
        self.assertEqual(assess_risk_tolerance(25, 16, 8, "BUY_MORE", "ADVANCED")["risk_category"], "AGGRESSIVE")
        self.assertEqual(assess_risk_tolerance(35, 10, 8, "HOLD", "ADVANCED")["risk_category"], "GROWTH")
        self.assertEqual(assess_risk_tolerance(50, 4, 2, "SELL_SOME", "INTERMEDIATE")["risk_category"], "MODERATE")
        self.assertEqual(assess_risk_tolerance(65, 2, 2, "SELL_ALL", "NOVICE")["risk_category"], "CONSERVATIVE")


if __name__ == "__main__":
    unittest.main()
