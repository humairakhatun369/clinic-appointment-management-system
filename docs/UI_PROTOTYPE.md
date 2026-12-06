# UI Prototype & Screen Flow Documentation

## 1. Visual Design System
- **Theme:** Clean Clinical Teal & Deep Slate (`#0f766e` primary teal, `#0f172a` slate navy, `#f8fafc` soft surface, `#ffffff` elevated cards).
- **Typography:** `Inter` / system sans-serif stack with crisp tabular numerals for times, fees, and KPI cards.
- **Feedback States:** Loading spinner overlays, inline form validation messages, color-coded status pills (`pending` amber, `confirmed` blue, `completed` emerald, `cancelled` rose), and dismissible toast notifications.

---

## 2. Wireframe Prototypes

### Screen A: Login & Patient Registration View
```text
+-----------------------------------------------------------------------+
|  [+] CarePulse Clinic           Clinic Appointment Management System  |
+-----------------------------------------------------------------------+
|                                                                       |
|   +-------------------------------+  +-----------------------------+  |
|   |  Streamlined Healthcare       |  |  [ Login ]   [ Register ]   |  |
|   |  Scheduling                   |  |                             |  |
|   |                               |  |  Email: [_______________]   |  |
|   |  * Real-time doctor slots     |  |  Password: [____________]   |  |
|   |  * Conflict-free booking      |  |                             |  |
|   |  * Patient, Doctor & Admin    |  |  [       Sign In        ]   |  |
|   |                               |  |                             |  |
|   |  Quick Demo Accounts:         |  |  Role-based redirect ->     |  |
|   |  [Patient] [Doctor] [Admin]   |  |  Dashboard                  |  |
|   +-------------------------------+  +-----------------------------+  |
+-----------------------------------------------------------------------+
```

### Screen B: Patient Portal (Search, Book, History, Profile, Notifications)
```text
+-----------------------------------------------------------------------+
| [+] CarePulse   [Dashboard] [Find Doctors] [My Appointments] [Profile]|
|                                          [Notifications (2)] [Logout] |
+-----------------------------------------------------------------------+
|  Welcome, Ayesha Rahman (Patient)                                     |
|  +---------------+ +---------------+ +---------------+ +------------+ |
|  | Total: 4      | | Upcoming: 2   | | Completed: 1  | | Unread: 2  | |
|  +---------------+ +---------------+ +---------------+ +------------+ |
|                                                                       |
|  Search Doctors: [Search name...] [All Depts v] [Filter]              |
|  +-------------------------------+ +-------------------------------+  |
|  | Dr. Tariq Hasan               | | Dr. Nusrat Jahan              |  |
|  | Cardiology | Fee: $50         | | Dermatology | Fee: $40        |  |
|  | Available Slots:              | | Available Slots:              |  |
|  | [2026-12-10 09:00] [10:00]    | | [2026-12-10 11:00]            |  |
|  | Type: (Standard / Urgent)     | |                               |  |
|  | Reason: [___________________] | | [View & Book Slot]            |  |
|  | [     Book Appointment      ] | |                               |  |
|  +-------------------------------+ +-------------------------------+  |
+-----------------------------------------------------------------------+
```

### Screen C: Doctor Portal (Schedule Slots & Appointment Actions)
```text
+-----------------------------------------------------------------------+
| [+] CarePulse   [Dashboard] [My Schedule] [Appointments] [Notify (1)] |
+-----------------------------------------------------------------------+
|  Dr. Tariq Hasan - Cardiology                                         |
|  Add New Time Slot: Date [YYYY-MM-DD] Start [09:00] End [09:30] [Add] |
|  +------------------------------------------------------------------+ |
|  | Appointment Queue                                                | |
|  | #101 | Patient: Ayesha | 2026-12-10 09:00 | PENDING              | |
|  |      | Notes: [__________________] [Confirm] [Complete] [Cancel] | |
|  +------------------------------------------------------------------+ |
+-----------------------------------------------------------------------+
```

### Screen D: Admin Portal (Clinic KPIs, Departments, Doctors, All Bookings)
```text
+-----------------------------------------------------------------------+
| [+] CarePulse   [Overview] [Departments] [Doctors] [All Appointments] |
+-----------------------------------------------------------------------+
|  KPIs: [Patients: 5] [Doctors: 4] [Departments: 4] [Active Slots: 12] |
|  +-----------------------------+ +----------------------------------+ |
|  | Add Department              | | Onboard New Doctor               | |
|  | Name: [______] Desc: [____] | | Name, Email, Dept, Spec, Fee     | |
|  | [ Create Department ]       | | [ Add Doctor Account ]           | |
|  +-----------------------------+ +----------------------------------+ |
+-----------------------------------------------------------------------+
```
