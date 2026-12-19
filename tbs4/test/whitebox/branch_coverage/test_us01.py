"""US-01 (create_investor_profile) - whitebox/branch_coverage tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import create_investor_profile


class TestUS01(unittest.TestCase):
    """Isolated whitebox/branch_coverage tests for US-01."""

    def test_us01_validation_and_tier_branches(self):
        # Technique: Branch Coverage (all negative validation branches + 3 tiers)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "   ", 30, 50000, 1000, 1000, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, -1, 1000, 1000, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, 50000, -1, 1000, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, 50000, 1000, -1, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("ID", "Name", 30, 50000, 1000, 1000, 0, "SALARIED", "EXPERT")
        self.assertEqual(create_investor_profile("I1", "N", 30, 60000, 1000, 260000, 0).investor_tier, "HIGH_NET_WORTH")
        self.assertEqual(create_investor_profile("I2", "N", 30, 40000, 1000, 60000, 0).investor_tier, "AFFLUENT")


if __name__ == "__main__":
    unittest.main()
