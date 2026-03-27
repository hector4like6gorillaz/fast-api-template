"""
Exceptions for validation and semantic errors in requests.
"""

from typing import Any

from .api_error import APIException

__all__ = [
    "UnprocessableEntityError",
    "InvalidUserDataError",
    "FormError",
    "InvalidTypeFileError",
    "InvalidRouteFormatFileError",
    "InvalidDateRangeError",
    "PastDateError",
    "InvalidDateFormatError",
    "ConfigurationError",
    "EnvironmentConfigurationError",
    "PaginationFormatError",
]


class UnprocessableEntityError(APIException):
    """
    Raised for well-formed requests with semantic errors (422).

    This corresponds to a 422 Unprocessable Entity HTTP status and serves as a
    base for more specific validation-style errors.
    """

    status_code = 422
    error_code = "UNPROCESSABLE_ENTITY"
    error_message = "La solicitud no pudo ser procesada debido a errores semánticos."
    id_error: int = 36


class InvalidUserDataError(UnprocessableEntityError):
    """
    Raised when user data from the database fails schema validation.
    """

    error_code = "INVALID_USER_DATA"
    error_message = "Se encontro una inconsistencia en los datos del usuario. Por favor, contacte a soporte."
    id_error: int = 37


class FormError(UnprocessableEntityError):
    """
    Exception raised for errors in form data (e.g., missing fields).
    """

    error_code = "FORM_DATA_ERROR"
    error_message = "Argumentos faltantes o Incorrectos"
    id_error: int = 38

    def __init__(self, error_message: str, data: Any = None):
        """
        Initializes the FormError exception.
        """
        super().__init__(error_message=error_message, data=data)


class InvalidTypeFileError(UnprocessableEntityError):
    """Raised when a file route has an incorrect file extension."""

    error_code = "INVALID_FILE_TYPE"
    error_message = "Una o más rutas de archivo tienen una extension incorrecta."
    id_error: int = 39


class InvalidRouteFormatFileError(UnprocessableEntityError):
    """Raised when a file route does not match the expected directory structure."""

    error_code = "INVALID_FILE_ROUTE"
    error_message = (
        "Una o más rutas de archivo no siguen la estructura de directorio requerida."
    )
    id_error: int = 40


class InvalidDateRangeError(UnprocessableEntityError):
    """Raised when the start date is not less than the end date."""

    error_code = "INVALID_DATE_RANGE"
    error_message = "La fecha de inicio no puede ser mayor o igual que la fecha de fin."
    id_error: int = 41


class PastDateError(UnprocessableEntityError):
    """Raised when the start date is not less than today's date."""

    error_code = "PAST_DATE_ERROR"
    error_message = "La fecha de inicio no puede ser posterior a la fecha actual."
    id_error: int = 42


class InvalidDateFormatError(UnprocessableEntityError):
    """Raised when a date string does not match the expected format."""

    error_code = "INVALID_DATE_FORMAT"
    error_message = "El formato de la fecha es inválido. Use YYYY-MM-DD."
    id_error: int = 43


class ConfigurationError(APIException):
    """
    Raised when a service or the application encounters a configuration error.

    This indicates a server-side misconfiguration that prevents a component
    from functioning correctly. It corresponds to a 500 Internal Server Error.
    """

    status_code = 500
    error_code = "CONFIGURATION_ERROR"
    error_message = (
        "Error de configuracion interna. Contacte al administrador del sistema."
    )
    id_error: int = 44


class EnvironmentConfigurationError(ConfigurationError):
    """
    Raised when essential environment variables are missing.

    This is a fatal error that prevents the application component from starting,
    as it indicates a critical misconfiguration in the deployment environment.
    """

    error_code = "ENVIRONMENT_CONFIGURATION_ERROR"
    id_error: int = 45

    def __init__(self, missing_vars: list[str]):
        """
        Initializes the error with a detailed message.

        Args:
            missing_vars: A list of the names of the missing environment variables.
        """
        message = (
            "La configuracion del entorno es inválida. "
            f"Las siguientes variables de entorno requeridas no están configuradas: {', '.join(missing_vars)}"
        )
        super().__init__(
            error_message=message, data={"missing_variables": missing_vars}
        )


class PaginationFormatError(UnprocessableEntityError):
    """
    Exception raised for errors in pagination data (e.g., missing fields).
    """

    error_code = "PAGINATION_FORMAT_ERROR"
    error_message = "Error al momento de Formatear la respuesta en paginaciones."
    id_error: int = 46

    def __init__(self, data: Any = None):
        """
        Initializes the PaginationFormatError exception.
        """
        super().__init__(data=data)
