from datetime import datetime, timedelta, timezone
from functools import wraps
import re
import jwt
from flask import g, request
from werkzeug.security import check_password_hash, generate_password_hash

from app.config import AppConfig
from app.exceptions import AuthenticationError, AuthorizationError, ConflictError, NotFoundError, ValidationError

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthService:
    """Handles patient registration, login, JWT token management, and patient profile updates."""

    def __init__(self, user_repo):
        self.user_repo = user_repo

    def register_patient(self, data: dict) -> dict:
        full_name = (data.get("full_name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        phone = (data.get("phone") or "").strip()

        if len(full_name) < 2:
            raise ValidationError("Full name must be at least 2 characters.")
        if not EMAIL_REGEX.match(email):
            raise ValidationError("Please provide a valid email address.")
        if len(password) < 6:
            raise ValidationError("Password must be at least 6 characters.")
        if self.user_repo.get_user_by_email(email):
            raise ConflictError("An account with this email already exists.")

        password_hash = generate_password_hash(password)
        patient = self.user_repo.create_patient_user(
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            phone=phone,
            date_of_birth=(data.get("date_of_birth") or "").strip(),
            gender=(data.get("gender") or "").strip(),
            blood_group=(data.get("blood_group") or "").strip(),
            address=(data.get("address") or "").strip(),
            emergency_contact=(data.get("emergency_contact") or "").strip(),
        )
        token = self.generate_token(patient["user_id"], "patient", patient["email"])
        return {"token": token, "user": self._sanitize_user(patient)}

    def login(self, email: str, password: str) -> dict:
        cleaned_email = (email or "").strip().lower()
        if not cleaned_email or not password:
            raise ValidationError("Email and password are required.")

        user = self.user_repo.get_user_by_email(cleaned_email)
        if not user or not check_password_hash(user["password_hash"], password):
            raise AuthenticationError("Invalid email or password.")
        if not user["is_active"]:
            raise AuthorizationError("This account has been deactivated.")

        token = self.generate_token(user["id"], user["role"], user["email"])
        return {"token": token, "user": self._sanitize_user(user)}

    def get_profile(self, user_id: int) -> dict:
        user = self.user_repo.get_user_by_id(user_id)
        if not user:
            raise NotFoundError("User not found.")
        if user["role"] == "patient":
            return self.user_repo.get_patient_by_user_id(user_id)
        return user

    def update_patient_profile(self, user_id: int, data: dict) -> dict:
        patient = self.user_repo.get_patient_by_user_id(user_id)
        if not patient:
            raise NotFoundError("Patient profile not found.")
        if "full_name" in data and len((data["full_name"] or "").strip()) < 2:
            raise ValidationError("Full name must be at least 2 characters.")
        return self.user_repo.update_patient_profile(user_id, data)

    @staticmethod
    def generate_token(user_id: int, role: str, email: str) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user_id),
            "role": role,
            "email": email,
            "iat": now,
            "exp": now + timedelta(hours=AppConfig.JWT_EXPIRY_HOURS),
        }
        return jwt.encode(payload, AppConfig.SECRET_KEY, algorithm=AppConfig.JWT_ALGORITHM)

    @staticmethod
    def decode_token(token: str) -> dict:
        try:
            return jwt.decode(token, AppConfig.SECRET_KEY, algorithms=[AppConfig.JWT_ALGORITHM])
        except jwt.ExpiredSignatureError as exc:
            raise AuthenticationError("Session token has expired. Please log in again.") from exc
        except jwt.InvalidTokenError as exc:
            raise AuthenticationError("Invalid authentication token.") from exc

    @staticmethod
    def _sanitize_user(user: dict) -> dict:
        return {k: v for k, v in user.items() if k != "password_hash"}


def require_auth(fn):
    """Flask decorator verifying JWT Bearer token and populating flask.g.current_user."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise AuthenticationError("Missing or malformed Authorization Bearer token.")
        token = auth_header.split(" ", 1)[1].strip()
        payload = AuthService.decode_token(token)
        g.current_user = {
            "user_id": int(payload["sub"]),
            "role": payload["role"],
            "email": payload["email"],
        }
        return fn(*args, **kwargs)

    return wrapper


def require_role(*allowed_roles: str):
    """Flask decorator enforcing RBAC after @require_auth."""

    def decorator(fn):
        @wraps(fn)
        @require_auth
        def wrapper(*args, **kwargs):
            if g.current_user["role"] not in allowed_roles:
                raise AuthorizationError(
                    f"Access denied for role '{g.current_user['role']}'. Required: {', '.join(allowed_roles)}."
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator
