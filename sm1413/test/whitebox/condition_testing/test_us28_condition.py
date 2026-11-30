"""US28: White-box condition testing.
Tests individual Boolean conditions and compound
decisions, including short-circuit evaluation.
"""
import unittest
from sm1413.financial_goals import validate_financial_goal
class TestUS28ConditionTesting(unittest.TestCase):

    # Target amount conditions

    def test_ct01_target_not_finite(self):
        with self.assertRaisesRegex(ValueError, "Target amount"):
            validate_financial_goal(
                float("inf"), 2000, 24, "high"
            )

    def test_ct02_target_finite_non_positive(self):
        with self.assertRaisesRegex(ValueError, "Target amount"):
            validate_financial_goal(0, 2000, 24, "high")

    def test_ct03_target_finite_positive(self):
        result = validate_financial_goal(
            10000, 2000, 24, "high"
        )
        self.assertEqual(result["target_amount"], 10000)

    # Current savings conditions

    def test_ct04_savings_not_finite(self):
        with self.assertRaisesRegex(ValueError, "Current savings"):
            validate_financial_goal(
                10000, float("inf"), 24, "high"
            )

    def test_ct05_savings_finite_negative(self):
        with self.assertRaisesRegex(ValueError, "Current savings"):
            validate_financial_goal(10000, -1, 24, "high")

    def test_ct06_savings_finite_non_negative(self):
        result = validate_financial_goal(
            10000, 0, 24, "high"
        )
        self.assertEqual(result["current_savings"], 0)

    # Data type conditions

    def test_ct07_invalid_target_type(self):
        with self.assertRaisesRegex(ValueError, "Target amount"):
            validate_financial_goal(
                "10000", 2000, 24, "high"
            )

    def test_ct08_invalid_savings_type(self):
        with self.assertRaisesRegex(ValueError, "Current savings"):
            validate_financial_goal(
                10000, "2000", 24, "high"
            )

    def test_ct09_invalid_duration_type(self):
        with self.assertRaisesRegex(ValueError, "Duration"):
            validate_financial_goal(
                10000, 2000, 12.5, "high"
            )

    def test_ct10_valid_input_types(self):
        result = validate_financial_goal(
            10000.50, 2000.25, 24, "high"
        )
        self.assertEqual(result["remaining_amount"], 8000.25)

    # Duration conditions

    def test_ct11_non_positive_duration(self):
        with self.assertRaisesRegex(ValueError, "Duration"):
            validate_financial_goal(10000, 2000, 0, "high")

    def test_ct12_positive_duration(self):
        result = validate_financial_goal(
            10000, 2000, 1, "high"
        )
        self.assertEqual(result["duration_months"], 1)

    # Priority conditions

    def test_ct13_invalid_priority(self):
        with self.assertRaisesRegex(ValueError, "Priority"):
            validate_financial_goal(
                10000, 2000, 24, "urgent"
            )

    def test_ct14_valid_priorities(self):
        for priority in ["low", "medium", "high"]:
            with self.subTest(priority=priority):
                result = validate_financial_goal(
                    10000, 2000, 24, priority
                )
                self.assertEqual(result["priority"], priority)

    # Classification conditions

    def test_ct15_short_term_condition(self):
        result = validate_financial_goal(
            10000, 2000, 12, "high"
        )
        self.assertEqual(result["classification"], "short-term")

    def test_ct16_medium_term_condition(self):
        result = validate_financial_goal(
            10000, 2000, 13, "high"
        )
        self.assertEqual(result["classification"], "medium-term")

    def test_ct17_long_term_condition(self):
        result = validate_financial_goal(
            10000, 2000, 61, "high"
        )
        self.assertEqual(result["classification"], "long-term")

    # Goal completion conditions

    def test_ct18_goal_achieved(self):
        result = validate_financial_goal(
            10000, 10000, 24, "high"
        )
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    def test_ct19_goal_in_progress(self):
        result = validate_financial_goal(
            10000, 9999, 24, "high"
        )
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 1)

if __name__ == "__main__":
    unittest.main()