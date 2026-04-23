"""
SQLAlchemy model for uploaded files registry
"""

from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid


from app.db.base import Base
from app.db.database_tables import DatabaseTables
from app.core.settings import get_settings


settings = get_settings()


class FileRegistry(Base):
    __tablename__ = DatabaseTables.FILE_REGISTRY
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    folder_id = Column(String, nullable=False)
    files_names = Column(JSONB, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "folder_id": self.folder_id,
            "files_names": self.files_names,
            "created_at": self.created_at,
        }
