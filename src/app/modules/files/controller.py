from fastapi import APIRouter, Depends, Request, UploadFile, File
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.files.service import FilesService


router = APIRouter(prefix="/files", tags=["Files"])


# =========================================================
# 🧩 DEPENDENCY
# =========================================================
def get_service(request: Request, db: AsyncSession = Depends(get_db)):
    storage = request.app.state.services["storage"]
    pubsub = request.app.state.services.get("pubsub")
    settings = request.app.state.settings

    return FilesService(
        storage=storage,
        pubsub=pubsub,
        settings=settings,
        db=db,
    )


# =========================================================
# 🚀 UPLOAD FILES
# =========================================================
@router.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...),
    service: FilesService = Depends(get_service),
):
    return await service.upload_files(files)
