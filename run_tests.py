#!/usr/bin/env python3
"""Test runner for courseware deliverables.

Run all tests:
    python run_tests.py

Run specific level:
    python run_tests.py --level 1
    python run_tests.py --level 2
    python run_tests.py --level 3

Generate HTML report:
    python run_tests.py --html

Run with verbose output:
    python run_tests.py -v

Quick smoke test (SWML generation only):
    python run_tests.py --smoke
"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Run courseware deliverables tests"
    )
    parser.add_argument(
        "--level", "-l",
        type=int,
        choices=[1, 2, 3],
        help="Run tests for specific level only"
    )
    parser.add_argument(
        "--html",
        action="store_true",
        help="Generate HTML test report"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run smoke tests only (SWML generation)"
    )
    parser.add_argument(
        "-k",
        type=str,
        help="Only run tests matching the given expression"
    )
    parser.add_argument(
        "-x", "--exitfirst",
        action="store_true",
        help="Exit on first failure"
    )

    args = parser.parse_args()

    # Build pytest command
    cmd = ["pytest"]

    # Add test path based on level
    if args.level:
        cmd.append(f"tests/test_level{args.level}.py")
    else:
        cmd.append("tests/")

    # Add options
    if args.verbose:
        cmd.append("-v")

    if args.html:
        cmd.extend(["--html=test_report.html", "--self-contained-html"])

    if args.smoke:
        cmd.extend(["-k", "swml"])

    if args.k:
        cmd.extend(["-k", args.k])

    if args.exitfirst:
        cmd.append("-x")

    # Run from the correct directory
    project_dir = Path(__file__).parent

    print(f"Running: {' '.join(cmd)}")
    print(f"Working directory: {project_dir}")
    print("-" * 60)

    result = subprocess.run(cmd, cwd=project_dir)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
