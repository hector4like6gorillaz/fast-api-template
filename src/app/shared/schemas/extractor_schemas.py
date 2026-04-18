"""
Pydantic schemas for data structures used by the Extractor Service.
"""

# Standard library imports

# Third-party imports
from pydantic import BaseModel


class ExtractorTriggerPayload(BaseModel):
    """Schema for the payload received by the Extractor Service via Pub/Sub."""

    id_solicitud: str
    ruta_archivo_entrada: str
