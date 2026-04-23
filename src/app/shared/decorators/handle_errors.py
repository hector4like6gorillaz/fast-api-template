"""
Decorator for handling exceptions in FastAPI endpoints.
"""

# Standard library imports
import logging
from functools import wraps

# Third-party imports
from fastapi.responses import JSONResponse

# First-party imports
from app.shared.exceptions.api_error import APIException
from app.shared.schemas.standard_response import StandardResponse

logger = logging.getLogger(__name__)


def handle_errors(func):
    """
    A decorator that catches and handles APIExceptions, returning a
    standardized JSON response.
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        """
        Wrapper function that executes the decorated function and handles exceptions.
        """
        try:
            return await func(*args, **kwargs)
        except APIException as exc:
            logger.error(
                (
                    f"APIException caught in decorator: {exc.__class__.__name__} - "
                    f"Status: {exc.status_code}, "
                    f"Code: {exc.error_code}, "
                    f"Msg: {exc.error_message}"
                ),
                exc_info=True,
            )
            data = getattr(exc, "data", None)
            return JSONResponse(
                status_code=exc.status_code,
                content=StandardResponse(
                    code=exc.status_code,
                    success=False,
                    message=f"{exc.error_code}: {exc.error_message}",
                    data=data,
                ).model_dump(),
            )
        except Exception as exc:
            logger.exception(
                f"Unhandled exception caught in decorator: {exc.__class__.__name__}"
            )
            return JSONResponse(
                status_code=500,
                content=StandardResponse(
                    code=500,
                    success=False,
                    message="UNEXPECTED_SERVER_ERROR: Ocurrió un error interno inesperado.",
                    data=None,
                ).model_dump(),
            )

    return wrapper
