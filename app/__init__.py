from pathlib import Path
from flask import Flask, jsonify, send_from_directory
from werkzeug.exceptions import HTTPException

from app.config import AppConfig
from app.database import init_db, seed_demo_data
from app.exceptions import ClinicAppError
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
from app.routes import admin_bp, appointment_bp, auth_bp, clinic_bp, docs_bp, notification_bp
from app.services import AuthService, ClinicService, NotificationService

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def create_app(db_path: str | None = None, seed: bool = True, gateway=None) -> Flask:
    """Create and configure the Flask application with wired dependencies."""
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="/static")
    app.config["SECRET_KEY"] = AppConfig.SECRET_KEY

    DatabaseConnectionManager.reset_instance()
    db_manager = DatabaseConnectionManager.get_instance(db_path or AppConfig.DEFAULT_DB_PATH)
    init_db(db_manager)
    if seed:
        seed_demo_data(db_manager)

    user_repo = UserRepository(db_manager)
    dept_repo = DepartmentRepository(db_manager)
    doctor_repo = DoctorRepository(db_manager)
    schedule_repo = ScheduleRepository(db_manager)
    appointment_repo = AppointmentRepository(db_manager)
    notification_repo = NotificationRepository(db_manager)

    auth_service = AuthService(user_repo)
    clinic_service = ClinicService(dept_repo, doctor_repo, schedule_repo, user_repo)
    notification_service = NotificationService(notification_repo, gateway=gateway)
    booking_facade = AppointmentBookingFacade(
        user_repo=user_repo,
        doctor_repo=doctor_repo,
        schedule_repo=schedule_repo,
        appointment_repo=appointment_repo,
        notification_service=notification_service,
    )

    app.extensions["db_manager"] = db_manager
    app.extensions["user_repo"] = user_repo
    app.extensions["appointment_repo"] = appointment_repo
    app.extensions["auth_service"] = auth_service
    app.extensions["clinic_service"] = clinic_service
    app.extensions["notification_service"] = notification_service
    app.extensions["booking_facade"] = booking_facade

    # Register API blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(clinic_bp)
    app.register_blueprint(appointment_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(docs_bp)

    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        return response

    @app.get("/api/health")
    def health_check():
        return jsonify({
            "status": "ok",
            "service": AppConfig.APP_TITLE,
            "version": AppConfig.APP_VERSION,
            "database": "sqlite3",
            "swagger_docs": "/apidocs",
        }), 200

    @app.get("/")
    def serve_index():
        if (FRONTEND_DIR / "index.html").exists():
            return send_from_directory(FRONTEND_DIR, "index.html")
        return jsonify({"message": "Clinic Appointment Management System API is running."}), 200

    @app.errorhandler(ClinicAppError)
    def handle_domain_error(err: ClinicAppError):
        return jsonify({"error": err.message}), err.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(err: HTTPException):
        return jsonify({"error": err.description}), err.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(err: Exception):
        return jsonify({"error": f"Internal server error: {str(err)}"}), 500

    return app
