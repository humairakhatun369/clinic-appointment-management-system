"""TDD unit and mock-isolation tests for AuthService, ClinicService, NotificationService, and Facade."""

from unittest.mock import MagicMock
import pytest

from app.database import init_db
from app.exceptions import AuthenticationError, ConflictError, ValidationError
from app.patterns.facade import AppointmentBookingFacade
from app.patterns.singleton import DatabaseConnectionManager
from app.repositories import (
    AppointmentRepository,
    DepartmentRepository,
    DoctorRepository,
    NotificationRepository,
    ScheduleRepository,
    UserRepository,
)
from app.services import AuthService, ClinicService, NotificationService


@pytest.fixture
def isolated_env(tmp_path):
    DatabaseConnectionManager.reset_instance()
    db_path = str(tmp_path / "test_services.db")
    db_manager = DatabaseConnectionManager.get_instance(db_path)
    init_db(db_manager)

    user_repo = UserRepository(db_manager)
    dept_repo = DepartmentRepository(db_manager)
    doctor_repo = DoctorRepository(db_manager)
    schedule_repo = ScheduleRepository(db_manager)
    appt_repo = AppointmentRepository(db_manager)
    notif_repo = NotificationRepository(db_manager)

    mock_gateway = MagicMock()
    mock_gateway.send.return_value = True

    auth_service = AuthService(user_repo)
    clinic_service = ClinicService(dept_repo, doctor_repo, schedule_repo, user_repo)
    notif_service = NotificationService(notif_repo, gateway=mock_gateway)
    facade = AppointmentBookingFacade(
        user_repo=user_repo,
        doctor_repo=doctor_repo,
        schedule_repo=schedule_repo,
        appointment_repo=appt_repo,
        notification_service=notif_service,
    )

    yield {
        "db_manager": db_manager,
        "auth": auth_service,
        "clinic": clinic_service,
        "notif": notif_service,
        "facade": facade,
        "mock_gateway": mock_gateway,
        "appt_repo": appt_repo,
    }
    DatabaseConnectionManager.reset_instance()


def test_auth_register_login_and_duplicate_email(isolated_env):
    auth = isolated_env["auth"]
    res = auth.register_patient(
        {"full_name": "Nadia Karim", "email": "nadia@clinic.com", "password": "Password123", "phone": "01711111111"}
    )
    assert res["token"]
    assert res["user"]["role"] == "patient"

    with pytest.raises(ConflictError):
        auth.register_patient(
            {"full_name": "Nadia Two", "email": "nadia@clinic.com", "password": "Password123"}
        )

    login_res = auth.login("nadia@clinic.com", "Password123")
    assert login_res["user"]["email"] == "nadia@clinic.com"

    with pytest.raises(AuthenticationError):
        auth.login("nadia@clinic.com", "wrong-password")


def test_create_slot_rejects_invalid_time_range(isolated_env):
    clinic = isolated_env["clinic"]
    dept = clinic.create_department("Cardiology", "Heart care")
    doc = clinic.create_doctor(
        {
            "full_name": "Dr. Tariq",
            "email": "tariq@clinic.com",
            "department_id": dept["id"],
            "specialization": "Cardiologist",
            "consultation_fee": 700,
        }
    )

    with pytest.raises(ValidationError, match="after start_time"):
        clinic.create_slot_for_doctor_user(doc["user_id"], "2026-12-20", "10:00", "09:30")

    with pytest.raises(ValidationError, match="YYYY-MM-DD"):
        clinic.create_slot_for_doctor_user(doc["user_id"], "20-12-2026", "10:00", "10:30")


def test_booking_duplicate_double_and_cancel_with_mocked_gateway(isolated_env):
    auth = isolated_env["auth"]
    clinic = isolated_env["clinic"]
    facade = isolated_env["facade"]
    mock_gateway = isolated_env["mock_gateway"]

    p1 = auth.register_patient({"full_name": "Patient One", "email": "p1@clinic.com", "password": "Pass@123"})["user"]
    p2 = auth.register_patient({"full_name": "Patient Two", "email": "p2@clinic.com", "password": "Pass@123"})["user"]

    dept = clinic.create_department("Neurology", "Brain care")
    doc = clinic.create_doctor(
        {
            "full_name": "Dr. Kamal",
            "email": "kamal@clinic.com",
            "department_id": dept["id"],
            "specialization": "Neurologist",
            "consultation_fee": 1000,
        }
    )
    slot = clinic.create_slot_for_doctor_user(doc["user_id"], "2026-12-21", "11:00", "11:30")

    # 1. Successful urgent booking
    appt = facade.book_appointment(p1["user_id"], doc["id"], slot["id"], "urgent", "Severe migraine")
    assert appt["status"] == "pending"
    assert appt["fee_amount"] == 1500.0
    assert mock_gateway.send.call_count == 2  # patient + doctor external gateway mocked

    # 2. Double booking by another patient must fail
    with pytest.raises(ConflictError):
        facade.book_appointment(p2["user_id"], doc["id"], slot["id"], "standard", "Headache")

    # 3. Patient One cannot book a different doctor at the exact same date & time (duplicate time conflict)
    doc2 = clinic.create_doctor(
        {
            "full_name": "Dr. Second",
            "email": "doc2@clinic.com",
            "department_id": dept["id"],
            "specialization": "Neurologist",
            "consultation_fee": 800,
        }
    )
    slot2 = clinic.create_slot_for_doctor_user(doc2["user_id"], "2026-12-21", "11:00", "11:30")
    with pytest.raises(ConflictError, match="duplicate"):
        facade.book_appointment(p1["user_id"], doc2["id"], slot2["id"], "standard", "Checkup")

    # 4. Cancel frees the slot so Patient Two can book it
    cancelled = facade.cancel_appointment(p1["user_id"], "patient", appt["id"])
    assert cancelled["status"] == "cancelled"
    rebooked = facade.book_appointment(p2["user_id"], doc["id"], slot["id"], "standard", "Follow up")
    assert rebooked["status"] == "pending"
