"""TDD tests for Creational, Behavioral, and Structural design patterns."""

from unittest.mock import MagicMock
import pytest

from app.exceptions import ConflictError, ValidationError
from app.patterns.singleton import DatabaseConnectionManager
from app.patterns.strategy import (
    StandardConsultationStrategy,
    UrgentConsultationStrategy,
    StrategySelector,
)
from app.patterns.factory import (
    NotificationFactory,
    BookingConfirmationNotification,
    CancellationNotification,
    StatusUpdateNotification,
)
from app.patterns.facade import AppointmentBookingFacade


def test_singleton_returns_same_instance(tmp_path):
    DatabaseConnectionManager.reset_instance()
    db_file = str(tmp_path / "test_singleton.db")
    m1 = DatabaseConnectionManager.get_instance(db_file)
    m2 = DatabaseConnectionManager.get_instance(db_file)
    assert m1 is m2
    DatabaseConnectionManager.reset_instance()


def test_strategy_fee_and_validation():
    standard = StrategySelector.get_strategy("standard")
    urgent = StrategySelector.get_strategy("urgent")

    assert isinstance(standard, StandardConsultationStrategy)
    assert isinstance(urgent, UrgentConsultationStrategy)
    assert standard.calculate_fee(500.0) == 500.0
    assert urgent.calculate_fee(500.0) == 750.0  # 50% urgent surcharge

    with pytest.raises(ValidationError):
        urgent.validate_booking_reason("")


def test_notification_factory_creates_typed_messages():
    msg1 = NotificationFactory.create_notification(
        "booking_confirmed",
        user_id=1,
        context={"doctor_name": "Dr. Tariq", "slot_date": "2026-12-15", "start_time": "09:00"},
    )
    msg2 = NotificationFactory.create_notification(
        "appointment_cancelled",
        user_id=1,
        context={"doctor_name": "Dr. Tariq", "slot_date": "2026-12-15", "start_time": "09:00"},
    )
    msg3 = NotificationFactory.create_notification(
        "status_updated",
        user_id=1,
        context={"status": "completed", "doctor_name": "Dr. Tariq", "slot_date": "2026-12-15"},
    )

    assert isinstance(msg1, BookingConfirmationNotification)
    assert isinstance(msg2, CancellationNotification)
    assert isinstance(msg3, StatusUpdateNotification)
    assert "Dr. Tariq" in msg1.message
    assert "cancelled" in msg2.message.lower()
    assert "completed" in msg3.message.lower()


def test_facade_prevents_double_booking_with_mocked_repos():
    user_repo = MagicMock()
    doctor_repo = MagicMock()
    schedule_repo = MagicMock()
    appointment_repo = MagicMock()
    notification_service = MagicMock()

    user_repo.get_patient_by_user_id.return_value = {"id": 10, "user_id": 2, "full_name": "Ayesha", "email": "ayesha@clinic.com"}
    doctor_repo.get_doctor_by_id.return_value = {"id": 5, "user_id": 3, "full_name": "Dr. Tariq", "email": "tariq@clinic.com", "consultation_fee": 500.0, "is_available": 1}
    schedule_repo.get_slot_by_id.return_value = {"id": 99, "doctor_id": 5, "slot_date": "2026-12-15", "start_time": "09:00", "end_time": "09:30", "is_booked": 1, "is_active": 1}

    facade = AppointmentBookingFacade(
        user_repo=user_repo,
        doctor_repo=doctor_repo,
        schedule_repo=schedule_repo,
        appointment_repo=appointment_repo,
        notification_service=notification_service,
    )

    with pytest.raises(ConflictError, match="already booked"):
        facade.book_appointment(
            patient_user_id=2,
            doctor_id=5,
            schedule_id=99,
            appointment_type="standard",
            reason="Routine checkup",
        )
    appointment_repo.create_appointment.assert_not_called()
    notification_service.notify.assert_not_called()
