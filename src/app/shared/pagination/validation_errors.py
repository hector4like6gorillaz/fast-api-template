"""
Exceptions for validation and semantic errors in requests.
"""

from typing import Any

from app.shared.exceptions import APIException

__all__ = [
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
