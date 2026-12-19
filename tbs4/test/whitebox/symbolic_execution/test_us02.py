"""US-02 (assess_risk_tolerance) - whitebox/symbolic_execution tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import assess_risk_tolerance


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS02(unittest.TestCase):
    """Isolated whitebox/symbolic_execution tests for US-02."""

    def test_symbolic_us02_risk_score_tree(self):
        # Symbolic vars: a = alpha_age, h = alpha_hor, s = alpha_stab, r = alpha_react, k = alpha_know
        # PC_cap: h <= 2 AND (age_score + hor_score + s + r_pts + k_pts) > 45 -> capped at 45 (BALANCED)
        # PC_low: a >= 60 AND h < 3 AND s=1 AND r='SELL_ALL' AND k='NOVICE' -> total = 4+2+1+5+5 = 17 < 25 (CONSERVATIVE)
        capped = assess_risk_tolerance(22, 2, 10, "BUY_MORE", "ADVANCED")
        self.assertEqual(capped["risk_score"], 45)
        self.assertEqual(capped["risk_category"], "BALANCED")
        low = assess_risk_tolerance(65, 1, 1, "SELL_ALL", "NOVICE")
        self.assertEqual(low["risk_score"], 17)
        self.assertEqual(low["risk_category"], "CONSERVATIVE")


if __name__ == "__main__":
    unittest.main()
