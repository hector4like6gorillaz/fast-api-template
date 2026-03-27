"""
Exceptions for internal server-side failures.
"""

from .api_error import APIException

__all__ = ["DataIntegrityError", "ServiceUnavailableError"]


class ServiceUnavailableError(APIException):
    """
    Exception for when a service is not ready or has failed.
    """

    status_code = 503
    error_code = "SERVICE_UNAVAILABLE"
    error_message = "El servicio no está disponible en este momento. Por favor, intente de nuevo más tarde."
    id_error: int = 29


class DataIntegrityError(APIException):
    """
    Raised for data integrity issues (500).

    Used when data fails validation against its schema, indicating
    corruption or inconsistency.
    """

    status_code = 500
    error_code = "DATA_INTEGRITY_ERROR"
    error_message = "Se encontro una inconsistencia en los datos del sistema. El equipo ha sido notificado."
    id_error: int = 30
