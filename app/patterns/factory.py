from abc import ABC, abstractmethod
from dataclasses import dataclass
from app.exceptions import ValidationError


@dataclass
class NotificationMessage(ABC):
    """Abstract product representing a clinic notification payload."""

    user_id: int
    title: str
    message: str
    notification_type: str

    def format_payload(self) -> dict:
        return {
            "user_id": self.user_id,
            "title": self.title,
            "message": self.message,
            "notification_type": self.notification_type,
        }


class BookingConfirmationNotification(NotificationMessage):
    """Notification generated when an appointment is booked."""


class CancellationNotification(NotificationMessage):
    """Notification generated when an appointment is cancelled."""


class StatusUpdateNotification(NotificationMessage):
    """Notification generated when a doctor/admin updates appointment status."""


class ReminderNotification(NotificationMessage):
    """Notification generated for upcoming appointment reminders."""


class NotificationGateway(ABC):
    """External delivery gateway abstraction (mocked in unit tests)."""

    @abstractmethod
    def send(self, recipient_email: str, title: str, message: str) -> bool:
        """Dispatch notification to an external channel."""


class InAppAndConsoleGateway(NotificationGateway):
    """Default lightweight gateway simulating external dispatch cleanly."""

    def send(self, recipient_email: str, title: str, message: str) -> bool:
        # In production, an SMTP/SMS client replaces this log-free delivery hook.
        return bool(recipient_email and title and message)


class NotificationFactory:
    """Creational Factory Method producing typed NotificationMessage objects."""

    @staticmethod
    def create_notification(event_type: str, user_id: int, context: dict) -> NotificationMessage:
        doctor_name = context.get("doctor_name", "your doctor")
        patient_name = context.get("patient_name", "patient")
        slot_date = context.get("slot_date", "")
        start_time = context.get("start_time", "")
        status = context.get("status", "")

        if event_type == "booking_confirmed":
            return BookingConfirmationNotification(
                user_id=user_id,
                title="Appointment Booked",
                message=f"Appointment booked with {doctor_name} on {slot_date} at {start_time}.",
                notification_type="booking",
            )
        if event_type == "doctor_new_booking":
            return BookingConfirmationNotification(
                user_id=user_id,
                title="New Patient Booking",
                message=f"New appointment booked by {patient_name} for {slot_date} at {start_time}.",
                notification_type="booking",
            )
        if event_type == "appointment_cancelled":
            return CancellationNotification(
                user_id=user_id,
                title="Appointment Cancelled",
                message=f"Appointment with {doctor_name} on {slot_date} at {start_time} has been cancelled.",
                notification_type="cancellation",
            )
        if event_type == "status_updated":
            return StatusUpdateNotification(
                user_id=user_id,
                title=f"Appointment {status.capitalize()}",
                message=f"Your appointment with {doctor_name} on {slot_date} is now {status}.",
                notification_type="status",
            )
        if event_type == "reminder":
            return ReminderNotification(
                user_id=user_id,
                title="Appointment Reminder",
                message=f"Reminder: You have an upcoming appointment with {doctor_name} on {slot_date} at {start_time}.",
                notification_type="reminder",
            )
        raise ValidationError(f"Unsupported notification event_type: {event_type}")
