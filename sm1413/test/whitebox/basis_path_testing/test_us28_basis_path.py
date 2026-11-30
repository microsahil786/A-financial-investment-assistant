"""US28: White-box basis path testing.
Test cases derived from the control flow graph
and cyclomatic complexity of 13.
"""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28BasisPath(unittest.TestCase):

    def test_path_01_invalid_target_type(self):
        with self.assertRaisesRegex(
            ValueError, "Target amount must be numeric"
        ):
            validate_financial_goal("10000", 2000, 24, "high")

    def test_path_02_non_finite_target(self):
        with self.assertRaisesRegex(
            ValueError, "Target amount must be finite and positive"
        ):
            validate_financial_goal(float("inf"), 2000, 24, "high")

    def test_path_03_non_positive_target(self):
        with self.assertRaisesRegex(
            ValueError, "Target amount must be finite and positive"
        ):
            validate_financial_goal(0, 2000, 24, "high")

    def test_path_04_invalid_savings_type(self):
        with self.assertRaisesRegex(
            ValueError, "Current savings must be numeric"
        ):
            validate_financial_goal(10000, "2000", 24, "high")

    def test_path_05_non_finite_savings(self):
        with self.assertRaisesRegex(
            ValueError, "Current savings must be finite and non-negative"
        ):
            validate_financial_goal(10000, float("inf"), 24, "high")

    def test_path_06_negative_savings(self):
        with self.assertRaisesRegex(
            ValueError, "Current savings must be finite and non-negative"
        ):
            validate_financial_goal(10000, -1, 24, "high")

    def test_path_07_invalid_duration_type(self):
        with self.assertRaisesRegex(
            ValueError, "Duration must be a whole number"
        ):
            validate_financial_goal(10000, 2000, 12.5, "high")

    def test_path_08_non_positive_duration(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, 0, "high")

    def test_path_09_invalid_priority(self):
        with self.assertRaisesRegex(
            ValueError, "Priority must be low, medium or high"
        ):
            validate_financial_goal(10000, 2000, 24, "urgent")

    def test_path_10_short_term_in_progress(self):
        result = validate_financial_goal(
            10000, 2000, 12, "high"
        )

        self.assertEqual(result["classification"], "short-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_path_11_medium_term_in_progress(self):
        result = validate_financial_goal(
            10000, 2000, 24, "medium"
        )

        self.assertEqual(result["classification"], "medium-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_path_12_long_term_in_progress(self):
        result = validate_financial_goal(
            10000, 2000, 61, "low"
        )

        self.assertEqual(result["classification"], "long-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_path_13_goal_achieved(self):
        result = validate_financial_goal(
            10000, 10000, 12, "high"
        )

        self.assertEqual(result["classification"], "short-term")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

if __name__ == "__main__":
    unittest.main()