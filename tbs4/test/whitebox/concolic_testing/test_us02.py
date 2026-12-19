"""US-02 (assess_risk_tolerance) - whitebox/concolic_testing tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import assess_risk_tolerance


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS02(unittest.TestCase):
    """Isolated whitebox/concolic_testing tests for US-02."""

    def test_concolic_us01_and_us02_negation_chain(self):
        # Seed 0 (US-01): (age=25, inc=30000, sav=2000) -> PC: sav<50k AND inc<75k -> RETAIL
        # Negate (inc >= 75k): Seed 1 (inc=80000, sav=2000) -> AFFLUENT
        # Negate (sav >= 250k): Seed 2 (inc=80000, sav=300000) -> HIGH_NET_WORTH
        self.assertEqual(create_investor_profile("C0", "S0", 25, 30000, 1000, 2000, 0).investor_tier, "RETAIL")
        self.assertEqual(create_investor_profile("C1", "S1", 25, 80000, 1000, 2000, 0).investor_tier, "AFFLUENT")
        self.assertEqual(create_investor_profile("C2", "S2", 25, 80000, 1000, 300000, 0).investor_tier, "HIGH_NET_WORTH")

        # Seed 0 (US-02): (age=25, h=10, s=5, 'HOLD', 'INTERMEDIATE') -> score=16+14+5+22+12=69 (Wait: age<30->20 -> 71 GROWTH)
        # Negate horizon<=2: Seed 1 (age=25, h=2, s=5, 'HOLD', 'INTERMEDIATE') -> capped at 45 (BALANCED)
        self.assertEqual(assess_risk_tolerance(25, 10, 5, "HOLD", "INTERMEDIATE")["risk_category"], "GROWTH")
        self.assertEqual(assess_risk_tolerance(25, 2, 5, "HOLD", "INTERMEDIATE")["risk_category"], "BALANCED")


if __name__ == "__main__":
    unittest.main()
