from fastapi import APIRouter, Depends
from app.modules.hellow_ia.service import HellowIAService
from app.core.dependencies import get_llm_service
from app.shared.schemas.standard_response import StandardResponse

router = APIRouter(prefix="/hellow-ia", tags=["Hellow"])


def get_service(llm_service=Depends(get_llm_service)):
    return HellowIAService(llm_service)


@router.get("/", response_model=StandardResponse[dict])
async def ai_hellow(llm=Depends(get_llm_service)):
    """Endpoint hellow con IA"""
    service = HellowIAService(llm)
    data = await service.get_hellow_ai()
    return StandardResponse(code=200, success=True, data=data, message="OK")
