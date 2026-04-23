"""
Exceptions for authentication and authorization failures.
"""

from .api_error import APIException

__all__ = [
    "AuthenticationError",
    "AzureADAuthError",
    "ForbiddenError",
    "PasswordHandlingError",
]


class AuthenticationError(APIException):
    """
    Raised for authentication issues (401).

    This exception is used when a request cannot be authenticated due to
    missing, invalid, or expired credentials (e.g., API key, JWT).
    It corresponds to a 401 Unauthorized HTTP status.
    """

    status_code = 401
    error_code = "AUTHENTICATION_FAILED"
    error_message = "Credenciales de autenticacion inválidas o faltantes."
    id_error: int = 2


class AzureADAuthError(AuthenticationError):
    """
    Raised for errors during Azure Active Directory authentication (401).

    This is a specialization of AuthenticationError for when token validation
    against Azure AD fails.
    """

    error_code: str = "AZURE_AD_AUTH_ERROR"
    error_message: str = "Error de autenticacion con Azure Active Directory."
    id_error: int = 3


class ForbiddenError(APIException):
    """
    Raised for authorization issues (403).

    This exception is used when an authenticated user does not have the
    necessary permissions to perform a specific action.
    It corresponds to a 403 Forbidden HTTP status.
    """

    status_code = 403
    error_code = "FORBIDDEN"
    error_message = "No tiene permiso para realizar esta accion."
    id_error: int = 4


class PasswordHandlingError(AuthenticationError):
    """
    Raised for errors during password hashing or verification.
    """

    status_code = 500
    error_code = "PASSWORD_HANDLING_ERROR"
    error_message = "Error al procesar la contraseña."
    id_error: int = 5
