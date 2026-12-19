"""Test and Coverage Runner for CO7095 Financial Investment Assistant.

Supports running all tests or filtering by member and testing technique,
plus measuring statement and branch coverage via coverage.py.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import unittest

MEMBERS = ("tbs4", "shs16", "sm1413", "krk13")
TECHNIQUES = (
    "blackbox.category_partition",
    "blackbox.boundary_value",
    "blackbox.random_testing",
    "whitebox.statement_coverage",
    "whitebox.branch_coverage",
    "whitebox.path_coverage",
    "whitebox.symbolic_execution",
    "whitebox.concolic_testing",
)


def run_unittest_for_path(start_dir: str, verbosity: int = 2) -> unittest.TestResult:
    """Discover and execute unittest tests inside start_dir."""
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=start_dir, pattern="test_*.py", top_level_dir=".")
    runner = unittest.TextTestRunner(verbosity=verbosity)
    return runner.run(suite)


def main() -> int:
    parser = argparse.ArgumentParser(description="CO7095 Test & Coverage Runner")
    parser.add_argument("--member", choices=MEMBERS, help="Run tests for a specific member")
    parser.add_argument("--technique", choices=TECHNIQUES, help="Run tests for a specific technique")
    parser.add_argument("--coverage", action="store_true", help="Measure statement & branch coverage")
    args = parser.parse_args()

    selected_members = [args.member] if args.member else list(MEMBERS)
    selected_techniques = [args.technique] if args.technique else list(TECHNIQUES)

    if args.coverage:
        targets = [f"{m}/test/{t.replace('.', '/')}" for m in selected_members for t in selected_techniques]
        cmd = [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--branch",
            "--source=investment_assistant",
            "-m",
            "unittest",
            "discover",
            "-s",
            targets[0] if len(targets) == 1 else ".",
            "-p",
            "test_*.py",
        ]
        if len(targets) > 1 and (args.member or args.technique):
            # Run targeted packages sequentially with -a (append)
            subprocess.run([sys.executable, "-m", "coverage", "erase"], check=True)
            for target in targets:
                res = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "coverage",
                        "run",
                        "-a",
                        "--branch",
                        "--source=investment_assistant",
                        "-m",
                        "unittest",
                        "discover",
                        "-s",
                        target,
                        "-p",
                        "test_*.py",
                        "-t",
                        ".",
                    ],
                    check=False,
                )
                if res.returncode != 0:
                    return res.returncode
        else:
            res = subprocess.run(cmd, check=False)
            if res.returncode != 0:
                return res.returncode
        rep = subprocess.run([sys.executable, "-m", "coverage", "report", "-m"], check=False)
        return rep.returncode

    overall_success = True
    for m in selected_members:
        for t in selected_techniques:
            path = f"{m}/test/{t.replace('.', '/')}"
            print(f"\n--- Running {m}.test.{t} ---")
            result = run_unittest_for_path(path, verbosity=1)
            if not result.wasSuccessful():
                overall_success = False

    return 0 if overall_success else 1


if __name__ == "__main__":
    raise SystemExit(main())
