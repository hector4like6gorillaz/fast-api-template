"""
Exceptions for development and debugging purposes.
"""

from app.shared.exceptions.authentication_errors import ForbiddenError

__all__ = ["DangerModeError"]


class DangerModeError(ForbiddenError):
    """
    Raised when an endpoint is accessed that requires DANGER_MODE to be enabled.

    This error indicates that a feature or endpoint is restricted to development
    or testing environments only.
    """

    error_code = "DANGER_MODE_DISABLED"
    error_message = "This endpoint is only available when DANGER_MODE is enabled."
    id_error: int = 46
