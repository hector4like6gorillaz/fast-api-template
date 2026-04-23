from fastapi import APIRouter
from app.modules.hellow.controller import router as hellow_router
from app.modules.hellow_ia.controller import router as hellow_ia_router
from app.modules.pubsub.controller import router as pubsub_router
from app.modules.files.controller import router as files_router
from app.modules.auth.controller import router as auth_router

v1_router = APIRouter(prefix="/api/v1")

v1_router.include_router(hellow_router)
v1_router.include_router(hellow_ia_router)
v1_router.include_router(pubsub_router)
v1_router.include_router(files_router)
v1_router.include_router(auth_router)
