class AppError(Exception):
    """Base for errors the API turns into a JSON response."""
    status_code = 500
    code = "internal_error"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFound(AppError):
    status_code = 404
    code = "not_found"


class Conflict(AppError):
    status_code = 409
    code = "conflict"


class InvalidRequest(AppError):
    status_code = 400
    code = "invalid_request"


class ExternalServiceError(AppError):
    status_code = 502
    code = "upstream_error"
