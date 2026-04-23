"""
Custom enumerations for user roles for the API.
"""

# Standard library imports
from enum import Enum

__all__ = ["ValidRoles"]


class ValidRoles(str, Enum):
    """
    Enumeration for valid user roles within the system.

    Attributes:
        ADMIN: Represents an administrator with elevated privileges.
        USER: Represents a standard user with regular permissions.
    """

    ADMIN = "admin"
    USER = "user"
