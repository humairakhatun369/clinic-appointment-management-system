# Database Design & Entity-Relationship Diagram

## 1. Relational Database Choice
The system uses **SQLite 3** managed via a thread-safe **DatabaseConnectionManager (Singleton)** with `PRAGMA foreign_keys = ON` enforced on every connection. SQLite provides ACID transactions, unique constraints for double-booking protection, zero external server setup, and seamless in-memory/temp-file isolation for TDD tests.

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| PATIENTS : "has profile"
    USERS ||--o| DOCTORS : "has profile"
    DEPARTMENTS ||--o{ DOCTORS : "employs"
    DOCTORS ||--o{ DOCTOR_SCHEDULES : "defines"
    PATIENTS ||--o{ APPOINTMENTS : "books"
    DOCTORS ||--o{ APPOINTMENTS : "attends"
    DOCTOR_SCHEDULES ||--o| APPOINTMENTS : "allocated to"
    USERS ||--o{ NOTIFICATIONS : "receives"

    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        string role
        string phone
        int is_active
        string created_at
    }

    PATIENTS {
        int id PK
        int user_id FK
        string date_of_birth
        string gender
        string blood_group
        string address
        string emergency_contact
    }

    DEPARTMENTS {
        int id PK
        string name UK
        string description
        string created_at
    }

    DOCTORS {
        int id PK
        int user_id FK
        int department_id FK
        string specialization
        string qualification
        int experience_years
        float consultation_fee
        string bio
        int is_available
    }

    DOCTOR_SCHEDULES {
        int id PK
        int doctor_id FK
        string slot_date
        string start_time
        string end_time
        int is_booked
        int is_active
    }

    APPOINTMENTS {
        int id PK
        int patient_id FK
        int doctor_id FK
        int schedule_id FK
        string appointment_date
        string start_time
        string end_time
        string appointment_type
        float fee_amount
        string status
        string reason
        string notes
        string created_at
        string updated_at
    }

    NOTIFICATIONS {
        int id PK
        int user_id FK
        string title
        string message
        string notification_type
        int is_read
        string created_at
    }
```

---

## 3. Data Integrity & Double/Duplicate Booking Protection
1. **Slot-Level Uniqueness:** Each `doctor_schedules` row has `UNIQUE(doctor_id, slot_date, start_time)` so a doctor cannot create overlapping duplicate slot definitions.
2. **Active Appointment Guard:** Before inserting an appointment inside a transaction, the backend checks:
   - **Double Booking:** Does any non-cancelled (`status != 'cancelled'`) appointment exist for the same `schedule_id` OR same `(doctor_id, appointment_date, start_time)`?
   - **Duplicate Booking:** Does the same `patient_id` already have a non-cancelled appointment with the same `(doctor_id, appointment_date, start_time)` or on the same `schedule_id` (or overlapping time slot on the same date/time)?
3. **Database Partial Unique Indexes:**
   - `CREATE UNIQUE INDEX idx_unique_active_doctor_slot ON appointments(doctor_id, appointment_date, start_time) WHERE status != 'cancelled';`
   - `CREATE UNIQUE INDEX idx_unique_active_patient_slot ON appointments(patient_id, appointment_date, start_time) WHERE status != 'cancelled';`
   This guarantees database-level protection even under concurrent requests!
