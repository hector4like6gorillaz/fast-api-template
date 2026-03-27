"""
This module defines the global exception handlers for the FastAPI application.

These handlers ensure that ALL responses (errors) follow the same structure:
StandardResponse.

Handled cases:
- RequestValidationError (422) -> errores de request (query/body)
- APIException (custom) -> errores controlados del sistema
- HTTPException -> errores nativos de FastAPI (404, etc.)
- Exception -> fallback global (500)
"""

# Standard library imports
import logging

# Third-party imports
from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse

# First-party imports
from app.shared.exceptions import (
    APIException,
    EndpointNotFoundError,
    FormError,
)
from app.shared.schemas.standard_response import StandardResponse


# ==============================================================================
# --- Request Validation Errors (422)
# ==============================================================================
async def request_validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    """
    Handles validation errors triggered by FastAPI/Pydantic.

    Example:
    - Missing required fields
    - Wrong data types
    - Invalid query params

    Returns a standardized 422 response.
    """
    logger: logging.Logger = request.app.state.logger

    error = FormError("Argumentos faltantes o Incorrectos")

    logger.error(
        f"[VALIDATION ERROR] {request.method} {request.url} -> {exc.errors()}",
        exc_info=True,
    )

    return JSONResponse(
        status_code=error.status_code,
        content=StandardResponse(
            code=error.status_code,
            success=False,
            message=f"{error.error_code}: {error.error_message}",
            data={"detail": exc.errors()},
        ).model_dump(),
    )


# ==============================================================================
# --- Custom API Exceptions
# ==============================================================================
async def api_exception_handler(request: Request, exc: APIException):
    """
    Handles all custom exceptions derived from APIException.

    These are intentional, controlled errors from the application:
    - GeminiError
    - DatabaseError
    - PubSubError
    - etc.
    """
    logger: logging.Logger = request.app.state.logger

    logger.error(
        f"[API ERROR] {exc.__class__.__name__} | "
        f"Status={exc.status_code} | Code={exc.error_code} | "
        f"Message={exc.error_message} | Data={exc.data}",
        exc_info=True,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=StandardResponse(
            code=exc.status_code,
            success=False,
            message=f"{exc.error_code}: {exc.error_message}",
            data=exc.data,
        ).model_dump(),
    )


# ==============================================================================
# --- FastAPI HTTP Exceptions (404, etc.)
# ==============================================================================
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Handles native FastAPI HTTP exceptions.

    Special case:
    - 404 → Custom EndpointNotFoundError
    """
    logger: logging.Logger = request.app.state.logger

    # --- Custom 404 ---
    if exc.status_code == 404:
        error = EndpointNotFoundError(
            error_message=f"El endpoint '{request.url.path}' no fue encontrado."
        )

        logger.warning(f"[404 NOT FOUND] {request.method} {request.url}")

        return JSONResponse(
            status_code=error.status_code,
            content=StandardResponse(
                code=error.status_code,
                success=False,
                message=f"{error.error_code}: {error.error_message}",
                data={"detail": "La ruta solicitada no existe en la API."},
            ).model_dump(),
        )

    # --- Other HTTP errors ---
    logger.warning(f"[HTTP ERROR] {exc.status_code} -> {exc.detail} | {request.url}")

    return JSONResponse(
        status_code=exc.status_code,
        content=StandardResponse(
            code=exc.status_code,
            success=False,
            message=f"HTTP_ERROR: {exc.detail}",
            data=None,
        ).model_dump(),
        headers=exc.headers,
    )


# ==============================================================================
# --- Fallback (Unhandled Exceptions)
# ==============================================================================
async def generic_exception_handler(request: Request, exc: Exception):
    """
    Catches ANY unhandled exception.

    This prevents exposing internal errors and guarantees a clean response.
    """
    logger: logging.Logger = request.app.state.logger

    logger.critical(
        f"[UNHANDLED ERROR] {request.method} {request.url} -> {str(exc)}",
        exc_info=True,
    )

    return JSONResponse(
        status_code=500,
        content=StandardResponse(
            code=500,
            success=False,
            message="INTERNAL_SERVER_ERROR: Ocurrió un error inesperado.",
            data=None,
        ).model_dump(),
    )
