from abc import ABC, abstractmethod
from app.exceptions import ValidationError


class AppointmentStrategy(ABC):
    """Behavioral Strategy interface for appointment validation and fee rules."""

    @abstractmethod
    def calculate_fee(self, base_fee: float) -> float:
        """Compute total consultation fee from doctor's base fee."""

    @abstractmethod
    def validate_booking_reason(self, reason: str) -> str:
        """Validate and normalize the appointment reason."""

    @abstractmethod
    def can_cancel(self, current_status: str) -> bool:
        """Return whether an appointment in current_status can be cancelled."""


class StandardConsultationStrategy(AppointmentStrategy):
    """Standard clinic consultation: base fee, optional brief reason, cancellable before completion."""

    def calculate_fee(self, base_fee: float) -> float:
        return round(float(base_fee), 2)

    def validate_booking_reason(self, reason: str) -> str:
        cleaned = (reason or "").strip()
        if len(cleaned) > 500:
            raise ValidationError("Reason must be 500 characters or fewer.")
        return cleaned or "General consultation"

    def can_cancel(self, current_status: str) -> bool:
        return current_status in {"pending", "confirmed"}


class UrgentConsultationStrategy(AppointmentStrategy):
    """Urgent priority consultation: 50% priority surcharge and mandatory clinical reason."""

    surcharge_rate = 0.50

    def calculate_fee(self, base_fee: float) -> float:
        return round(float(base_fee) * (1.0 + self.surcharge_rate), 2)

    def validate_booking_reason(self, reason: str) -> str:
        cleaned = (reason or "").strip()
        if not cleaned or len(cleaned) < 5:
            raise ValidationError("Urgent appointments require a descriptive reason (at least 5 characters).")
        if len(cleaned) > 500:
            raise ValidationError("Reason must be 500 characters or fewer.")
        return cleaned

    def can_cancel(self, current_status: str) -> bool:
        return current_status in {"pending", "confirmed"}


class StrategySelector:
    """Lookup map selecting the matching AppointmentStrategy without brittle if/elif chains."""

    _strategies: dict[str, AppointmentStrategy] = {
        "standard": StandardConsultationStrategy(),
        "urgent": UrgentConsultationStrategy(),
    }

    @classmethod
    def get_strategy(cls, appointment_type: str) -> AppointmentStrategy:
        key = (appointment_type or "standard").strip().lower()
        if key not in cls._strategies:
            raise ValidationError("Invalid appointment_type. Allowed values: 'standard', 'urgent'.")
        return cls._strategies[key]
