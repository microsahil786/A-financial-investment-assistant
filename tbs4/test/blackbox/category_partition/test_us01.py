"""US-01 (create_investor_profile) - blackbox/category_partition tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import create_investor_profile


class TestUS01(unittest.TestCase):
    """Isolated blackbox/category_partition tests for US-01."""

    def test_us01_create_investor_profile_partitions(self):
        # Technique: Category-Partition (Tier partitions: RETAIL, AFFLUENT, HNW + invalid category)
        # Expected: Correct tier assigned; invalid employment_type raises ValidationError.
        retail = create_investor_profile("I1", "Alice", 28, 35000, 1800, 5000, 0, "SALARIED", "NOVICE")
        affluent = create_investor_profile("I2", "Bob", 40, 85000, 3000, 20000, 1, "SELF_EMPLOYED", "INTERMEDIATE")
        hnw = create_investor_profile("I3", "Carol", 50, 180000, 5000, 120000, 2, "CONTRACTOR", "ADVANCED")
        self.assertEqual(retail.investor_tier, "RETAIL")
        self.assertEqual(affluent.investor_tier, "AFFLUENT")
        self.assertEqual(hnw.investor_tier, "HIGH_NET_WORTH")
        with self.assertRaises(ValidationError):
            create_investor_profile("I4", "Dan", 30, 40000, 1500, 5000, 0, "FREELANCER", "NOVICE")


if __name__ == "__main__":
    unittest.main()
