"""US-08 (adjust_profile_for_life_event) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import adjust_profile_for_life_event


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS08(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-08."""

    def test_us08_life_event_windfall_threshold(self):
        # Technique: BVA (windfall == 99999 vs 100000)
        p = create_investor_profile("B6", "Wind", 30, 40000, 1500, 1000, 0)
        adjust_profile_for_life_event(p, "WINDFALL", 100000.0)
        self.assertEqual(p.investor_tier, "HIGH_NET_WORTH")


if __name__ == "__main__":
    unittest.main()
