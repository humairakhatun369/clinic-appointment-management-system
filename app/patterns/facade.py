from app.exceptions import AuthorizationError, ConflictError, NotFoundError, ValidationError
from app.patterns.strategy import StrategySelector

ALLOWED_STATUS_TRANSITIONS = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"completed", "cancelled"},
    "completed": set(),
    "cancelled": set(),
}


class AppointmentBookingFacade:
    """Structural Facade orchestrating booking, cancellation, and status updates."""

    def __init__(
        self,
        user_repo,
        doctor_repo,
        schedule_repo,
        appointment_repo,
        notification_service,
    ):
        self.user_repo = user_repo
        self.doctor_repo = doctor_repo
        self.schedule_repo = schedule_repo
        self.appointment_repo = appointment_repo
        self.notification_service = notification_service

    def book_appointment(
        self,
        patient_user_id: int,
        doctor_id: int,
        schedule_id: int,
        appointment_type: str = "standard",
        reason: str = "",
    ) -> dict:
        """Coordinate validation, conflict checks, fee strategy, persistence, and notifications."""
        patient = self.user_repo.get_patient_by_user_id(patient_user_id)
        if not patient:
            raise NotFoundError("Patient profile not found.")

        doctor = self.doctor_repo.get_doctor_by_id(doctor_id)
        if not doctor or not doctor.get("is_available"):
            raise NotFoundError("Doctor not found or currently unavailable.")

        slot = self.schedule_repo.get_slot_by_id(schedule_id)
        if not slot or slot["doctor_id"] != doctor_id or not slot.get("is_active", 1):
            raise NotFoundError("Requested schedule slot does not belong to this doctor or is inactive.")

        if slot["is_booked"]:
            raise ConflictError("This time slot is already booked (double booking prevented).")

        # Prevent double booking or duplicate booking for the same patient at the same time
        if self.appointment_repo.has_doctor_conflict(doctor_id, slot["slot_date"], slot["start_time"]):
            raise ConflictError("Doctor already has an active appointment at this date and time.")

        if self.appointment_repo.has_patient_conflict(patient["id"], slot["slot_date"], slot["start_time"]):
            raise ConflictError("You already have an active appointment at this date and time (duplicate booking prevented).")

        strategy = StrategySelector.get_strategy(appointment_type)
        normalized_reason = strategy.validate_booking_reason(reason)
        fee_amount = strategy.calculate_fee(doctor["consultation_fee"])

        appointment = self.appointment_repo.create_appointment(
            patient_id=patient["id"],
            doctor_id=doctor_id,
            schedule_id=schedule_id,
            appointment_date=slot["slot_date"],
            start_time=slot["start_time"],
            end_time=slot["end_time"],
            appointment_type=(appointment_type or "standard").strip().lower(),
            fee_amount=fee_amount,
            reason=normalized_reason,
        )

        # Notify both patient and doctor
        context = {
            "doctor_name": doctor["full_name"],
            "patient_name": patient["full_name"],
            "slot_date": slot["slot_date"],
            "start_time": slot["start_time"],
        }
        self.notification_service.notify(
            user_id=patient["user_id"],
            recipient_email=patient["email"],
            event_type="booking_confirmed",
            context=context,
        )
        self.notification_service.notify(
            user_id=doctor["user_id"],
            recipient_email=doctor["email"],
            event_type="doctor_new_booking",
            context=context,
        )
        return appointment

    def cancel_appointment(self, actor_user_id: int, actor_role: str, appointment_id: int) -> dict:
        """Cancel an appointment if permitted, release the slot, and notify affected parties."""
        appointment = self.appointment_repo.get_appointment_by_id(appointment_id)
        if not appointment:
            raise NotFoundError("Appointment not found.")

        self._assert_actor_can_modify(actor_user_id, actor_role, appointment, allow_patient=True)

        strategy = StrategySelector.get_strategy(appointment["appointment_type"])
        if not strategy.can_cancel(appointment["status"]):
            raise ValidationError(f"Cannot cancel an appointment with status '{appointment['status']}'.")

        updated = self.appointment_repo.update_status_and_release_slot(
            appointment_id=appointment_id,
            schedule_id=appointment["schedule_id"],
            new_status="cancelled",
            notes=appointment.get("notes", ""),
        )

        context = {
            "doctor_name": appointment["doctor_name"],
            "patient_name": appointment["patient_name"],
            "slot_date": appointment["appointment_date"],
            "start_time": appointment["start_time"],
        }
        self.notification_service.notify(
            user_id=appointment["patient_user_id"],
            recipient_email=appointment["patient_email"],
            event_type="appointment_cancelled",
            context=context,
        )
        self.notification_service.notify(
            user_id=appointment["doctor_user_id"],
            recipient_email=appointment["doctor_email"],
            event_type="appointment_cancelled",
            context=context,
        )
        return updated

    def update_status(
        self,
        actor_user_id: int,
        actor_role: str,
        appointment_id: int,
        new_status: str,
        notes: str = "",
    ) -> dict:
        """Advance appointment lifecycle (doctor/admin) with valid state transition checks."""
        normalized_status = (new_status or "").strip().lower()
        if normalized_status not in {"confirmed", "completed", "cancelled"}:
            raise ValidationError("Invalid status. Allowed: confirmed, completed, cancelled.")

        appointment = self.appointment_repo.get_appointment_by_id(appointment_id)
        if not appointment:
            raise NotFoundError("Appointment not found.")

        self._assert_actor_can_modify(actor_user_id, actor_role, appointment, allow_patient=False)

        allowed_next = ALLOWED_STATUS_TRANSITIONS.get(appointment["status"], set())
        if normalized_status not in allowed_next:
            raise ValidationError(
                f"Cannot transition appointment from '{appointment['status']}' to '{normalized_status}'."
            )

        if normalized_status == "cancelled":
            return self.cancel_appointment(actor_user_id, actor_role, appointment_id)

        merged_notes = notes.strip() if notes and notes.strip() else appointment.get("notes", "")
        updated = self.appointment_repo.update_status(
            appointment_id=appointment_id,
            new_status=normalized_status,
            notes=merged_notes,
        )
        self.notification_service.notify(
            user_id=appointment["patient_user_id"],
            recipient_email=appointment["patient_email"],
            event_type="status_updated",
            context={
                "doctor_name": appointment["doctor_name"],
                "slot_date": appointment["appointment_date"],
                "status": normalized_status,
            },
        )
        return updated

    @staticmethod
    def _assert_actor_can_modify(
        actor_user_id: int,
        actor_role: str,
        appointment: dict,
        allow_patient: bool,
    ) -> None:
        if actor_role == "admin":
            return
        if actor_role == "doctor" and appointment["doctor_user_id"] == actor_user_id:
            return
        if allow_patient and actor_role == "patient" and appointment["patient_user_id"] == actor_user_id:
            return
        raise AuthorizationError("You are not authorized to modify this appointment.")
