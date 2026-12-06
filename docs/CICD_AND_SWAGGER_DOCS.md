# CI/CD Pipeline & Self-Directed Tool: Swagger / OpenAPI 3.0

## 1. Self-Directed New Tool: Swagger / OpenAPI 3.0

### Why Swagger / OpenAPI 3.0 Was Chosen
In CSE 3206 labs, we practiced Git, process models, design patterns, and unit testing, but API contract documentation was not covered. In a multi-role REST application (Patient, Doctor, Admin), frontend developers and QA engineers need a live, machine-readable API contract rather than guessing request fields or JWT headers.

### Comparison with Alternatives
| Aspect | **Swagger / OpenAPI 3.0 (Selected)** | **Manual Markdown API Docs (Rejected)** | **Postman Shared Collection (Rejected)** |
|---|---|---|---|
| **Standardization** | Industry-standard YAML/JSON schema (`openapi: 3.0.3`) | Ad-hoc prose; easily drifts from code | Proprietary JSON format tied to Postman client |
| **Interactive Testing** | Built-in browser **Try it out** at `/apidocs` with JWT Bearer Authorize | Static text only — cannot execute requests | Requires desktop app/account login |
| **CI Validation** | Automated YAML parsing & path verification in GitHub Actions | Cannot be validated automatically | Requires Newman CLI setup |

### Real Implementation in This Project
1. **Contract Specification:** [`docs/openapi.yaml`](../docs/openapi.yaml) defines all 24 API path entries, `BearerAuth` JWT security scheme, and reusable request/error schemas (`RegisterRequest`, `BookAppointmentRequest`, `StatusUpdateRequest`, `ErrorResponse`, etc.).
2. **Backend Serving:** [`app/routes/docs_routes.py`](../app/routes/docs_routes.py) parses `docs/openapi.yaml` with `PyYAML`, serves raw JSON at `GET /api/openapi.json`, and mounts interactive Swagger UI 5 at `GET /apidocs/`.
3. **Verification:** Covered by `test_health_and_swagger_endpoints` in `tests/test_api_integration.py`, Selenium UI test, and GitHub Actions YAML validation step.

---

## 2. CI/CD Documentation (GitHub Actions)
- **Workflow File:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)
- **Triggers:** Every `push` to `main` or `feature/**`, and every `pull_request` targeting `main`.
- **Pipeline Jobs (`test-and-coverage` on `ubuntu-latest`):**
  1. Checks out repository (`actions/checkout@v4`).
  2. Sets up Python 3.12 (`actions/setup-python@v5`).
  3. Installs `requirements.txt`.
  4. Executes `pytest` across unit, mock, and API integration tests with `--cov=app --cov-fail-under=80`.
  5. Validates `docs/openapi.yaml` syntax and path count with `PyYAML`.
