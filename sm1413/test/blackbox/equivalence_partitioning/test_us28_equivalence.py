"""US28 black-box testing using Equivalence Partitioning."""
import unittest
from sm1413.financial_goals import validate_financial_goal

class TestUS28EquivalencePartitioning(unittest.TestCase):

    # EP01: Valid positive integer target amount.
    def test_valid_integer_target(self):
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["remaining_amount"], 8000)

    # EP02: Valid positive decimal target amount.
    def test_valid_decimal_target(self):
        result = validate_financial_goal(5000.50, 1000, 24, "medium")
        self.assertAlmostEqual(result["remaining_amount"], 4000.50)

    # EP03: Invalid negative target amount.
    def test_negative_target(self):
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            validate_financial_goal(-5000, 1000, 24, "high")

    # EP04: Invalid string target amount.
    def test_string_target(self):
        with self.assertRaisesRegex(ValueError, "must be numeric"):
            validate_financial_goal("10000", 2000, 24, "high")

    # EP05: Invalid null target amount.
    def test_none_target(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(None, 2000, 24, "high")

    # EP06: Invalid Boolean target amount.
    def test_boolean_target(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(True, 2000, 24, "high")

    # EP07: Invalid infinite target amount.
    def test_infinite_target(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(float("inf"), 2000, 24, "high")

    # EP08: Invalid NaN target amount.
    def test_nan_target(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(float("nan"), 2000, 24, "high")

    # EP09: Valid positive savings.
    def test_positive_savings(self):
        result = validate_financial_goal(10000, 3000, 24, "high")
        self.assertEqual(result["remaining_amount"], 7000)

    # EP10: Invalid negative savings.
    def test_negative_savings(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, -500, 24, "high")

    # EP11: Invalid string savings.
    def test_string_savings(self):
        with self.assertRaisesRegex(ValueError, "must be numeric"):
            validate_financial_goal(10000, "2000", 24, "high")

    # EP12: Invalid null savings.
    def test_none_savings(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, None, 24, "high")

    # EP13: Invalid Boolean savings.
    def test_boolean_savings(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, False, 24, "high")

    # EP14: Invalid infinite savings.
    def test_infinite_savings(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, float("inf"), 24, "high")

    # EP15: Invalid NaN savings.
    def test_nan_savings(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, float("nan"), 24, "high")

    # EP16: Valid short-term duration.
    def test_short_term_duration(self):
        result = validate_financial_goal(10000, 2000, 6, "high")
        self.assertEqual(result["classification"], "short-term")

    # EP17: Valid medium-term duration.
    def test_medium_term_duration(self):
        result = validate_financial_goal(10000, 2000, 36, "high")
        self.assertEqual(result["classification"], "medium-term")

    # EP18: Valid long-term duration.
    def test_long_term_duration(self):
        result = validate_financial_goal(10000, 2000, 120, "high")
        self.assertEqual(result["classification"], "long-term")

    # EP19: Invalid decimal duration.
    def test_decimal_duration(self):
        with self.assertRaisesRegex(ValueError, "whole number"):
            validate_financial_goal(10000, 2000, 12.5, "high")

    # EP20: Invalid string duration.
    def test_string_duration(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, "24", "high")

    # EP21: Invalid Boolean duration.
    def test_boolean_duration(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, True, "high")

    # EP22: Invalid negative duration.
    def test_negative_duration(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, -12, "high")

    # EP23: Valid low priority.
    def test_low_priority(self):
        result = validate_financial_goal(10000, 2000, 24, "low")
        self.assertEqual(result["priority"], "low")

    # EP24: Valid medium priority.
    def test_medium_priority(self):
        result = validate_financial_goal(10000, 2000, 24, "medium")
        self.assertEqual(result["priority"], "medium")

    # EP25: Valid high priority.
    def test_high_priority(self):
        result = validate_financial_goal(10000, 2000, 24, "high")
        self.assertEqual(result["priority"], "high")

    # EP26: Invalid unsupported priority.
    def test_invalid_priority(self):
        with self.assertRaisesRegex(ValueError, "Priority must be"):
            validate_financial_goal(10000, 2000, 24, "urgent")

    # EP27: Invalid empty priority.
    def test_empty_priority(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, 24, "")

    # EP28: Invalid null priority.
    def test_none_priority(self):
        with self.assertRaises(ValueError):
            validate_financial_goal(10000, 2000, 24, None)

    # EP29: Goal already achieved.
    def test_achieved_goal(self):
        result = validate_financial_goal(10000, 12000, 24, "high")
        self.assertEqual(result["status"], "achieved")
        self.assertEqual(result["remaining_amount"], 0)

    # EP30: Goal still in progress.
    def test_in_progress_goal(self):
        result = validate_financial_goal(10000, 4000, 24, "high")
        self.assertEqual(result["status"], "in-progress")
        self.assertEqual(result["remaining_amount"], 6000)

if __name__ == "__main__":
    unittest.main()