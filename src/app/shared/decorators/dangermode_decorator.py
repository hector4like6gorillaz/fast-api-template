import logging
from functools import wraps
from typing import Callable

from app.core.settings import Settings
from app.shared.exceptions.development_errors import DangerModeError


def danger_mode_required(func: Callable) -> Callable:
    """
    Decorator for FastAPI endpoints that require DANGER_MODE to be enabled.

    It inspects the keyword arguments of the decorated function for 'settings'
    and 'logger', and checks the `DANGER_MODE` flag. If the flag is not True,
    it raises a `DangerModeError`. It also ensures the endpoint is never run
    in a 'PROD' environment.

    The decorated endpoint MUST have `settings` and `logger` dependencies injected.
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        settings: Settings | None = kwargs.get("settings")
        logger: logging.Logger | None = kwargs.get("logger")

        if not settings or not logger:
            raise RuntimeError(
                "Endpoint decorated with @danger_mode_required must have "
                "'settings' and 'logger' dependencies."
            )

        if settings.config.ENVIRONMENT_NAME.upper() == "PROD":
            logger.critical(
                f"Attempted to access DANGER_MODE endpoint '{func.__name__}' in a PRODUCTION environment. This is strictly forbidden."
            )
            raise DangerModeError(
                error_message=f"### DANGER MODE IS ACTIVE: Endpoint '{func.__name__}' cannot be used in a production environment. ###"
            )

        if not settings.config.DANGER_MODE:
            raise DangerModeError(
                error_message=f"### DANGER MODE IS ACTIVE: Endpoint '{func.__name__}' is only available when DANGER_MODE is enabled. ###"
            )

        logger.warning(
            f"DANGER MODE IS ON. Endpoint '{func.__name__}' IS NOT FOR PRODUCTION OR QA ENVIROMENT"
        )
        return await func(*args, **kwargs)

    return wrapper
