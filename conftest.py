"""
conftest.py — pytest session setup and shared fixtures.
"""
import os
import pytest
import yaml

from reporter import html_reporter

DEFAULT_CONFIG = os.path.join(os.path.dirname(__file__), "config", "api_tests.yaml")


def pytest_addoption(parser):
    parser.addoption(
        "--config",
        action="store",
        default=DEFAULT_CONFIG,
        help="Path to the YAML test config file",
    )
    parser.addoption(
        "--report",
        action="store",
        default="reports/report.html",
        help="Output path for the HTML report",
    )


def pytest_configure(config):
    config_path = config.getoption("--config", default=DEFAULT_CONFIG)
    with open(config_path, "r", encoding="utf-8") as f:
        config._api_config = yaml.safe_load(f)
    config._api_config_path = config_path
    config._results_collector = []   # store here so sessionfinish can always reach it


@pytest.fixture(scope="session")
def api_config(pytestconfig):
    return pytestconfig._api_config


@pytest.fixture(scope="session")
def results_collector(pytestconfig):
    """Collects results from every test; backed by the config object so it
    survives into pytest_sessionfinish."""
    return pytestconfig._results_collector


def pytest_sessionfinish(session, exitstatus):
    """After all tests finish, write the HTML report."""
    collector = getattr(session.config, "_results_collector", None)
    if not collector:
        return

    report_path = session.config.getoption("--report", default="reports/report.html")
    config_path = getattr(session.config, "_api_config_path", "api_tests.yaml")

    out = html_reporter.generate(collector, config_file=config_path, output_path=report_path)
    print(f"\n\nHTML report saved → {out}\n")
