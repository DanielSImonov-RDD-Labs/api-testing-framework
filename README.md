# Config-Driven API Testing Framework

A lightweight, zero-boilerplate API testing framework where **test cases live in YAML, not code**.  
Add 20 new endpoints to your test suite by editing one file — no Python required.

![GitHub Actions](https://github.com/YOUR_USERNAME/api-testing-framework/actions/workflows/api-tests.yml/badge.svg)

---

## The Problem

Everyone writes `pytest` tests. What's impressive is a **framework you can extend without touching the code**.  
Instead of writing a new test function every time an endpoint is added — you edit a YAML file and run.  
That's the design thinking seniors notice immediately.

---

## Demo

```
$ python run_tests.py --verbose

tests/test_api.py::TestAPI::test_status_code[Get all posts]        PASSED  (312ms)
tests/test_api.py::TestAPI::test_status_code[Get single post]      PASSED  (198ms)
tests/test_api.py::TestAPI::test_status_code[Create a post]        PASSED  (521ms)
tests/test_api.py::TestAPI::test_status_code[Get non-existent post] PASSED (203ms)
tests/test_api.py::TestAPI::test_status_code[Get all users]        PASSED  (289ms)

5 passed in 1.87s
HTML report saved → reports/report.html
```

---

## How It Works

1. **Config** — define endpoints, expected status codes, response schemas, and auth in `config/api_tests.yaml`
2. **Run** — `python run_tests.py` reads the config and executes every test case via pytest
3. **Report** — an HTML report is written to `reports/report.html` with pass/fail per test and response times

---

## Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/api-testing-framework.git
cd api-testing-framework

pip install -r requirements.txt

python run_tests.py
```

Open `reports/report.html` in your browser to view the results.

---

## Adding a New Test

Edit `config/api_tests.yaml` — no Python needed:

```yaml
- name: "Get user profile"
  endpoint: "/users/1"
  method: GET
  expected_status: 200
  max_response_time_ms: 1500
  schema:
    type: object
    required: [id, name, email]
    properties:
      id:    { type: integer }
      name:  { type: string }
      email: { type: string }
```

---

## Configuration

### `config/api_tests.yaml`

| Field | Description |
|-------|-------------|
| `base_url` | Root URL applied to all endpoints |
| `auth.type` | `none` \| `bearer` \| `api_key` |
| `auth.token` | Bearer token value |
| `auth.api_key` | API key value |
| `auth.api_key_header` | Header name for API key (default: `X-API-Key`) |

### Per-test fields

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Unique test name (shown in report) |
| `endpoint` | Yes | Path appended to `base_url` |
| `method` | No | HTTP method (default: `GET`) |
| `headers` | No | Extra request headers |
| `body` | No | JSON request body (for POST/PUT/PATCH) |
| `expected_status` | No | Expected HTTP status code (default: `200`) |
| `max_response_time_ms` | No | Fail if response exceeds this threshold |
| `schema` | No | JSON Schema to validate the response body |

### CLI options

```bash
python run_tests.py --config path/to/config.yaml --report path/to/report.html --verbose
```

---

## Auth Examples

**Bearer Token**
```yaml
auth:
  type: bearer
  token: "eyJhbGciOiJIUzI1..."
```

**API Key**
```yaml
auth:
  type: api_key
  api_key: "my-secret-key"
  api_key_header: "X-API-Key"
```

---

## CI/CD

Every push triggers GitHub Actions, which:
1. Installs dependencies
2. Runs all tests
3. Uploads `report.html` as a downloadable artifact
4. **Fails the pipeline** if any test fails

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| `pytest` | Test runner and parametrization engine |
| `requests` | HTTP client |
| `PyYAML` | Reading the test config |
| `jsonschema` | Validating response bodies against JSON Schema |
| `GitHub Actions` | CI — runs on every push |

---

## Project Structure

```
api-testing-framework/
├── .github/
│   └── workflows/
│       └── api-tests.yml     # CI pipeline
├── config/
│   └── api_tests.yaml        # ← edit this to add tests
├── tests/
│   └── test_api.py           # parametrized pytest tests
├── reporter/
│   └── html_reporter.py      # HTML report generator
├── conftest.py               # pytest fixtures & config loading
├── run_tests.py              # CLI entry point
└── requirements.txt
```
