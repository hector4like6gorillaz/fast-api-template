"""
Pydantic schemas for data structures used by the Ensamblador Service.
"""

# Third-party imports
from pydantic import BaseModel


class EnsambladorTriggerPayload(BaseModel):
    """Schema for the payload received by the Ensamblador Service via Pub/Sub."""

    id_solicitud: str