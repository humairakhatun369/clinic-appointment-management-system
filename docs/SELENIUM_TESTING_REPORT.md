# Selenium Automated UI Testing Report

## 1. Test Setup
- **Test File:** [`tests/test_selenium_e2e.py`](../tests/test_selenium_e2e.py)
- **Browser Engine:** Google Chrome (`--headless=new`) controlled via `selenium 4.54.0` WebDriver.
- **Test Isolation:** Spins up the Flask application on a dynamically allocated `127.0.0.1:<free_port>` using `werkzeug.serving.make_server` in a background thread backed by a fresh temporary SQLite database (`tmp_path_factory`).

---

## 2. End-to-End Scenarios Verified
`test_selenium_patient_booking_doctor_confirm_and_admin_flow` executes the complete multi-role browser journey:
1. **Patient Login & Booking:** Opens the web app, clicks the demo patient fill button (`#demo-patient-btn`), submits login (`#login-submit-btn`), navigates to *Find Doctors*, opens the booking modal (`.open-book-btn`), selects an available slot chip (`#modal-slots-grid .slot-chip:not(.booked)`), enters `"Selenium automated checkup"`, confirms booking (`#confirm-booking-btn`), and asserts the new booking appears in `#patient-appts-table-wrap`.
2. **Doctor Confirmation:** Logs out (`#logout-btn`), logs in as `Dr. Tariq Hasan` (`#demo-doctor-btn`), clicks **Confirm** (`.doc-status-btn[data-status='confirmed']`), and verifies the confirmation toast/status update in the DOM.
3. **Admin Dashboard:** Logs out, logs in as `Admin` (`#demo-admin-btn`), and asserts `"Admin Overview Dashboard"` and `"Appointment Status Breakdown"` render properly.
4. **Swagger UI Verification:** Navigates to `/apidocs/` and asserts `"OpenAPI 3.0 Swagger Docs"` renders.

---

## 3. Observed Execution Result
Command:
```bash
pytest tests/test_selenium_e2e.py -v -s
```
Result: **1 passed in 22.75s**
