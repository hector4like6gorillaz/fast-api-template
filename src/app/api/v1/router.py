from fastapi import APIRouter
from app.modules.hellow.controller import router as hellow_router

v1_router = APIRouter(prefix="/api/v1")

v1_router.include_router(hellow_router)
