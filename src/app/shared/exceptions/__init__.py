"""
Centralized export of all custom exceptions.

This allows importing from:
    from app.shared.exceptions import APIException
"""

from .api_error import APIException

# opcionales (los que sí uses en el template)
from .validation_errors import (
    ConfigurationError,
    EnvironmentConfigurationError,
    FormError,
    PaginationFormatError,
)

from .resource_errors import (
    ConflictError,
    DuplicateResourceError,
    EndpointNotFoundError,
    NoDocumentsFoundError,
    ResourceNotFoundError,
)

from .gemini_errors import (
    GeminiError,
    GeminiConfigError,
    GeminiResponseError,
)

from .pubsub_errors import (
    PubSubError,
    PubSubConfigError,
    PubSubPublishError,
)

from .server_errors import (
    ServiceUnavailableError,
)

from .authentication_errors import (
    AuthenticationError,
    AzureADAuthError,
    ForbiddenError,
    PasswordHandlingError,
)

__all__ = [
    "APIException",
    "ConfigurationError",
    "EnvironmentConfigurationError",
    "FormError",
    "PaginationFormatError",
    "GeminiError",
    "GeminiConfigError",
    "GeminiResponseError",
    "PubSubError",
    "PubSubConfigError",
    "PubSubPublishError",
    "ServiceUnavailableError",
    "ConflictError",
    "DuplicateResourceError",
    "EndpointNotFoundError",
    "NoDocumentsFoundError",
    "ResourceNotFoundError",
    "AuthenticationError",
    "AzureADAuthError",
    "ForbiddenError",
    "PasswordHandlingError",
]
