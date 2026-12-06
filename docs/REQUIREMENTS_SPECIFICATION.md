# Software Requirements Specification (SRS)
## Clinic Appointment Management System (CAMS)

**Course:** CSE 3206 – Software Engineering Sessional (RUET)  
**Project Type:** Capstone Project (Lab 6)  
**Version:** 1.0  

---

## 1. Project Overview
The **Clinic Appointment Management System (CAMS)** is a web-based healthcare scheduling and clinic administration platform designed to streamline interactions between **Patients**, **Doctors**, and **Clinic Administrators**. It replaces manual paper/phone booking with an intuitive, role-based portal supporting real-time doctor availability, conflict-free appointment booking, status tracking, clinical notes, notifications, and administrative oversight.

---

## 2. Problem Statement
Traditional outpatient clinics often rely on phone calls, physical registers, or uncoordinated spreadsheets to manage doctor schedules and patient visits. This leads to:
- **Double bookings** when two patients request the same doctor and time slot simultaneously.
- **Duplicate bookings** when a patient books the same doctor/slot twice.
- **Poor visibility** of doctor availability, specializations, and department schedules.
- **Missed updates** when appointments are confirmed, completed, or cancelled.
- **Lack of centralized metrics** for clinic administrators to manage doctors and departments.

---

## 3. Stakeholder Identification
| Stakeholder | Role & Interest |
|---|---|
| **Patient** | Searches doctors, views open time slots, books/cancels appointments, views history, manages profile, receives notifications. |
| **Doctor** | Configures availability slots, views daily/upcoming patient queue, confirms/completes/cancels appointments, adds consultation notes. |
| **Admin** | Manages departments and doctor accounts, monitors clinic-wide appointments and KPIs, overrides statuses when required. |
| **Developer / QA Team** | Designs, implements, tests (TDD, Mocks, Selenium), documents (OpenAPI/Swagger), and maintains CI/CD pipelines. |

---

## 4. Project Scope
**In Scope:**
- Role-based JWT authentication (`patient`, `doctor`, `admin`) and patient self-registration.
- Department and doctor management (CRUD, active/inactive status, consultation fees, bio).
- Doctor search and multi-criteria filtering (by keyword/name, department, specialization).
- Doctor availability schedule management (date-specific/recurring time slots).
- Conflict-free appointment booking, cancellation, and status lifecycle (`pending`, `confirmed`, `completed`, `cancelled`).
- Duplicate & double-booking prevention at both application service and database constraint levels.
- Patient, Doctor, and Admin role-specific dashboards and appointment history.
- Automated in-app notifications (with extensible email/SMS gateway abstraction).
- Interactive REST API documentation via Swagger/OpenAPI (`/apidocs`).

**Out of Scope:**
- Online payment processing / insurance claims (consultation fees are displayed for transparency only).
- Telemedicine video calling or electronic prescription PDF generation.

---

## 5. Functional Requirements
| ID | Requirement | Role |
|---|---|---|
| **FR-01** | The system shall allow new patients to register with full name, unique email, phone, and password, and authenticate using email/password to receive a JWT access token. | Patient / All |
| **FR-02** | The system shall enforce Role-Based Access Control (RBAC) restricting endpoints and UI views to `patient`, `doctor`, or `admin`. | All |
| **FR-03** | Patients shall be able to view and update their profile details (name, phone, date of birth, address, blood group). | Patient |
| **FR-04** | Admins shall be able to create, view, update, and delete/deactivate clinic departments and doctor profiles. | Admin |
| **FR-05** | Patients and guests shall be able to search and filter active doctors by name, specialization, and department. | Patient |
| **FR-06** | Doctors shall be able to create, toggle availability, and remove appointment time slots for specific dates. | Doctor |
| **FR-07** | Patients shall be able to book an available time slot with a doctor by specifying appointment type (`standard` or `urgent`) and reason for visit. | Patient |
| **FR-08** | The system shall prevent **double booking** (same doctor, date, and start time already taken by an active appointment) and **duplicate booking** (same patient booking the same doctor on the same date/slot or overlapping active slot). | System |
| **FR-09** | Patients shall be able to cancel their own `pending` or `confirmed` appointments, automatically freeing the slot and notifying the doctor. | Patient |
| **FR-10** | Doctors shall be able to confirm `pending` appointments, mark `confirmed` appointments as `completed` (with clinical notes), or cancel appointments. | Doctor |
| **FR-11** | Each role shall have a dedicated dashboard showing relevant KPIs, upcoming schedules, and searchable appointment history. | All |
| **FR-12** | The system shall generate notifications upon booking, confirmation, completion, and cancellation, and allow users to view and mark notifications as read. | All |
| **FR-13** | The system shall expose a live OpenAPI 3.0 / Swagger UI documentation portal (`/apidocs`) describing all endpoints, schemas, and authentication. | Developer / Admin |

---

## 6. Non-Functional Requirements
| ID | Category | Requirement |
|---|---|---|
| **NFR-01** | **Security** | Passwords must be salted and hashed using PBKDF2-SHA256; protected API endpoints must verify signed JWT tokens and user roles. |
| **NFR-02** | **Reliability & Integrity** | Database foreign keys (`PRAGMA foreign_keys = ON`) and transactional conflict checks must prevent orphaned records and race-condition double bookings. |
| **NFR-03** | **Performance** | Standard API read/write requests (excluding cold startup) shall respond within 300 ms under normal local load; UI pages shall load within 2 seconds. |
| **NFR-04** | **Usability** | The web interface must be responsive across desktop and mobile viewports with clear validation errors, loading indicators, and success/error toast feedback. |
| **NFR-05** | **Maintainability & Extensibility** | Codebase must follow layered OOP architecture with clear separation of routes, services, repositories, and design patterns (Singleton, Factory, Strategy, Facade). |
| **NFR-06** | **Testability** | Business logic must support isolated unit testing using mocked repositories/notification gateways, targeting >= 80% code coverage alongside automated Selenium E2E tests. |
| **NFR-07** | **Portability** | Application must run smoothly on Windows/Linux with Python 3.10+ and SQLite without external database server dependencies. |

---

## 7. User Stories
1. **US-01 (Registration & Auth):** *As a patient*, I want to register and log into my account securely so that my personal medical appointments remain private.
2. **US-02 (Doctor Search):** *As a patient*, I want to filter doctors by department and specialty so that I can quickly find the right specialist for my symptoms.
3. **US-03 (Slot Discovery & Booking):** *As a patient*, I want to see a doctor's real-time open slots and book one so that I know my exact visit time without calling the clinic.
4. **US-04 (Conflict Protection):** *As a patient*, I want the system to block duplicate or already-taken slots with a clear message so that two patients never get scheduled at the exact same time.
5. **US-05 (Cancellation & History):** *As a patient*, I want to cancel an upcoming appointment and view my past appointment history so that I can manage my schedule easily.
6. **US-06 (Profile & Notifications):** *As a patient*, I want to update my contact info/blood group and see booking status notifications so that my clinic profile is accurate and I stay informed.
7. **US-07 (Availability Management):** *As a doctor*, I want to add and manage my daily consultation time slots so that patients only book when I am available.
8. **US-08 (Appointment Lifecycle):** *As a doctor*, I want to confirm pending bookings, add consultation notes, and mark visits as completed so that my daily queue stays organized.
9. **US-09 (Department & Doctor Admin):** *As an admin*, I want to create departments and onboard doctors with consultation fees so that the clinic directory stays up to date.
10. **US-10 (Clinic Monitoring):** *As an admin*, I want a dashboard showing total patients, doctors, departments, and appointment status counts so that I can monitor clinic operations.

---

## 8. Use Cases & Use Case Diagram

### Use Case Diagram
```mermaid
flowchart LR
    Patient([Patient])
    Doctor([Doctor])
    Admin([Admin])

    subgraph CAMS ["Clinic Appointment Management System"]
        UC1["Register & Login (JWT)"]
        UC2["Manage Patient Profile"]
        UC3["Search & Filter Doctors"]
        UC4["Book Appointment (Conflict Guard)"]
        UC5["Cancel Appointment"]
        UC6["View Appointment History"]
        UC7["View & Read Notifications"]
        UC8["Manage Availability Slots"]
        UC9["Confirm / Complete / Cancel Visit"]
        UC10["Manage Departments & Doctors"]
        UC11["Monitor Clinic Dashboard"]
    end

    Patient --> UC1
    Patient --> UC2
    Patient --> UC3
    Patient --> UC4
    Patient --> UC5
    Patient --> UC6
    Patient --> UC7

    Doctor --> UC1
    Doctor --> UC6
    Doctor --> UC7
    Doctor --> UC8
    Doctor --> UC9

    Admin --> UC1
    Admin --> UC10
    Admin --> UC11
    Admin --> UC7
```

### Detailed Key Use Cases
#### UC-04: Book Appointment
- **Primary Actor:** Patient
- **Preconditions:** Patient is logged in; Doctor exists and is active; Target slot exists and is available.
- **Main Flow:**
  1. Patient searches for a doctor and selects an open date/slot.
  2. Patient chooses appointment type (`standard` or `urgent`) and enters reason for visit.
  3. System validates strategy rules, checks for double booking (same doctor + slot) and duplicate booking (same patient + doctor + slot/date).
  4. System marks slot as booked, creates appointment record (`pending`), computes fee via Strategy, and dispatches notification via Factory.
  5. System returns `201 Created` with booking summary.
- **Alternative / Exception Flow:**
  - If slot is already booked or patient already has an active booking for that slot/doctor/date, system rejects with `409 Conflict` and descriptive error message.

#### UC-09: Manage Appointment Status (Doctor)
- **Primary Actor:** Doctor
- **Preconditions:** Doctor is logged in and owns the target appointment.
- **Main Flow:**
  1. Doctor views upcoming appointments in Doctor Dashboard.
  2. Doctor clicks **Confirm**, **Complete** (with optional notes), or **Cancel**.
  3. System validates state transition (`pending -> confirmed/cancelled`, `confirmed -> completed/cancelled`).
  4. If cancelled, slot is freed for re-booking; patient receives notification.

---

## 9. Assumptions and Constraints
- **Assumptions:** Users have modern web browsers (Chrome/Edge/Firefox) with JavaScript enabled; clinic operates on local or single-server timezones (`YYYY-MM-DD`, `HH:MM`).
- **Constraints:** Uses embedded SQLite for zero-configuration portability; external email/SMS gateways are abstracted behind a sender interface and mocked during automated tests.
