"""US28 black-box testing using Boundary Value Analysis."""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28BoundaryValues(unittest.TestCase):
    def test_target_below_zero(self):
        # BVA: Immediately below the target boundary.
        with self.assertRaises(ValueError):
            validate_financial_goal(-0.01, 0, 12, "high")

    def test_target_equal_zero(self):
        # BVA: Invalid lower boundary.
        with self.assertRaises(ValueError):
            validate_financial_goal(0, 0, 12, "high")

    def test_target_above_zero(self):
        # BVA: Immediately above the target boundary.
        result = validate_financial_goal(0.01, 0, 12, "high")
        self.assertEqual(result["remaining_amount"], 0.01)

    def test_savings_below_zero(self):
        # BVA: Invalid savings below the lower boundary.
        with self.assertRaises(ValueError):
            validate_financial_goal(1000, -0.01, 12, "high")

    def test_savings_equal_zero(self):
        # BVA: Valid minimum savings.
        result = validate_financial_goal(1000, 0, 12, "high")
        self.assertEqual(result["remaining_amount"], 1000)

    def test_savings_above_zero(self):
        # BVA: Savings immediately above zero.
        result = validate_financial_goal(1000, 0.01, 12, "high")
        self.assertAlmostEqual(result["remaining_amount"], 999.99)

    def test_duration_zero(self):
        # BVA: Below the minimum valid duration.
        with self.assertRaises(ValueError):
            validate_financial_goal(1000, 100, 0, "high")

    def test_duration_one(self):
        # BVA: Minimum valid duration.
        result = validate_financial_goal(1000, 100, 1, "high")
        self.assertEqual(result["classification"], "short-term")

    def test_duration_two(self):
        # BVA: Immediately above the minimum duration.
        result = validate_financial_goal(1000, 100, 2, "high")
        self.assertEqual(result["classification"], "short-term")

    def test_duration_eleven(self):
        # BVA: Immediately below the short-term limit.
        result = validate_financial_goal(1000, 100, 11, "high")
        self.assertEqual(result["classification"], "short-term")

    def test_duration_twelve(self):
        # BVA: Maximum short-term duration.
        result = validate_financial_goal(1000, 100, 12, "high")
        self.assertEqual(result["classification"], "short-term")

    def test_duration_thirteen(self):
        # BVA: Minimum medium-term duration.
        result = validate_financial_goal(1000, 100, 13, "high")
        self.assertEqual(result["classification"], "medium-term")

    def test_duration_fifty_nine(self):
        # BVA: Immediately below the medium-term limit.
        result = validate_financial_goal(1000, 100, 59, "high")
        self.assertEqual(result["classification"], "medium-term")

    def test_duration_sixty(self):
        # BVA: Maximum medium-term duration.
        result = validate_financial_goal(1000, 100, 60, "high")
        self.assertEqual(result["classification"], "medium-term")

    def test_duration_sixty_one(self):
        # BVA: Minimum long-term duration.
        result = validate_financial_goal(1000, 100, 61, "high")
        self.assertEqual(result["classification"], "long-term")

    def test_savings_below_target(self):
        # BVA: Savings immediately below the target.
        result = validate_financial_goal(1000, 999.99, 12, "high")
        self.assertEqual(result["status"], "in-progress")
        self.assertAlmostEqual(result["remaining_amount"], 0.01)

    def test_savings_equal_target(self):
        # BVA: Savings exactly equal to the target.
        result = validate_financial_goal(1000, 1000, 12, "high")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    def test_savings_above_target(self):
        # BVA: Savings immediately above the target.
        result = validate_financial_goal(1000, 1000.01, 12, "high")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

if __name__ == "__main__":
    unittest.main()
