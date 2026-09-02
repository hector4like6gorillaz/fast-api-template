import logging

import colorlog

_VALID_LEVELS = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}


def _resolve_level() -> int:
    """Read LOG_LEVEL from settings, with a safe INFO fallback."""
    name = "INFO"
    try:
        from app.core.settings import get_settings

        name = (get_settings().LOG_LEVEL or "INFO").upper()
    except Exception:
        name = "INFO"

    if name not in _VALID_LEVELS:
        name = "INFO"

    return getattr(logging, name, logging.INFO)


def get_logger() -> logging.Logger:
    logger = logging.getLogger("app")

    if logger.hasHandlers():
        return logger  # evita duplicados

    level = _resolve_level()
    logger.setLevel(level)

    handler = colorlog.StreamHandler()
    handler.setLevel(level)
    handler.setFormatter(
        colorlog.ColoredFormatter(
            "%(log_color)s%(asctime)s - %(levelname)s - %(message)s",
            log_colors={
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "bold_red",
            },
        )
    )

    logger.addHandler(handler)
    logger.propagate = False

    return logger
