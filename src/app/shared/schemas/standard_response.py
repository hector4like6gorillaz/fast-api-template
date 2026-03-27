"""
Pydantic schema for the standardized API response.

This module defines the `StandardResponse` model, which is the required
return structure for all API endpoints in the application.
"""

# Standard library imports
from typing import Generic, Optional, TypeVar

# Third-party imports
from pydantic.generics import GenericModel

__all__ = ["StandardResponse"]

T = TypeVar("T")


class StandardResponse(GenericModel, Generic[T]):
    """
    Unified API response model for both success and error scenarios.

    This generic model provides a consistent structure for all API responses,
    ensuring that clients can reliably parse the output.

    Attributes:
        code (int): The HTTP status code of the response.
        success (bool): A boolean indicating if the request was successful.
        data (Optional[T]): The payload of the response. Its type is determined
            by the generic TypeVar 'T'. Defaults to None.
        message (str): A user-facing message in Spanish.
    """

    code: int
    success: bool
    data: Optional[T] = None
    message: str
