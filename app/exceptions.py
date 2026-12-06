class ClinicAppError(Exception):
    """Base domain exception carrying an HTTP status code."""

    status_code = 400

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class ValidationError(ClinicAppError):
    status_code = 400


class AuthenticationError(ClinicAppError):
    status_code = 401


class AuthorizationError(ClinicAppError):
    status_code = 403


class NotFoundError(ClinicAppError):
    status_code = 404


class ConflictError(ClinicAppError):
    status_code = 409
