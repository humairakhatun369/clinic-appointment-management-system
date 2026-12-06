import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class AppConfig:
    """Centralized configuration for the Clinic Appointment Management System."""

    SECRET_KEY = os.environ.get("CAMS_SECRET_KEY", "cams-dev-secret-key-change-in-prod-2026")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRY_HOURS = 12
    DEFAULT_DB_PATH = str(BASE_DIR / "instance" / "clinic.db")
    APP_TITLE = "Clinic Appointment Management System (CAMS)"
    APP_VERSION = "1.0.0"
