import uuid
import os
import tempfile
from typing import List, Optional

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import Settings
from app.integrations.pubsub import PubSubService
from app.integrations.storage import StorageService
from app.modules.files.model import FileRegistry
from app.modules.files.schemas import FilesUploadedMessage
from app.shared.exceptions.resource_errors import TopicNotFoundError
from app.shared.exceptions.api_error import APIException


class FilesService:
    def __init__(
        self,
        storage: StorageService,
        pubsub: Optional[PubSubService],
        settings: Settings,
        db: AsyncSession,
    ):
        self.storage = storage
        self.pubsub = pubsub
        self.settings = settings
        self.db = db

    # =========================================================
    # 🚀 MAIN USE CASE
    # =========================================================
    async def upload_files(self, files: List[UploadFile]):
        topic_id = self.settings.EXAMPLE_TOPIC_ID

        await self._validate_topic(topic_id)

        folder_id = str(uuid.uuid4())

        uploaded_files = await self._upload_files_to_storage(files, folder_id)

        await self._publish_event(topic_id, folder_id, uploaded_files)

        record = await self._save_to_db(folder_id, uploaded_files)

        return {
            "success": True,
            "folder_id": folder_id,
            "files": uploaded_files,
            "db_record_id": str(record.id),
        }

    # =========================================================
    # 🔥 VALIDATIONS
    # =========================================================
    async def _validate_topic(self, topic_id: str):
        if not topic_id:
            raise APIException(detail="EXAMPLE_TOPIC_ID no está configurado")

        if self.pubsub:
            exists = await self.pubsub.topic_exists(topic_id)
            if not exists:
                raise TopicNotFoundError(
                    detail=f"El topic {topic_id} no existe en Pub/Sub emulator"
                )

    # =========================================================
    # 📤 STORAGE
    # =========================================================
    async def _upload_files_to_storage(self, files: List[UploadFile], folder_id: str):
        uploaded_files = []

        try:
            for file in files:
                filename, ext = os.path.splitext(file.filename)

                unique_name = f"{filename}_{uuid.uuid4()}{ext}"
                object_name = f"vehicles/{folder_id}/{unique_name}"

                with tempfile.NamedTemporaryFile(delete=False) as tmp:
                    content = await file.read()
                    tmp.write(content)
                    tmp_path = tmp.name

                await self.storage.upload_file(object_name, tmp_path)

                uploaded_files.append(object_name)
                os.remove(tmp_path)

        except Exception as e:
            raise APIException(detail=f"Error al subir archivos: {str(e)}")

        return uploaded_files

    # =========================================================
    # 📡 PUBSUB
    # =========================================================
    async def _publish_event(
        self, topic_id: str, folder_id: str, files: List[str]
    ) -> None:
        if self.pubsub and files:
            # Typed contract: see app.modules.files.schemas.FilesUploadedMessage
            # (mirrored by workers -> worker_system.workers.example.schemas).
            message = FilesUploadedMessage(folder_id=folder_id, files=files)
            try:
                await self.pubsub.publish(
                    topic_id=topic_id,
                    message=message.model_dump(mode="json"),
                )
            except Exception as e:
                raise APIException(
                    detail=f"Archivos subidos pero error al publicar en Pub/Sub: {str(e)}"
                )

    # =========================================================
    # 💾 DATABASE
    # =========================================================
    async def _save_to_db(self, folder_id: str, files: List[str]):
        try:
            record = FileRegistry(
                folder_id=folder_id,
                files_names=files,
            )

            self.db.add(record)
            await self.db.commit()
            await self.db.refresh(record)

            return record

        except Exception as e:
            raise APIException(detail=f"Error guardando en BD: {str(e)}")
