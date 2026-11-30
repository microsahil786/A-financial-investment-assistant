"""US28: Tests derived from manual symbolic execution.
Exercises nine validation failure paths and
six successful execution paths.
"""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28SymbolicExecution(unittest.TestCase):

    def test_se01_invalid_target_type(self):
        with self.assertRaisesRegex(
            ValueError, "Target amount must be numeric"
        ):
            validate_financial_goal(
                "10000", 2000, 24, "high"
            )

    def test_se02_non_finite_target(self):
        with self.assertRaisesRegex(
            ValueError, "Target amount must be finite and positive"
        ):
            validate_financial_goal(
                float("inf"), 2000, 24, "high"
            )

    def test_se03_non_positive_target(self):
        with self.assertRaisesRegex(
            ValueError, "Target amount must be finite and positive"
        ):
            validate_financial_goal(
                0, 2000, 24, "high"
            )

    def test_se04_invalid_savings_type(self):
        with self.assertRaisesRegex(
            ValueError, "Current savings must be numeric"
        ):
            validate_financial_goal(
                10000, "2000", 24, "high"
            )

    def test_se05_non_finite_savings(self):
        with self.assertRaisesRegex(
            ValueError,
            "Current savings must be finite and non-negative"
        ):
            validate_financial_goal(
                10000, float("inf"), 24, "high"
            )

    def test_se06_negative_savings(self):
        with self.assertRaisesRegex(
            ValueError,
            "Current savings must be finite and non-negative"
        ):
            validate_financial_goal(
                10000, -1, 24, "high"
            )

    def test_se07_invalid_duration_type(self):
        with self.assertRaisesRegex(
            ValueError, "Duration must be a whole number"
        ):
            validate_financial_goal(
                10000, 2000, 12.5, "high"
            )

    def test_se08_non_positive_duration(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(
                10000, 2000, 0, "high"
            )

    def test_se09_invalid_priority(self):
        with self.assertRaisesRegex(
            ValueError, "Priority must be low, medium or high"
        ):
            validate_financial_goal(
                10000, 2000, 24, "urgent"
            )

    def test_se10_short_term_in_progress(self):
        result = validate_financial_goal(
            10000, 2000, 12, "high"
        )

        self.assertEqual(
            result["classification"], "short-term"
        )
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_se11_short_term_achieved(self):
        result = validate_financial_goal(
            10000, 10000, 12, "high"
        )

        self.assertEqual(
            result["classification"], "short-term"
        )
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    def test_se12_medium_term_in_progress(self):
        result = validate_financial_goal(
            10000, 2000, 24, "medium"
        )

        self.assertEqual(
            result["classification"], "medium-term"
        )
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_se13_medium_term_achieved(self):
        result = validate_financial_goal(
            10000, 10000, 24, "medium"
        )

        self.assertEqual(
            result["classification"], "medium-term"
        )
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    def test_se14_long_term_in_progress(self):
        result = validate_financial_goal(
            10000, 2000, 61, "low"
        )

        self.assertEqual(
            result["classification"], "long-term"
        )
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 8000)

    def test_se15_long_term_achieved(self):
        result = validate_financial_goal(
            10000, 10000, 61, "low"
        )

        self.assertEqual(
            result["classification"], "long-term"
        )
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

if __name__ == "__main__":
    unittest.main()