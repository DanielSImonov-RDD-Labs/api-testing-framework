"""
Parametrized pytest tests — each test case comes from the YAML config.
Fixtures are defined in conftest.py.
"""
import pytest
import requests
import time
import jsonschema


def _build_headers(test_cfg: dict, auth_cfg: dict) -> dict:
    headers = dict(test_cfg.get("headers", {}))

    auth_type = auth_cfg.get("type", "none").lower()
    if auth_type == "bearer":
        headers["Authorization"] = f"Bearer {auth_cfg['token']}"
    elif auth_type == "api_key":
        header_name = auth_cfg.get("api_key_header", "X-API-Key")
        headers[header_name] = auth_cfg["api_key"]

    return headers


def _make_request(base_url: str, test_cfg: dict, auth_cfg: dict):
    url = base_url.rstrip("/") + test_cfg["endpoint"]
    method = test_cfg.get("method", "GET").upper()
    headers = _build_headers(test_cfg, auth_cfg)
    body = test_cfg.get("body")

    start = time.monotonic()
    response = requests.request(method, url, headers=headers, json=body, timeout=30)
    elapsed_ms = int((time.monotonic() - start) * 1000)

    return response, elapsed_ms


def pytest_generate_tests(metafunc):
    """Dynamically parametrize test_case with every entry from the YAML config."""
    if "test_case" in metafunc.fixturenames:
        config = metafunc.config._api_config          # set in conftest.py
        tests = config.get("tests", [])
        ids = [t.get("name", f"test_{i}") for i, t in enumerate(tests)]
        metafunc.parametrize("test_case", tests, ids=ids)


class TestAPI:
    def test_status_code(self, test_case, api_config, results_collector):
        base_url = api_config["base_url"]
        auth_cfg = api_config.get("auth", {})

        try:
            response, elapsed_ms = _make_request(base_url, test_case, auth_cfg)
        except requests.RequestException as exc:
            results_collector.append({
                "name": test_case["name"],
                "endpoint": test_case["endpoint"],
                "method": test_case.get("method", "GET"),
                "status_code": "—",
                "response_time_ms": "—",
                "passed": False,
                "error": f"Request failed: {exc}",
            })
            pytest.fail(f"Request failed: {exc}")

        expected_status = test_case.get("expected_status", 200)
        max_ms = test_case.get("max_response_time_ms")
        schema = test_case.get("schema")

        errors = []

        if response.status_code != expected_status:
            errors.append(
                f"Status: expected {expected_status}, got {response.status_code}"
            )

        if max_ms and elapsed_ms > max_ms:
            errors.append(
                f"Response time: {elapsed_ms}ms exceeded limit of {max_ms}ms"
            )

        if schema:
            try:
                jsonschema.validate(instance=response.json(), schema=schema)
            except jsonschema.ValidationError as ve:
                errors.append(f"Schema: {ve.message}")
            except Exception as exc:
                errors.append(f"Schema parse error: {exc}")

        passed = len(errors) == 0
        results_collector.append({
            "name": test_case["name"],
            "endpoint": test_case["endpoint"],
            "method": test_case.get("method", "GET"),
            "status_code": response.status_code,
            "response_time_ms": elapsed_ms,
            "passed": passed,
            "error": "\n".join(errors) if errors else "",
        })

        if not passed:
            pytest.fail("\n".join(errors))
