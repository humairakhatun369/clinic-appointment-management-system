# Software Testing, TDD, Mocking & Coverage Report

## 1. Test-Driven Development (TDD) Red-Green-Refactor Process
1. **Red Phase:**
   - Wrote [`tests/test_patterns_tdd.py`](../tests/test_patterns_tdd.py) before creating `app/patterns/*` â€” running `pytest` failed with `ModuleNotFoundError: No module named 'app.patterns.singleton'`.
   - Wrote `test_create_slot_rejects_invalid_time_range` in [`tests/test_services_tdd.py`](../tests/test_services_tdd.py) before adding slot date/time validation in `ClinicService` â€” running `pytest` produced `FAILED: DID NOT RAISE ValidationError`.
2. **Green Phase:**
   - Implemented `DatabaseConnectionManager`, `AppointmentStrategy`, `NotificationFactory`, and `AppointmentBookingFacade` -> 4/4 pattern tests passed.
   - Added `YYYY-MM-DD`, `HH:MM`, and `end_time > start_time` validation in `app/services/clinic_service.py` -> 7/7 pattern + service tests passed.
3. **Refactor Phase:**
   - Refactored `DatabaseConnectionManager.get_connection()` in `app/patterns/singleton.py` to use `@contextmanager` with `finally: conn.close()` after pytest surfaced `ResourceWarning: unclosed database` warnings. Re-running the suite eliminated all `ResourceWarning`s while keeping all tests green.

---

## 2. Mocking External Dependencies
- **Mocked Repositories (`unittest.mock.MagicMock`):** In `test_facade_prevents_double_booking_with_mocked_repos`, `UserRepository`, `DoctorRepository`, `ScheduleRepository`, `AppointmentRepository`, and `NotificationService` are mocked to verify `AppointmentBookingFacade` rejects an already-booked slot with `ConflictError` and never invokes `create_appointment()` or `notify()`.
- **Mocked External Notification Gateway:** In `test_booking_duplicate_double_and_cancel_with_mocked_gateway` and `tests/test_api_integration.py`, `NotificationGateway` is replaced by a `MagicMock()` (`mock_gateway.send.return_value = True`) so external email/SMS dispatch is isolated and asserted (`mock_gateway.send.call_count == 2`) without making network calls.

---

## 3. Observed Test Execution & Coverage Results
Command executed:
```bash
pytest tests/test_patterns_tdd.py tests/test_services_tdd.py tests/test_api_integration.py --cov=app --cov-report=term-missing -v
```
Result: **11 passed in 9.43s**

| Module | Stmts | Miss | Cover |
|---|---:|---:|---:|
| `app/__init__.py` | 67 | 3 | 96% |
| `app/config.py` | 10 | 0 | 100% |
| `app/database.py` | 39 | 1 | 97% |
| `app/exceptions.py` | 17 | 1 | 94% |
| `app/patterns/__init__.py` | 5 | 0 | 100% |
| `app/patterns/facade.py` | 73 | 12 | 84% |
| `app/patterns/factory.py` | 36 | 5 | 86% |
| `app/patterns/singleton.py` | 34 | 3 | 91% |
| `app/patterns/strategy.py` | 40 | 4 | 90% |
| `app/repositories/__init__.py` | 5 | 0 | 100% |
| `app/repositories/appointment_repo.py` | 64 | 3 | 95% |
| `app/repositories/clinic_repo.py` | 111 | 3 | 97% |
| `app/repositories/notification_repo.py` | 25 | 0 | 100% |
| `app/repositories/user_repo.py` | 41 | 3 | 93% |
| `app/routes/__init__.py` | 7 | 0 | 100% |
| `app/routes/admin_routes.py` | 42 | 0 | 100% |
| `app/routes/appointment_routes.py` | 39 | 2 | 95% |
| `app/routes/auth_routes.py` | 29 | 0 | 100% |
| `app/routes/clinic_routes.py` | 44 | 0 | 100% |
| `app/routes/docs_routes.py` | 16 | 0 | 100% |
| `app/routes/notification_routes.py` | 22 | 1 | 95% |
| `app/services/__init__.py` | 4 | 0 | 100% |
| `app/services/auth_service.py` | 91 | 13 | 86% |
| `app/services/clinic_service.py` | 96 | 19 | 80% |
| `app/services/notification_service.py` | 16 | 0 | 100% |
| **TOTAL** | **973** | **71** | **93%** |

