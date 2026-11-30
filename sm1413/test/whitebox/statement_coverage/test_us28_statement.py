"""US28: White-box statement coverage testing.
Tests exercise the executable statements within
validate_financial_goal, including validation errors,
classification assignments and completion status.
"""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28StatementCoverage(unittest.TestCase):

    def test_sc01_invalid_target_type(self):
        # Execute the target type validation error statement.
        with self.assertRaisesRegex(ValueError, "Target amount"):
            validate_financial_goal("10000", 2000, 24, "high")

    def test_sc02_invalid_target_value(self):
        # Execute the non-positive target error statement.
        with self.assertRaisesRegex(ValueError, "Target amount"):
            validate_financial_goal(0, 2000, 24, "high")

    def test_sc03_invalid_savings_type(self):
        # Execute the savings type validation error statement.
        with self.assertRaisesRegex(ValueError, "Current savings"):
            validate_financial_goal(10000, "2000", 24, "high")

    def test_sc04_invalid_savings_value(self):
        # Execute the negative savings error statement.
        with self.assertRaisesRegex(ValueError, "Current savings"):
            validate_financial_goal(10000, -1, 24, "high")

    def test_sc05_invalid_duration_type(self):
        # Execute the duration type validation error statement.
        with self.assertRaisesRegex(ValueError, "Duration"):
            validate_financial_goal(10000, 2000, 12.5, "high")

    def test_sc06_invalid_duration_value(self):
        # Execute the non-positive duration error statement.
        with self.assertRaisesRegex(ValueError, "Duration"):
            validate_financial_goal(10000, 2000, 0, "high")

    def test_sc07_invalid_priority(self):
        # Execute the priority validation error statement.
        with self.assertRaisesRegex(ValueError, "Priority"):
            validate_financial_goal(10000, 2000, 24, "urgent")

    def test_sc08_short_term_in_progress(self):
        # Execute short-term classification and remaining
        # amount calculation statements.
        result = validate_financial_goal(
            10000, 2000, 12, "high"
        )

        self.assertEqual(result["classification"], "short-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_sc09_medium_term_achieved(self):
        # Execute medium-term classification and achieved
        # status assignment statements.
        result = validate_financial_goal(
            10000, 10000, 24, "medium"
        )

        self.assertEqual(result["classification"], "medium-term")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    def test_sc10_long_term_goal(self):
        # Execute long-term classification and return statement.
        result = validate_financial_goal(
            20000, 5000, 72, "low"
        )

        expected = {
            "target_amount": 20000,
            "current_savings": 5000,
            "duration_months": 72,
            "priority": "low",
            "classification": "long-term",
            "status": "in-progress",
            "remaining_amount": 15000
        }

        self.assertEqual(result, expected)

if __name__ == "__main__":
    unittest.main()

    