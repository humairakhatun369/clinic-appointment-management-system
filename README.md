# Clinic Appointment Management System (CAMS)

A full-stack, role-based web application for **Patients**, **Doctors**, and **Clinic Administrators**, developed for **CSE 3206 – Software Engineering Sessional (Lab 6 Capstone)**.

---

## Features
- **Authentication & RBAC:** Patient self-registration, PBKDF2-SHA256 password hashing, JWT Bearer auth, and role-protected endpoints (`patient`, `doctor`, `admin`).
- **Patient Portal:** Dashboard KPIs, doctor search & department/specialty filtering, interactive slot picker, standard & urgent booking, cancellation, appointment history, profile management, and notifications.
- **Doctor Portal:** Availability schedule slot management (`YYYY-MM-DD`, `HH:MM`), patient queue, status lifecycle (`pending -> confirmed -> completed / cancelled`), clinical notes, and notifications.
- **Admin Portal:** Clinic KPI overview, Department CRUD, Doctor onboarding & availability toggle, patient directory, and clinic-wide appointment monitor.
- **Conflict Prevention:** Double-booking and duplicate-booking prevention enforced in `AppointmentBookingFacade` + SQLite partial unique indexes.
- **Self-Directed Tool:** Interactive **Swagger / OpenAPI 3.0** portal at `/apidocs/` backed by `docs/openapi.yaml`.

---

## Architecture & Design Patterns
- **Singleton (Creational):** `DatabaseConnectionManager` (`app/patterns/singleton.py`)
- **Factory Method (Creational):** `NotificationFactory` & `NotificationGateway` (`app/patterns/factory.py`)
- **Strategy (Behavioral):** `AppointmentStrategy` (`StandardConsultationStrategy`, `UrgentConsultationStrategy`) (`app/patterns/strategy.py`)
- **Facade (Structural):** `AppointmentBookingFacade` (`app/patterns/facade.py`)

---

## Quick Start

```bash
# 1. Activate virtual environment (or create one)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python run.py
```

Open in browser:
- **Clinic Web App:** http://127.0.0.1:5000
- **Swagger / OpenAPI 3.0 Docs:** http://127.0.0.1:5000/apidocs/

---

## Demo Login Credentials
| Role | Email | Password |
|---|---|---|
| **Patient** | `ayesha@clinic.com` | `Patient@123` |
| **Patient 2** | `rafiq@clinic.com` | `Patient@123` |
| **Doctor (Cardiology)** | `tariq@clinic.com` | `Doctor@123` |
| **Doctor (Dermatology)** | `nusrat@clinic.com` | `Doctor@123` |
| **Admin** | `admin@clinic.com` | `Admin@123` |

---

## Running Tests & Coverage

```bash
# Unit, mock, and API integration tests with coverage
pytest tests/test_patterns_tdd.py tests/test_services_tdd.py tests/test_api_integration.py --cov=app --cov-report=term-missing -v

# Selenium headless Chrome end-to-end test
pytest tests/test_selenium_e2e.py -v
```

---

## Documentation Index
- [Requirements Specification (SRS)](docs/REQUIREMENTS_SPECIFICATION.md)
- [SDLC Process Model](docs/SDLC_PROCESS_MODEL.md)
- [Database Design & ER Diagram](docs/DATABASE_DESIGN.md)
- [UML Class Diagram](docs/UML_CLASS_DIAGRAM.md)
- [Design Patterns](docs/DESIGN_PATTERNS.md)
- [UI Prototype](docs/UI_PROTOTYPE.md)
- [Testing & Coverage Report](docs/TESTING_AND_COVERAGE_REPORT.md)
- [Selenium Testing Report](docs/SELENIUM_TESTING_REPORT.md)
- [Git Workflow & Conflict Log](docs/GIT_WORKFLOW.md)
- [CI/CD & Swagger/OpenAPI Docs](docs/CICD_AND_SWAGGER_DOCS.md)
- [Learning Log](docs/LEARNING_LOG.md)
- [Reflection Essay (500–700 words)](docs/REFLECTION_ESSAY.md)
- [Complete Project Report](docs/PROJECT_REPORT.md)
- [Bangla Viva & Study Guide](docs/VIVA_PREPARATION_BANGLA.md)
- [Final Completion Report](docs/FINAL_COMPLETION_REPORT.md)
