"""US28 black-box testing using the Category Partition Method."""
import unittest

from sm1413.financial_goals import validate_financial_goal

class TestUS28CategoryPartition(unittest.TestCase):

    # CPM01: Short-term, zero savings, high priority.
    def test_short_term_zero_savings(self):
        result = validate_financial_goal(3000, 0, 6, "high")

        self.assertEqual(result["classification"], "short-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 3000)

    # CPM02: Short-term, partial savings, medium priority.
    def test_short_term_partial_savings(self):
        result = validate_financial_goal(5000, 2000, 9, "medium")

        self.assertEqual(result["classification"], "short-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 3000)

    # CPM03: Short-term, achieved goal, low priority.
    def test_short_term_achieved(self):
        result = validate_financial_goal(2000, 2000, 12, "low")

        self.assertEqual(result["classification"], "short-term")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    # CPM04: Medium-term, zero savings, low priority.
    def test_medium_term_zero_savings(self):
        result = validate_financial_goal(15000, 0, 24, "low")

        self.assertEqual(result["classification"], "medium-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 15000)

    # CPM05: Medium-term, partial savings, high priority.
    def test_medium_term_partial_savings(self):
        result = validate_financial_goal(20000, 8000, 36, "high")

        self.assertEqual(result["classification"], "medium-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 12000)

    # CPM06: Medium-term, excess savings, medium priority.
    def test_medium_term_excess_savings(self):
        result = validate_financial_goal(10000, 12000, 48, "medium")

        self.assertEqual(result["classification"], "medium-term")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    # CPM07: Long-term, zero savings, medium priority.
    def test_long_term_zero_savings(self):
        result = validate_financial_goal(50000, 0, 84, "medium")

        self.assertEqual(result["classification"], "long-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 50000)

    # CPM08: Long-term, partial savings, low priority.
    def test_long_term_partial_savings(self):
        result = validate_financial_goal(60000, 15000, 120, "low")

        self.assertEqual(result["classification"], "long-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 45000)

    # CPM09: Long-term, achieved goal, high priority.
    def test_long_term_achieved(self):
        result = validate_financial_goal(80000, 80000, 180, "high")

        self.assertEqual(result["classification"], "long-term")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    # CPM10: Valid decimal amounts and medium-term duration.
    def test_decimal_financial_amounts(self):
        result = validate_financial_goal(
            12500.75, 2500.25, 30, "medium"
        )

        self.assertEqual(result["classification"], "medium-term")
        self.assertEqual(result["status"], "in-progress")
        self.assertAlmostEqual(result["remaining_amount"], 10000.50)

    # CPM11: Zero target combined with otherwise valid inputs.
    def test_zero_target(self):
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            validate_financial_goal(0, 500, 24, "high")

    # CPM12: Negative target combined with valid savings.
    def test_negative_target(self):
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            validate_financial_goal(-5000, 1000, 36, "medium")

    # CPM13: Non-numeric target with valid remaining inputs.
    def test_non_numeric_target(self):
        with self.assertRaisesRegex(ValueError, "must be numeric"):
            validate_financial_goal("5000", 1000, 24, "low")

    # CPM14: Negative savings with a valid long-term goal.
    def test_negative_savings(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            validate_financial_goal(10000, -100, 72, "high")

    # CPM15: Invalid duration with valid financial amounts.
    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, 0, "medium")

    # CPM16: Fractional duration with valid financial amounts.
    def test_fractional_duration(self):
        with self.assertRaisesRegex(ValueError, "whole number"):
            validate_financial_goal(10000, 2000, 12.5, "low")

    # CPM17: Invalid priority with a valid short-term goal.
    def test_invalid_priority(self):
        with self.assertRaisesRegex(ValueError, "Priority must be"):
            validate_financial_goal(5000, 1000, 6, "urgent")

    # CPM18: Multiple invalid inputs must be rejected.
    def test_multiple_invalid_inputs(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(-5000, -1000, 0, "urgent")

if __name__ == "__main__":
    unittest.main()