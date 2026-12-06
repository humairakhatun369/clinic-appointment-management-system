# Git Workflow, Pull Requests & Merge Conflict Resolution

## 1. Branch Naming Convention
- `main`: Always deployable, protected integration branch.
- `feature/<module-or-scope>`: Feature branches created from `main` for isolated development and merged via `--no-ff` Pull Request merges.

---

## 2. Feature Branches & Pull Request Review Log
| PR # | Branch | Review Outcome | Details |
|---|---|---|---|
| **PR #1** | `feature/requirements-and-design` | **Accepted** | Added SRS, SDLC justification, ER schema, UML class diagram, and UI prototype. |
| **PR #2** | `feature/core-patterns-and-db` | **Accepted** | Implemented Singleton, Strategy, Factory Method, Facade, SQLite schema, and initial TDD pattern tests. |
| **PR #3** | `feature/repositories-and-services` | **Rejected / Revised -> Accepted** | Initial commit (`aa4fd0a`) lacked validation for `YYYY-MM-DD` date format and `end_time > start_time` in `ClinicService.create_slot_for_doctor_user`. Review flagged invalid slot risks; revised in commit `5aa0e62` with TDD test + `datetime.strptime` validation, then merged (`92a723b`). |
| **PR #4** | `feature/api-routes` | **Accepted** | Added Flask app factory (`app/__init__.py`), REST blueprints, and `run.py`. |
| **PR #5** | `feature/health-cors-headers` | **Accepted** | Added CORS response headers and `"database": "sqlite3"` metadata to `/api/health`. |
| **PR #6** | `feature/swagger-openapi` | **Merged after Conflict Resolution** | Integrated OpenAPI 3.0 YAML + `/apidocs` Swagger UI. Triggered a genuine merge conflict with PR #5 in `app/__init__.py`. |
| **PR #7** | `feature/frontend-ui` | **Accepted** | Implemented responsive Patient, Doctor, and Admin portals in `frontend/`. |
| **PR #8** | `feature/testing-and-ci` | **Accepted** | Refactored DB connection cleanup, added API integration tests (92% coverage), Selenium E2E, and GitHub Actions CI. |

*(Note: PR #1–#8 were executed and merged locally using `--no-ff` merge commits; once pushed to GitHub, the commit graph and branch history preserve all merges and conflict resolution.)*

---

## 3. Actual Merge Conflict & Resolution (PR #6)
**Scenario:** `feature/swagger-openapi` was branched from `main` (`3f91dcf`) before `feature/health-cors-headers` (`48cb6d8`) was merged into `main` (`78864f6`). Both branches edited the `/api/health` dictionary in `app/__init__.py`.

**Observed Git Output:**
```text
Auto-merging app/__init__.py
CONFLICT (content): Merge conflict in app/__init__.py
Automatic merge failed; fix conflicts and then commit the result.
```

**Conflict Markers in `app/__init__.py`:**
```python
    @app.get("/api/health")
    def health_check():
        return jsonify({
            "status": "ok",
            "service": AppConfig.APP_TITLE,
            "version": AppConfig.APP_VERSION,
<<<<<<< HEAD
            "database": "sqlite3",
=======
            "swagger_docs": "/apidocs",
>>>>>>> feature/swagger-openapi
        }), 200
```

**Resolution Steps:**
1. Inspected both sides in `app/__init__.py`—both `"database": "sqlite3"` and `"swagger_docs": "/apidocs"` were needed alongside `docs_bp` and `add_cors_headers`.
2. Removed conflict markers and kept both fields in `/api/health`.
3. Staged `app/__init__.py` (`git add app/__init__.py`) and completed the merge commit (`e365a13`).

---

## 4. Actual Repository Commit Graph
```text
*   dd9093f Merge pull request #8 from feature/testing-and-ci
|\
| * f77e0dc test(e2e,ci): add API integration tests (92% cov), Selenium E2E, and GitHub Actions CI
|/
*   57bcef6 Merge pull request #7 from feature/frontend-ui
|\
| * 32e8983 feat(frontend): implement responsive Patient, Doctor, and Admin portals
|/
*   e365a13 Merge pull request #6 from feature/swagger-openapi (resolve health endpoint conflict)
|\
| * 04dedc9 feat(swagger): integrate OpenAPI 3.0 spec and Swagger UI portal
* |   78864f6 Merge pull request #5 from feature/health-cors-headers
|\ \
| |/
|/|
| * 48cb6d8 feat(api): add CORS headers and sqlite health metadata
|/
*   3f91dcf Merge pull request #4 from feature/api-routes
|\
| * 43640be feat(api): wire Flask app factory and REST API blueprints
|/
*   92a723b Merge pull request #3 (revised) from feature/repositories-and-services
|\
| * 5aa0e62 fix(clinic-service): enforce slot YYYY-MM-DD and end_time > start_time validation after review
| * aa4fd0a feat(services): add repositories and auth/clinic/notification services
|/
*   27c8189 Merge pull request #2 from feature/core-patterns-and-db
|\
| * 50802b4 feat(patterns): implement Singleton, Strategy, Factory, Facade, schema, and TDD pattern tests
|/
*   7e73fff Merge pull request #1 from feature/requirements-and-design
|\
| * 0beee40 docs: add SRS, SDLC justification, ER schema, UML diagram, and UI prototype
|/
* 64ed56d chore: initialize Clinic Appointment Management System repository
```
