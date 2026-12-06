# Design Pattern Explanations & Justification

The Clinic Appointment Management System implements **four design patterns across all three Gang of Four (GoF) categories** (exceeding the Lab 6 requirement of at least 3 patterns from at least 2 categories).

---

## 1. Singleton Pattern (Creational)
- **Implementation:** `DatabaseConnectionManager` in [`app/patterns/singleton.py`](../app/patterns/singleton.py)
- **Problem Solved:** Multiple repositories (`UserRepository`, `DepartmentRepository`, `DoctorRepository`, `ScheduleRepository`, `AppointmentRepository`, `NotificationRepository`) need consistent access to the same SQLite database file with `PRAGMA foreign_keys = ON` and `sqlite3.Row` factory enabled. Creating ad-hoc `sqlite3.connect()` calls across files risks mismatched database paths, forgotten foreign-key enforcement, and unclosed connections.
- **How It Works:** Uses a class-level `_instance` protected by `threading.Lock` in `get_instance(db_path)` plus a `@contextmanager` `get_connection()` that guarantees connections close cleanly on exit, and `reset_instance()` for isolated test databases.
- **Rejected Alternative:** **Global Module-Level Connection/Variable** — A single global `conn = sqlite3.connect(...)` object is not thread-safe across Flask worker threads, cannot easily swap database paths during automated tests, and risks locking errors in SQLite.

---

## 2. Factory Method Pattern (Creational)
- **Implementation:** `NotificationFactory` and `NotificationMessage` subclasses (`BookingConfirmationNotification`, `CancellationNotification`, `StatusUpdateNotification`, `ReminderNotification`) in [`app/patterns/factory.py`](../app/patterns/factory.py)
- **Problem Solved:** Different clinic events (`booking_confirmed`, `doctor_new_booking`, `appointment_cancelled`, `status_updated`, `reminder`) require distinct titles, message formatting, and notification categories. Embedding formatting rules directly inside `AppointmentBookingFacade` or route handlers couples business logic to notification presentation.
- **How It Works:** `NotificationFactory.create_notification(event_type, user_id, context)` encapsulates product instantiation and returns a typed `NotificationMessage` dataclass, which `NotificationService` saves to SQLite and dispatches via the abstract `NotificationGateway`.
- **Rejected Alternative:** **Direct Inline Dictionary / String Formatting in Service Methods** — Constructing raw notification strings inside `book_appointment()`, `cancel_appointment()`, and `update_status()` scatters formatting logic, duplicates payloads, and makes adding new event types violate the Open/Closed Principle.

---

## 3. Strategy Pattern (Behavioral)
- **Implementation:** `AppointmentStrategy`, `StandardConsultationStrategy`, `UrgentConsultationStrategy`, and `StrategySelector` in [`app/patterns/strategy.py`](../app/patterns/strategy.py)
- **Problem Solved:** Consultation fee calculation, booking reason validation, and cancellation eligibility vary by appointment type (`standard` vs. `urgent`, where `urgent` applies a 50% priority surcharge and requires a >=5-character clinical reason). Hardcoding conditional `if/elif` chains inside the booking workflow becomes brittle when adding future tiers (e.g., `telemedicine` or `follow_up`).
- **How It Works:** `StrategySelector.get_strategy(appointment_type)` resolves the appropriate `AppointmentStrategy` subclass from a dictionary lookup table; the Facade calls `validate_booking_reason()`, `calculate_fee()`, and `can_cancel()` polymorphically.
- **Rejected Alternative:** **Monolithic `if/elif` Branching Inside `AppointmentBookingFacade`** — Mixing fee formulas and validation rules directly into booking orchestration violates Single Responsibility and Open/Closed Principles and prevents testing each pricing/validation rule independently.

---

## 4. Facade Pattern (Structural)
- **Implementation:** `AppointmentBookingFacade` in [`app/patterns/facade.py`](../app/patterns/facade.py)
- **Problem Solved:** Booking or updating an appointment touches five subsystems simultaneously: `UserRepository` (patient lookup), `DoctorRepository` (availability check), `ScheduleRepository` (slot verification), `AppointmentRepository` (conflict guard + atomic slot lock + persistence), `StrategySelector` (validation/fee), and `NotificationService` (dual notifications).
- **How It Works:** Exposes three clean high-level operations (`book_appointment`, `cancel_appointment`, `update_status`) to Flask routes in [`app/routes/appointment_routes.py`](../app/routes/appointment_routes.py).
- **Rejected Alternative:** **Fat Flask Route Controllers** — Writing all repository queries, conflict checks, fee math, and notification calls directly inside HTTP route functions couples core domain logic to Flask's `request`/`jsonify` lifecycle, preventing clean unit testing without HTTP test clients.
