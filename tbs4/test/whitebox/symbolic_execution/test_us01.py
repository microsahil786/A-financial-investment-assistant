"""US-01 (create_investor_profile) - whitebox/symbolic_execution tests for tbs4."""

import unittest

from investment_assistant.models import InvestmentGoal, InvestorProfile, ValidationError
from investment_assistant.profile_manager import create_investor_profile


class TestUS01(unittest.TestCase):
    """Isolated whitebox/symbolic_execution tests for US-01."""

    def test_symbolic_us01_investor_tier_tree(self):
        # Symbolic vars: inc = alpha_inc, sav = alpha_sav (with valid age=30, exp=1500, dep=0)
        # PC1: sav >= 250000 -> tier = HIGH_NET_WORTH
        # PC2: sav < 250000 AND inc >= 150000 AND sav >= 100000 -> tier = HIGH_NET_WORTH
        # PC3: sav < 250000 AND NOT(inc>=150000 AND sav>=100000) AND (sav >= 50000 OR inc >= 75000) -> AFFLUENT
        # PC4: sav < 50000 AND inc < 75000 -> RETAIL
        self.assertEqual(create_investor_profile("SE1", "A", 30, 30000, 1500, 250000, 0).investor_tier, "HIGH_NET_WORTH")
        self.assertEqual(create_investor_profile("SE2", "B", 30, 150000, 1500, 100000, 0).investor_tier, "HIGH_NET_WORTH")
        self.assertEqual(create_investor_profile("SE3", "C", 30, 75000, 1500, 10000, 0).investor_tier, "AFFLUENT")
        self.assertEqual(create_investor_profile("SE4", "D", 30, 40000, 1500, 10000, 0).investor_tier, "RETAIL")


if __name__ == "__main__":
    unittest.main()
