from flask import Blueprint, current_app, g, jsonify
from app.exceptions import NotFoundError
from app.services.auth_service import require_auth

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notification_bp.get("")
@require_auth
def list_notifications():
    items = current_app.extensions["notification_service"].get_user_notifications(
        g.current_user["user_id"]
    )
    unread_count = sum(1 for item in items if not item["is_read"])
    return jsonify({"notifications": items, "unread_count": unread_count}), 200


@notification_bp.patch("/<int:notification_id>/read")
@require_auth
def mark_read(notification_id: int):
    item = current_app.extensions["notification_service"].mark_as_read(
        g.current_user["user_id"], notification_id
    )
    if not item:
        raise NotFoundError("Notification not found.")
    return jsonify({"notification": item}), 200


@notification_bp.patch("/read-all")
@require_auth
def mark_all_read():
    updated = current_app.extensions["notification_service"].mark_all_as_read(
        g.current_user["user_id"]
    )
    return jsonify({"marked_read": updated}), 200
