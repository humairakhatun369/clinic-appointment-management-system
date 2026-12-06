from app.patterns.singleton import DatabaseConnectionManager


class NotificationRepository:
    """Data access for user notifications."""

    def __init__(self, db_manager: DatabaseConnectionManager):
        self.db_manager = db_manager

    def create_notification(
        self,
        user_id: int,
        title: str,
        message: str,
        notification_type: str = "info",
    ) -> dict:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO notifications (user_id, title, message, notification_type)
                   VALUES (?, ?, ?, ?)""",
                (user_id, title, message, notification_type),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM notifications WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def list_by_user(self, user_id: int) -> list[dict]:
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 50",
                (user_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def mark_as_read(self, user_id: int, notification_id: int) -> dict | None:
        with self.db_manager.get_connection() as conn:
            conn.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?",
                (notification_id, user_id),
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM notifications WHERE id = ? AND user_id = ?",
                (notification_id, user_id),
            ).fetchone()
            return dict(row) if row else None

    def mark_all_as_read(self, user_id: int) -> int:
        with self.db_manager.get_connection() as conn:
            cur = conn.execute(
                "UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0",
                (user_id,),
            )
            conn.commit()
            return cur.rowcount
