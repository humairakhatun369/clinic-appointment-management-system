from app.patterns.factory import InAppAndConsoleGateway, NotificationFactory, NotificationGateway


class NotificationService:
    """Persists notifications and dispatches them through an external NotificationGateway."""

    def __init__(self, notification_repo, gateway: NotificationGateway | None = None):
        self.notification_repo = notification_repo
        self.gateway = gateway or InAppAndConsoleGateway()

    def notify(self, user_id: int, recipient_email: str, event_type: str, context: dict) -> dict:
        product = NotificationFactory.create_notification(event_type, user_id, context)
        saved = self.notification_repo.create_notification(
            user_id=product.user_id,
            title=product.title,
            message=product.message,
            notification_type=product.notification_type,
        )
        self.gateway.send(recipient_email, product.title, product.message)
        return saved

    def get_user_notifications(self, user_id: int) -> list[dict]:
        return self.notification_repo.list_by_user(user_id)

    def mark_as_read(self, user_id: int, notification_id: int) -> dict | None:
        return self.notification_repo.mark_as_read(user_id, notification_id)

    def mark_all_as_read(self, user_id: int) -> int:
        return self.notification_repo.mark_all_as_read(user_id)
