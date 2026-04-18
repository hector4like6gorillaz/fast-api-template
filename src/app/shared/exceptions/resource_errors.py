"""
Exceptions related to resource state, such as not found or already exists.
"""

from .api_error import APIException

__all__ = [
    "ResourceNotFoundError",
    "DuplicateResourceError",
    "NoDocumentsFoundError",
    "ConflictError",
    "EndpointNotFoundError",
    "MessagingResourceNotFoundError",
    "TopicNotFoundError",
    "SubscriptionNotFoundError",
]


class ResourceNotFoundError(APIException):
    """
    Generic exception for when a requested resource is not found (404).
    """

    status_code = 404
    error_code = "RESOURCE_NOT_FOUND"
    error_message = "El recurso solicitado no fue encontrado."
    id_error: int = 24


class DuplicateResourceError(APIException):
    """
    Exception for when creating a resource that already exists (409).
    """

    status_code = 409
    error_code = "DUPLICATE_RESOURCE"
    error_message = "El recurso que intenta crear ya existe."
    id_error: int = 25


class ConflictError(DuplicateResourceError):
    """
    Alias o variante de error de conflicto (409).
    Agregado para compatibilidad con imports que buscan 'ConflictError'.
    """

    error_code = "CONFLICT_ERROR"
    error_message = "Conflicto en la solicitud del recurso."
    id_error: int = 26


class NoDocumentsFoundError(ResourceNotFoundError):
    """
    Raised when a query that is expected to return documents finds none.
    """

    error_code = "NO_DOCUMENTS_FOUND"
    error_message = "No se encontraron registros de seguimiento para el periodo de tiempo especificado."
    id_error: int = 27


class EndpointNotFoundError(ResourceNotFoundError):
    """
    Raised when an API endpoint itself is not found.
    """

    error_code = "ENDPOINT_NOT_FOUND"
    error_message = "El endpoint solicitado no fue encontrado."
    id_error: int = 28


# =========================================================
# 🔥 NUEVOS ERRORES PARA PUB/SUB (INFRAESTRUCTURA)
# =========================================================


class MessagingResourceNotFoundError(APIException):
    """
    Raised when a messaging resource (topic/subscription) does not exist.
    """

    status_code = 503
    error_code = "MESSAGING_RESOURCE_NOT_FOUND"
    error_message = "El recurso de mensajería no existe o no está disponible."
    id_error: int = 29


class TopicNotFoundError(MessagingResourceNotFoundError):
    """
    Raised when a Pub/Sub topic does not exist.
    """

    error_code = "TOPIC_NOT_FOUND"
    error_message = "El topic de Pub/Sub no existe."
    id_error: int = 30


class SubscriptionNotFoundError(MessagingResourceNotFoundError):
    """
    Raised when a Pub/Sub subscription does not exist.
    """

    error_code = "SUBSCRIPTION_NOT_FOUND"
    error_message = "La suscripción de Pub/Sub no existe."
    id_error: int = 31
