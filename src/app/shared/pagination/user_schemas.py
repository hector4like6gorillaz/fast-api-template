from typing import Optional

from pydantic import BaseModel, Field


__all__ = [
    "PaginationParams",
]


class PaginationParams(BaseModel):
    limit: int = Field(
        default=10,
        ge=1,
        description="Items por página",
    )
    offset: int = Field(
        default=0,
        ge=0,
        description="Offset inicial",
    )
    page: int = Field(
        default=1,
        ge=1,
        description="Pagina actual",
    )
    search: Optional[str] = Field(
        default=None,
        description="Texto de búsqueda",
    )
