"""US-09 (validate_kyc_suitability) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import validate_kyc_suitability


def create_investor_profile(investor_id, name, age, annual_income, monthly_expenses, liquid_savings, dependents, employment_type='SALARIED', knowledge_level='INTERMEDIATE'):
    tier = 'HIGH_NET_WORTH' if (liquid_savings >= 250000 or (annual_income >= 150000 and liquid_savings >= 100000)) else ('AFFLUENT' if (liquid_savings >= 50000 or annual_income >= 75000) else 'RETAIL')
    return InvestorProfile(investor_id=investor_id, name=name, age=age, annual_income=float(annual_income), monthly_expenses=float(monthly_expenses), liquid_savings=float(liquid_savings), dependents=dependents, employment_type=employment_type, investor_tier=tier, knowledge_level=knowledge_level)


class TestUS09(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-09."""

    def test_us09_validate_kyc_suitability_partitions(self):
        # Technique: Category-Partition (Suitable vs Unsuitable due to tier/knowledge)
        # Expected: Returns suitable=True for aligned product, False with reasons otherwise.
        p = create_investor_profile("I6", "Fay", 35, 90000, 2000, 40000, 0, knowledge_level="NOVICE")
        p.risk_category = "GROWTH"
        res_bad = validate_kyc_suitability(p, 4, 2, 5000)
        self.assertFalse(res_bad["suitable"])
        res_ok = validate_kyc_suitability(p, 2, 2, 5000)
        self.assertTrue(res_ok["suitable"])


if __name__ == "__main__":
    unittest.main()
