from fastapi import APIRouter, Depends, Request, UploadFile, File
from typing import List
import uuid
import os
import tempfile

from app.modules.files.service import FilesService
from app.shared.exceptions.resource_errors import TopicNotFoundError
from app.shared.exceptions.api_error import APIException
from app.core.settings import get_settings

router = APIRouter(prefix="/files", tags=["Files"])

settings = get_settings()


def get_service(request: Request):
    storage = request.app.state.services["storage"]
    return FilesService(storage)


@router.post("/upload")
async def upload_files(
    request: Request,
    files: List[UploadFile] = File(...),
    service: FilesService = Depends(get_service),
):
    pubsub = request.app.state.services.get("pubsub")

    # =========================================================
    # 🔥 1. VALIDAR TOPIC
    # =========================================================
    topic_id = settings.IMAGES_TOPIC_ID
    if not topic_id:
        raise APIException(detail="IMAGES_TOPIC_ID no está configurado")

    if pubsub:
        exists = await pubsub.topic_exists(topic_id)
        if not exists:
            raise TopicNotFoundError(
                detail=f"El topic {topic_id} no existe en Pub/Sub emulator"
            )

    folder_id = str(uuid.uuid4())
    uploaded_files = []

    # =========================================================
    # 📤 2. SUBIR ARCHIVOS
    # =========================================================
    try:
        for file in files:
            filename, ext = os.path.splitext(file.filename)
            unique_name = f"{filename}_{uuid.uuid4()}{ext}"

            object_name = f"vehicles/{folder_id}/{unique_name}"

            # Guardar temporalmente
            with tempfile.NamedTemporaryFile(delete=False) as tmp:
                content = await file.read()
                tmp.write(content)
                tmp_path = tmp.name

            # Subida al storage
            await service.storage.upload_file(object_name, tmp_path)
            uploaded_files.append(object_name)

            # Limpiar temporal
            os.remove(tmp_path)

    except Exception as e:
        raise APIException(detail=f"Error al subir archivos: {str(e)}")

    # =========================================================
    # 📡 3. PUBLICAR MENSAJE EN PUB/SUB
    # =========================================================
    if pubsub and uploaded_files:
        try:
            await pubsub.publish(
                topic_id=topic_id,
                message={
                    "folder_id": folder_id,
                    "files": uploaded_files,
                },
            )
        except Exception as e:
            raise APIException(
                detail=f"Archivos subidos pero error al publicar en Pub/Sub: {str(e)}"
            )

    return {
        "success": True,
        "folder_id": folder_id,
        "files": uploaded_files,
    }
