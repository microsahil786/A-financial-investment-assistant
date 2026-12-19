"""US-08 (adjust_profile_for_life_event) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import adjust_profile_for_life_event


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS08(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-08."""

    def test_us08_adjust_profile_for_life_event_partitions(self):
        # Technique: Category-Partition (Life event types: CHILD, WINDFALL, JOB_LOSS)
        # Expected: Dependents/savings/risk_score update per specification.
        p = create_investor_profile("I5", "Eve", 33, 70000, 2000, 15000, 0)
        res_child = adjust_profile_for_life_event(p, "CHILD", 500.0)
        self.assertEqual(res_child["updated_dependents"], 1)
        res_wind = adjust_profile_for_life_event(p, "WINDFALL", 120000.0)
        self.assertEqual(p.investor_tier, "HIGH_NET_WORTH")
        self.assertGreater(res_wind["updated_liquid_savings"], 100000.0)


if __name__ == "__main__":
    unittest.main()
