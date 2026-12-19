"""US-01 (create_investor_profile) - whitebox/path_coverage tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import create_investor_profile


class TestUS01(unittest.TestCase):
    """Isolated whitebox/path_coverage tests for US-01."""

    def test_us01_compound_tier_conditions(self):
        # Condition: liquid_savings >= 250k (T/F) OR (annual_income >= 150k AND liquid_savings >= 100k)
        # Path 1: high income alone (<100k savings) -> AFFLUENT, not HNW
        p1 = create_investor_profile("P1", "HighIncLowSav", 35, 200000, 3000, 40000, 0)
        self.assertEqual(p1.investor_tier, "AFFLUENT")
        # Path 2: high income + >=100k savings -> HIGH_NET_WORTH
        p2 = create_investor_profile("P2", "HighIncHighSav", 35, 160000, 3000, 110000, 0)
        self.assertEqual(p2.investor_tier, "HIGH_NET_WORTH")


if __name__ == "__main__":
    unittest.main()
