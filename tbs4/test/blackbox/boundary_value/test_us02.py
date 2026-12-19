"""US-02 (assess_risk_tolerance) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import assess_risk_tolerance


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS02(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-02."""

    def test_us02_horizon_and_stability_boundaries(self):
        # Technique: BVA (horizon in [1, 60], income_stability in [1, 10], cap at horizon=2)
        res_h2 = assess_risk_tolerance(25, 2, 10, "BUY_MORE", "ADVANCED")
        self.assertLessEqual(res_h2["risk_score"], 45)
        res_h60 = assess_risk_tolerance(18, 60, 1, "SELL_ALL", "NOVICE")
        self.assertGreaterEqual(res_h60["risk_score"], 0)
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 0, 5, "HOLD", "INTERMEDIATE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 61, 5, "HOLD", "INTERMEDIATE")
        with self.assertRaises(ValidationError):
            assess_risk_tolerance(30, 5, 11, "HOLD", "INTERMEDIATE")


if __name__ == "__main__":
    unittest.main()
