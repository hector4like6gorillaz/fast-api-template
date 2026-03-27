"""
This module defines the abstract base class for all schema definitions.
"""

# Standard library imports
from abc import ABC

# Third-party imports
from pydantic import BaseModel

__all__ = ["Schema"]


class Schema(ABC, BaseModel):
    """
    An abstract base class that combines Pydantic's BaseModel with ABC.

    All Pydantic-based schema classes in the project should inherit from this
    class to ensure a common, enforceable interface.
    """

    pass
