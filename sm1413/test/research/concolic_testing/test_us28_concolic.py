"""US28: Model-based concolic testing using Z3.
Combines concrete execution, symbolic path constraints,
branch negation and solver-generated test inputs.
"""
import unittest

from z3 import Int, Solver, Not, sat
from sm1413.financial_goals import validate_financial_goal


T = Int("target")
S = Int("savings")
D = Int("duration")
P = Int("priority")

PRIORITIES = {
    0: "low",
    1: "medium",
    2: "high"
}


def concrete_trace(target, savings, duration, priority):
    """Record symbolic predicates along a concrete path."""

    trace = []

    def decision(condition, predicate):
        trace.append(
            predicate if condition else Not(predicate)
        )
        return condition

    if decision(target <= 0, T <= 0):
        return trace, "invalid-target"

    if decision(savings < 0, S < 0):
        return trace, "invalid-savings"

    if decision(duration <= 0, D <= 0):
        return trace, "invalid-duration"

    if decision(duration <= 12, D <= 12):
        classification = "short-term"

    elif decision(duration <= 60, D <= 60):
        classification = "medium-term"

    else:
        classification = "long-term"

    if decision(savings >= target, S >= T):
        status = "achieved"
    else:
        status = "in-progress"

    return trace, (classification, status)


def generate_alternative(trace, index):
    """Negate one predicate while preserving its prefix."""

    solver = Solver()

    solver.add(T >= -100000)
    solver.add(T <= 100000)

    solver.add(S >= -100000)
    solver.add(S <= 100000)

    solver.add(D >= -120)
    solver.add(D <= 600)

    solver.add(P >= 0, P <= 2)

    # Preserve earlier path decisions.
    solver.add(*trace[:index])

    # Explore the opposite branch.
    solver.add(Not(trace[index]))

    if solver.check() != sat:
        return None

    model = solver.model()

    return (
        model.eval(T, model_completion=True).as_long(),
        model.eval(S, model_completion=True).as_long(),
        model.eval(D, model_completion=True).as_long(),
        model.eval(P, model_completion=True).as_long()
    )


class TestUS28Concolic(unittest.TestCase):

    def test_concolic_path_exploration(self):
        """Explore paths starting from one concrete input."""

        pending = [(10000, 2000, 24, 2)]

        visited_inputs = set()
        visited_paths = set()
        outcomes = set()

        while pending:
            inputs = pending.pop(0)

            if inputs in visited_inputs:
                continue

            visited_inputs.add(inputs)

            target, savings, duration, priority = inputs

            trace, expected = concrete_trace(*inputs)

            path_key = tuple(str(item) for item in trace)

            if path_key in visited_paths:
                continue

            visited_paths.add(path_key)
            outcomes.add(expected)

            with self.subTest(inputs=inputs):

                if isinstance(expected, str):

                    messages = {
                        "invalid-target":
                            "Target amount must be finite and positive",

                        "invalid-savings":
                            "Current savings must be finite and non-negative",

                        "invalid-duration":
                            "Duration"
                    }

                    with self.assertRaisesRegex(
                        ValueError, messages[expected]
                    ):
                        validate_financial_goal(
                            target,
                            savings,
                            duration,
                            PRIORITIES[priority]
                        )

                else:
                    result = validate_financial_goal(
                        target,
                        savings,
                        duration,
                        PRIORITIES[priority]
                    )

                    classification, status = expected

                    self.assertEqual(
                        result["classification"],
                        classification
                    )

                    self.assertEqual(
                        result["status"], status
                    )

                    self.assertEqual(
                        result["remaining_amount"],
                        max(0, target - savings)
                    )

            print(
                f"\nInput: {inputs}"
                f"\nPath: {path_key}"
                f"\nExpected: {expected}"
            )

            # Generate new inputs by negating predicates.
            for index in range(len(trace)):

                alternative = generate_alternative(
                    trace, index
                )

                if (
                    alternative is not None
                    and alternative not in visited_inputs
                ):
                    pending.append(alternative)

        expected_outcomes = {
            "invalid-target",
            "invalid-savings",
            "invalid-duration",
            ("short-term", "achieved"),
            ("short-term", "in-progress"),
            ("medium-term", "achieved"),
            ("medium-term", "in-progress"),
            ("long-term", "achieved"),
            ("long-term", "in-progress")
        }

        self.assertEqual(outcomes, expected_outcomes)
        self.assertEqual(len(visited_paths), 9)

        print("\n" + "=" * 60)
        print("CONCOLIC TESTING SUMMARY")
        print("=" * 60)
        print(f"Explored paths: {len(visited_paths)}")
        print(f"Unique outcomes: {len(outcomes)}")
        print("All modelled paths explored.")
        print("=" * 60)

if __name__ == "__main__":
    unittest.main()