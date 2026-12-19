"""US-01 (create_investor_profile) - blackbox/boundary_value tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import create_investor_profile


class TestUS01(unittest.TestCase):
    """Isolated blackbox/boundary_value tests for US-01."""

    def test_us01_age_and_dependents_boundaries(self):
        # Technique: Boundary Value Analysis (age in [18, 100], dependents in [0, 20])
        self.assertEqual(create_investor_profile("B1", "MinAge", 18, 0, 0, 0, 0).age, 18)
        self.assertEqual(create_investor_profile("B2", "MaxAge", 100, 0, 0, 0, 20).age, 100)
        with self.assertRaises(ValidationError):
            create_investor_profile("B3", "TooYoung", 17, 0, 0, 0, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("B4", "TooOld", 101, 0, 0, 0, 0)
        with self.assertRaises(ValidationError):
            create_investor_profile("B5", "TooManyDeps", 30, 10000, 500, 1000, 21)


if __name__ == "__main__":
    unittest.main()
