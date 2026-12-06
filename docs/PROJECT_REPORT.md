# CSE 3206 Capstone Project Report
## Clinic Appointment Management System (CAMS)

**Course:** CSE 3206 â€“ Software Engineering Sessional (RUET)  
**Project Title:** Clinic Appointment Management System (CAMS)  
**Repository:** Local Git Repository (`main_project/`) ready for GitHub remote push  

---

## 1. Executive Summary
The **Clinic Appointment Management System (CAMS)** is a full-stack web application built with **Python 3.14, Flask 3.1, SQLite 3, JWT authentication, and responsive HTML5/CSS3/Vanilla ES6 JavaScript**, supporting **Patient**, **Doctor**, and **Admin** roles across 12 integrated modules. Beyond core sessional practicesâ€”SRS analysis, Agile Scrum, four Gang of Four design patterns, TDD with mocks, Selenium E2E testing, Git branching/PRs/conflict resolution, and GitHub Actions CIâ€”the project implements **Swagger / OpenAPI 3.0** as a self-directed engineering tool.

---

## 2. Implemented Core Features
1. **Authentication & RBAC:** Patient self-registration, PBKDF2-SHA256 password hashing, JWT Bearer login, and `@require_auth` / `@require_role` route guards (`app/services/auth_service.py`).
2. **Patient Profile Management:** View and update name, phone, DOB, gender, blood group, address, and emergency contact.
3. **Doctor & Department Management (Admin):** Create, update, delete departments; onboard doctors with fees/qualifications; toggle doctor availability.
4. **Doctor Search & Filtering:** Filter active doctors by name/keyword, department, and specialization.
5. **Doctor Availability & Schedule Management:** Doctors create validated `YYYY-MM-DD` / `HH:MM` slots (`end_time > start_time`) and delete unbooked slots.
6. **Appointment Booking & Cancellation:** Interactive modal slot selector, `standard` vs `urgent` fee calculation, and safe cancellation releasing slots.
7. **Duplicate & Double Booking Prevention:** Enforced both in `AppointmentBookingFacade` + `AppointmentRepository` and via SQLite partial unique indexes (`idx_unique_active_doctor_slot`, `idx_unique_active_patient_slot`).
8. **Appointment Status Lifecycle:** Validated state transitions (`pending -> confirmed -> completed` or `cancelled`) with clinical notes.
9. **Role-Specific Dashboards:** Dedicated Patient, Doctor, and Admin KPI dashboards.
10. **Appointment History:** Filterable booking history across roles.
11. **Notifications:** Factory-created notifications persisted in SQLite and dispatched via mocked/pluggable `NotificationGateway`.
12. **Swagger / OpenAPI 3.0:** Machine-readable `docs/openapi.yaml` served at `/api/openapi.json` and interactive Swagger UI at `/apidocs/`.

---

## 3. Summary of Artifacts & Reports
- **Requirements & Process Model:** [REQUIREMENTS_SPECIFICATION.md](REQUIREMENTS_SPECIFICATION.md), [SDLC_PROCESS_MODEL.md](SDLC_PROCESS_MODEL.md)
- **Architecture, ER & UML:** [DATABASE_DESIGN.md](DATABASE_DESIGN.md), [UML_CLASS_DIAGRAM.md](UML_CLASS_DIAGRAM.md), [UI_PROTOTYPE.md](UI_PROTOTYPE.md)
- **Design Patterns:** [DESIGN_PATTERNS.md](DESIGN_PATTERNS.md) (Singleton, Factory Method, Strategy, Facade)
- **Testing & Selenium:** [TESTING_AND_COVERAGE_REPORT.md](TESTING_AND_COVERAGE_REPORT.md) (11 tests passing, 92% coverage), [SELENIUM_TESTING_REPORT.md](SELENIUM_TESTING_REPORT.md) (Headless Chrome E2E passing)
- **Git & CI/CD + Swagger:** [GIT_WORKFLOW.md](GIT_WORKFLOW.md), [CICD_AND_SWAGGER_DOCS.md](CICD_AND_SWAGGER_DOCS.md)
- **Reflection & Learning Log:** [LEARNING_LOG.md](LEARNING_LOG.md), [REFLECTION_ESSAY.md](REFLECTION_ESSAY.md)

---

## 4. Disclosure of AI / External Tool Usage (Lab 6 Policy)
Per the CSE 3206 Lab 6 policy: AI-assisted engineering support was used during architecture planning, boilerplate scaffolding, test generation, and documentation structuring. All code, design patterns, test assertions, Git branches, merge conflict resolution, and Swagger/OpenAPI specifications were verified locally via `pytest`, coverage measurement, Selenium WebDriver execution, and live server inspection, and a complete Bangla study & viva guide ([VIVA_PREPARATION_BANGLA.md](VIVA_PREPARATION_BANGLA.md)) was prepared to ensure full comprehension of every module.

