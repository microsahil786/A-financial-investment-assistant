"""US28: White-box branch coverage testing.
Exercises the true and false outcomes of decisions
within the financial goal validation function.
"""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28BranchCoverage(unittest.TestCase):

    def test_bc01_target_type_branch(self):
        # True branch: target is not numeric.
        with self.assertRaisesRegex(ValueError, "Target amount"):
            validate_financial_goal("10000", 2000, 24, "high")

        # False branch: target is numeric.
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["target_amount"], 10000)

    def test_bc02_target_value_branch(self):
        # True branch: target is invalid.
        for target in [0, -100, float("inf"), float("nan")]:
            with self.subTest(target=target):
                with self.assertRaisesRegex(ValueError, "Target amount"):
                    validate_financial_goal(
                        target, 2000, 24, "high"
                    )

        # False branch: target is finite and positive.
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["target_amount"], 10000)

    def test_bc03_savings_type_branch(self):
        # True branch: savings are not numeric.
        with self.assertRaisesRegex(ValueError, "Current savings"):
            validate_financial_goal(10000, "2000", 24, "high")

        # False branch: savings are numeric.
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["current_savings"], 2000)

    def test_bc04_savings_value_branch(self):
        # True branch: savings are negative or non-finite.
        for savings in [-1, float("inf"), float("nan")]:
            with self.subTest(savings=savings):
                with self.assertRaisesRegex(
                    ValueError, "Current savings"
                ):
                    validate_financial_goal(
                        10000, savings, 24, "high"
                    )

        # False branch: savings are finite and non-negative.
        result = validate_financial_goal(10000, 0, 24, "high")
        self.assertEqual(result["current_savings"], 0)

    def test_bc05_duration_type_branch(self):
        # True branch: duration is not an integer.
        with self.assertRaisesRegex(ValueError, "Duration"):
            validate_financial_goal(10000, 2000, 12.5, "high")

        # False branch: duration is an integer.
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["duration_months"], 24)

    def test_bc06_duration_value_branch(self):
        # True branch: duration is non-positive.
        with self.assertRaisesRegex(ValueError, "Duration"):
            validate_financial_goal(10000, 2000, 0, "high")

        # False branch: duration is positive.
        result = validate_financial_goal(10000, 2000, 1, "high")
        self.assertEqual(result["duration_months"], 1)

    def test_bc07_priority_branch(self):
        # True branch: priority is invalid.
        with self.assertRaisesRegex(ValueError, "Priority"):
            validate_financial_goal(10000, 2000, 24, "urgent")

        # False branch: priority is valid.
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["priority"], "high")

    def test_bc08_short_term_decision(self):
        # True branch: duration <= 12.
        result = validate_financial_goal(10000, 2000, 12, "high")
        self.assertEqual(result["classification"], "short-term")

        # False branch: duration > 12.
        result = validate_financial_goal(10000, 2000, 13, "high")
        self.assertEqual(result["classification"], "medium-term")

    def test_bc09_medium_term_decision(self):
        # True branch: duration <= 60 after exceeding 12.
        result = validate_financial_goal(10000, 2000, 60, "high")
        self.assertEqual(result["classification"], "medium-term")

        # False branch: duration > 60.
        result = validate_financial_goal(10000, 2000, 61, "high")
        self.assertEqual(result["classification"], "long-term")

    def test_bc10_goal_completion_branch(self):
        # True branch: savings >= target.
        result = validate_financial_goal(
            10000, 10000, 24, "high"
        )
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

        # False branch: savings < target.
        result = validate_financial_goal(
            10000, 9999, 24, "high"
        )
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 1)

if __name__ == "__main__":
    unittest.main()