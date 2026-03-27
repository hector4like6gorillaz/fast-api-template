"""
Abstract base class for defining prompts for the Gemini model.
"""

# Standard library imports
from abc import ABC, abstractmethod
from typing import Optional, Type

# First-party imports
from app.shared.llm.schema import Schema

__all__ = ["Prompt"]


class Prompt(ABC):
    """
    An abstract base class for prompt definitions.

    This class defines the interface that all prompt classes must implement,
    ensuring they provide both the prompt text and a temperature setting for
    the generative model.
    """

    @property
    @abstractmethod
    def prompt_code(self) -> str:
        """
        Returns unique code setting for the model, this is for tracking and logs implementations.
        """
        pass

    @property
    @abstractmethod
    def prompt_text(self) -> str:
        """
        Returns the main text of the prompt.

        This text contains the instructions for the language model.
        """
        pass

    @property
    @abstractmethod
    def temperature_value(self) -> float:
        """
        Returns the temperature setting for the model.

        A lower value (e.g., 0.1) results in more deterministic, less creative
        output, while a higher value increases randomness.
        """
        pass

    @property
    def seed_value(self) -> Optional[int]:
        """
        Returns the Seed value setting for the model.

        A lower value (e.g., 0.1) results in more deterministic, less creative
        output, while a higher value increases randomness.
        """
        pass

    @property
    def schema_class(self) -> Optional[Type[Schema]]:
        """
        Returns the Pydantic schema class for the expected response.
        If provided, the Gemini response will be parsed into this schema.
        """
        return None
