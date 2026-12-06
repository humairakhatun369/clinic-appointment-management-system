# UML Class Diagram & Object-Oriented Architecture

This diagram reflects the actual implemented classes, repositories, design patterns, and services in `app/`.

```mermaid
classDiagram
    class DatabaseConnectionManager {
        <<Singleton>>
        -DatabaseConnectionManager _instance
        -Lock _lock
        -str db_path
        +get_instance(db_path) DatabaseConnectionManager
        +get_connection() Connection
        +initialize_schema() void
        +reset_instance() void
    }

    class AppointmentStrategy {
        <<interface>>
        +validate_booking(patient, doctor, slot, existing) void
        +calculate_fee(base_fee) float
        +can_cancel(appointment) bool
    }

    class StandardConsultationStrategy {
        +validate_booking(patient, doctor, slot, existing) void
        +calculate_fee(base_fee) float
        +can_cancel(appointment) bool
    }

    class UrgentConsultationStrategy {
        +float surcharge_rate
        +validate_booking(patient, doctor, slot, existing) void
        +calculate_fee(base_fee) float
        +can_cancel(appointment) bool
    }

    class StrategySelector {
        +get_strategy(appointment_type) AppointmentStrategy
    }

    class NotificationMessage {
        <<abstract>>
        +int user_id
        +str title
        +str message
        +str notification_type
        +format_payload() dict
    }

    class BookingConfirmationNotification
    class CancellationNotification
    class StatusUpdateNotification

    class NotificationGateway {
        <<interface>>
        +send(recipient_email, title, message) bool
    }

    class InAppAndConsoleGateway {
        +send(recipient_email, title, message) bool
    }

    class NotificationFactory {
        <<Factory Method>>
        +create_notification(event_type, user_id, context) NotificationMessage
    }

    class AppointmentBookingFacade {
        <<Facade>>
        -UserRepository user_repo
        -DoctorRepository doctor_repo
        -ScheduleRepository schedule_repo
        -AppointmentRepository appointment_repo
        -NotificationService notification_service
        +book_appointment(user_id, doctor_id, schedule_id, appointment_type, reason) dict
        +cancel_appointment(user_id, role, appointment_id) dict
        +update_status(user_id, role, appointment_id, new_status, notes) dict
    }

    class NotificationService {
        -NotificationRepository repo
        -NotificationGateway gateway
        +notify(user_id, recipient_email, event_type, context) dict
        +get_user_notifications(user_id) list
        +mark_as_read(user_id, notification_id) dict
    }

    AppointmentStrategy <|.. StandardConsultationStrategy
    AppointmentStrategy <|.. UrgentConsultationStrategy
    StrategySelector --> AppointmentStrategy

    NotificationMessage <|-- BookingConfirmationNotification
    NotificationMessage <|-- CancellationNotification
    NotificationMessage <|-- StatusUpdateNotification
    NotificationFactory ..> NotificationMessage : creates

    NotificationGateway <|.. InAppAndConsoleGateway
    NotificationService --> NotificationGateway
    NotificationService --> NotificationFactory

    AppointmentBookingFacade --> StrategySelector
    AppointmentBookingFacade --> NotificationService
    AppointmentBookingFacade --> DatabaseConnectionManager
```
