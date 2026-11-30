"""US28: Specification-based testing.
Each test verifies an acceptance criterion defined
in the financial goal validation user story.
"""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28Specification(unittest.TestCase):

    def test_ac01_positive_target_amount(self):
        """AC01: Target amount must be greater than zero."""

        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["target_amount"], 10000)

        for target in [0, -1, -10000]:
            with self.subTest(target=target):
                with self.assertRaises(ValueError):
                    validate_financial_goal(
                        target, 2000, 24, "high"
                    )

    def test_ac02_non_negative_savings(self):
        """AC02: Current savings must be non-negative."""

        for savings in [0, 2000, 10000]:
            with self.subTest(savings=savings):
                result = validate_financial_goal(
                    10000, savings, 24, "high"
                )
                self.assertEqual(
                    result["current_savings"], savings
                )

        with self.assertRaises(ValueError):
            validate_financial_goal(10000, -1, 24, "high")

    def test_ac03_positive_integer_duration(self):
        """AC03: Duration must be a positive whole number."""

        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["duration_months"], 24)

        for duration in [0, -1, 12.5, "24", True]:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    validate_financial_goal(
                        10000, 2000, duration, "high"
                    )

    def test_ac04_valid_priority(self):
        """AC04: Priority must be low, medium or high."""

        for priority in ["low", "medium", "high"]:
            with self.subTest(priority=priority):
                result = validate_financial_goal(
                    10000, 2000, 24, priority
                )
                self.assertEqual(result["priority"], priority)

        for priority in ["urgent", "", None]:
            with self.subTest(priority=priority):
                with self.assertRaises(ValueError):
                    validate_financial_goal(
                        10000, 2000, 24, priority
                    )

    def test_ac05_meaningful_error_messages(self):
        """AC05: Invalid inputs produce meaningful errors."""

        cases = [
            ((0, 2000, 24, "high"), "Target amount"),
            ((10000, -1, 24, "high"), "Current savings"),
            ((10000, 2000, 0, "high"), "Duration"),
            ((10000, 2000, 24, "urgent"), "Priority")
        ]

        for inputs, expected_message in cases:
            with self.subTest(inputs=inputs):
                with self.assertRaisesRegex(
                    ValueError, expected_message
                ):
                    validate_financial_goal(*inputs)

    def test_ac06_goal_classification(self):
        """AC06: Classify goals according to duration."""

        cases = [
            (1, "short-term"),
            (12, "short-term"),
            (13, "medium-term"),
            (60, "medium-term"),
            (61, "long-term"),
            (120, "long-term")
        ]

        for duration, expected in cases:
            with self.subTest(duration=duration):
                result = validate_financial_goal(
                    10000, 2000, duration, "high"
                )
                self.assertEqual(
                    result["classification"], expected
                )

    def test_ac07_achieved_goal_identification(self):
        """AC07: Identify achieved and unfinished goals."""

        cases = [
            (2000, "in-progress", 8000),
            (9999, "in-progress", 1),
            (10000, "achieved", 0),
            (12000, "achieved", 0)
        ]

        for savings, status, remaining in cases:
            with self.subTest(savings=savings):
                result = validate_financial_goal(
                    10000, savings, 24, "high"
                )

                self.assertEqual(result["status"], status)
                self.assertEqual(
                    result["remaining_amount"], remaining
                )

if __name__ == "__main__":
    unittest.main()