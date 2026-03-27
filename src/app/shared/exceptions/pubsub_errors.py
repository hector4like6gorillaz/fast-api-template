"""
Custom exception classes for Google Cloud Pub/Sub errors.
"""

from .api_error import APIException

__all__ = ["PubSubError", "PubSubConfigError", "PubSubPublishError"]


class PubSubError(APIException):
    """Base class for Pub/Sub related errors."""

    status_code = 500
    error_code = "PUBSUB_ERROR"
    error_message = "Ocurrio un error con el servicio de mensajeria."
    id_error: int = 21


class PubSubConfigError(PubSubError):
    """Raised for errors in Pub/Sub service configuration."""

    error_code = "PUBSUB_CONFIG_ERROR"
    error_message = "Error en la configuracion del servicio de mensajeria."
    id_error: int = 22


class PubSubPublishError(PubSubError):
    """Raised when publishing a message to a Pub/Sub topic fails."""

    error_code = "PUBSUB_PUBLISH_ERROR"
    error_message = "No se pudo publicar el mensaje."
    id_error: int = 23
