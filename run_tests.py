"""
Convenience CLI wrapper around pytest.

Usage:
    python run_tests.py
    python run_tests.py --config config/api_tests.yaml --report reports/report.html
"""
import argparse
import sys
import pytest


def main():
    parser = argparse.ArgumentParser(description="Config-driven API test runner")
    parser.add_argument(
        "--config",
        default="config/api_tests.yaml",
        help="Path to the YAML test config (default: config/api_tests.yaml)",
    )
    parser.add_argument(
        "--report",
        default="reports/report.html",
        help="Output path for the HTML report (default: reports/report.html)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose pytest output",
    )
    args = parser.parse_args()

    pytest_args = [
        "tests/",
        f"--config={args.config}",
        f"--report={args.report}",
        "-v" if args.verbose else "-q",
        "--tb=short",
    ]

    exit_code = pytest.main(pytest_args)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
