import logging
from functools import wraps
from typing import Callable

from app.core.settings import Settings, get_settings
from app.utils.logger import get_logger
from app.shared.exceptions.development_errors import DangerModeError


def danger_mode_required(func: Callable) -> Callable:
    """
    Guards a FastAPI endpoint so it only runs when ``DANGER_MODE`` is enabled and
    the environment is not production.

    ``settings`` and ``logger`` are resolved from the application defaults
    (``get_settings()`` / ``get_logger()``). They can still be overridden by
    passing them as keyword arguments (e.g. injected via FastAPI ``Depends``),
    which keeps this decorator usable from both plain and DI-style endpoints.
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        settings: Settings = kwargs.get("settings") or get_settings()
        logger: logging.Logger = kwargs.get("logger") or get_logger()

        if settings.ENVIRONMENT_NAME.upper() == "PROD":
            logger.critical(
                f"Attempted to access DANGER_MODE endpoint '{func.__name__}' "
                f"in a PRODUCTION environment. This is strictly forbidden."
            )
            raise DangerModeError(
                error_message=(
                    f"### DANGER MODE: Endpoint '{func.__name__}' cannot be used "
                    f"in a production environment. ###"
                )
            )

        if not settings.DANGER_MODE:
            raise DangerModeError(
                error_message=(
                    f"### Endpoint '{func.__name__}' is only available when "
                    f"DANGER_MODE is enabled. ###"
                )
            )

        logger.warning(
            f"DANGER MODE IS ON. Endpoint '{func.__name__}' IS NOT FOR "
            f"PRODUCTION OR QA ENVIRONMENTS"
        )
        return await func(*args, **kwargs)

    return wrapper
