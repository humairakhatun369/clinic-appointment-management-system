from app.routes.auth_routes import auth_bp
from app.routes.clinic_routes import clinic_bp
from app.routes.appointment_routes import appointment_bp
from app.routes.admin_routes import admin_bp
from app.routes.notification_routes import notification_bp
from app.routes.docs_routes import docs_bp

__all__ = [
    "auth_bp",
    "clinic_bp",
    "appointment_bp",
    "admin_bp",
    "notification_bp",
    "docs_bp",
]
