"""
Custom exception classes for Google Gemini API-related errors.
"""

from .api_error import APIException

__all__ = [
    "GeminiError",
    "GeminiConfigError",
    "GeminiConnectionError",
    "GeminiResponseError",
]


class GeminiError(APIException):
    """Base class for Gemini-related errors."""

    status_code = 502
    error_code = "GEMINI_ERROR"
    error_message = "Ocurrio un error en el servicio de IA."
    id_error: int = 14


class GeminiConfigError(GeminiError):
    """Raised for errors in Gemini service configuration."""

    error_code = "GEMINI_CONFIG_ERROR"
    error_message = "Error en la configuracion del servicio de IA."
    id_error: int = 15


class GeminiConnectionError(GeminiError):
    """Raised when a connection to the Gemini API cannot be established."""

    error_code = "GEMINI_CONNECTION_ERROR"
    error_message = "No se pudo establecer conexion con el servicio de IA."
    id_error: int = 16


class GeminiResponseError(GeminiError):
    """Raised for errors related to the Gemini API response."""

    error_code = "GEMINI_RESPONSE_ERROR"
    error_message = "La respuesta del servicio de IA es inválida o está incompleta."
    id_error: int = 17
