"""US28: Reproducible random testing of financial goal validation."""
import random
import unittest

from sm1413.financial_goals import validate_financial_goal

class TestUS28Random(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(28)

    def test_random_valid_goals(self):
        """Generate 500 valid financial goal combinations."""

        for case in range(500):

            target = self.rng.randint(1, 1000000)
            savings = self.rng.randint(0, 1500000)
            duration = self.rng.randint(1, 360)
            priority = self.rng.choice(
                ["low", "medium", "high"]
            )

            with self.subTest(
                case=case,
                target=target,
                savings=savings,
                duration=duration,
                priority=priority
            ):

                result = validate_financial_goal(
                    target, savings, duration, priority
                )

                # Verify input preservation.
                self.assertEqual(result["target_amount"], target)
                self.assertEqual(result["current_savings"], savings)
                self.assertEqual(result["duration_months"], duration)
                self.assertEqual(result["priority"], priority)

                # Verify financial invariants.
                self.assertGreaterEqual(
                    result["remaining_amount"], 0
                )

                self.assertEqual(
                    result["remaining_amount"],
                    max(0, target - savings)
                )

                # Verify goal classification.
                classifications = {
                    "short-term": range(1, 13),
                    "medium-term": range(13, 61),
                    "long-term": range(61, 361)
                }

                self.assertIn(
                    result["classification"],
                    classifications
                )

                self.assertIn(
                    duration,
                    classifications[result["classification"]]
                )

                # Verify completion status.
                self.assertEqual(
                    result["status"] == "achieved",
                    savings >= target
                )

                self.assertIn(
                    result["status"],
                    ["achieved", "in-progress"]
                )

    def test_random_invalid_goals(self):
        """Generate 500 invalid financial goal combinations."""

        for case in range(500):

            target = self.rng.randint(1, 1000000)
            savings = self.rng.randint(0, 1000000)
            duration = self.rng.randint(1, 360)
            priority = self.rng.choice(
                ["low", "medium", "high"]
            )

            invalid_field = self.rng.choice(
                ["target", "savings", "duration", "priority"]
            )

            if invalid_field == "target":
                target = self.rng.choice(
                    [0, -100, "invalid", None,
                     float("inf"), float("nan")]
                )
                expected_error = "Target amount"

            elif invalid_field == "savings":
                savings = self.rng.choice(
                    [-1, -500, "invalid", None,
                     float("inf"), float("nan")]
                )
                expected_error = "Current savings"

            elif invalid_field == "duration":
                duration = self.rng.choice(
                    [0, -1, 2.5, "12", None, True]
                )
                expected_error = "Duration"

            else:
                priority = self.rng.choice(
                    ["urgent", "HIGH", "", None, 123]
                )
                expected_error = "Priority"

            with self.subTest(
                case=case,
                invalid_field=invalid_field
            ):
                with self.assertRaisesRegex(
                    ValueError, expected_error
                ):
                    validate_financial_goal(
                        target, savings, duration, priority
                    )

if __name__ == "__main__":
    unittest.main()