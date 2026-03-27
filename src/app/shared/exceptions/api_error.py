"""
Defines the base custom exception for the API.
"""

# Standard library imports
from typing import Any, Optional

__all__ = ["APIException"]


class APIException(Exception):
    """
    Base class for all custom API exceptions.

    This class provides a common structure for all application-specific
    exceptions, ensuring they can be caught and handled consistently by a

    global exception handler.

    Attributes:
        status_code (int): The HTTP status code to be returned to the client.
        error_code (str): A machine-readable error code.
        error_message (str): A user-facing error error_message (should be in Spanish).
        id_error (int): The unique identifier for this error type.
        data (Optional[Any]): Additional data to include in the response.
    """

    status_code: int = 500
    error_code: str = "INTERNAL_SERVER_ERROR"
    error_message: str = "Ocurrio un error interno inesperado en el servidor."
    id_error: int = 1
    data: Optional[Any] = None

    def __init__(
        self, error_message: Optional[str] = None, data: Optional[Any] = None, **kwargs
    ):
        """
        Initializes the APIException.

        Args:
            error_message (Optional[str]): An optional override for the default
                error error_message.
            data (Optional[Any]): Optional data to attach to the exception.
            **kwargs: Allows setting any other class attribute dynamically.
        """
        if error_message:
            self.error_message = error_message
        self.data = data
        for key, value in kwargs.items():
            setattr(self, key, value)
        super().__init__(self.error_message)
