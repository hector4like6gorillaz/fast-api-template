from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.service import AuthService
from app.modules.auth.schemas import TokenRequest
from app.shared.schemas.standard_response import StandardResponse
from app.shared.decorators import danger_mode_required, handle_errors

from app.core.database import get_db
from app.core.security import is_authenticated


router = APIRouter(prefix="/auth", tags=["Authentication"])


# =========================================================
# 🧩 DEPENDENCY
# =========================================================
def get_service(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> AuthService:
    return AuthService(
        settings=request.app.state.settings,
        db=db,  # 👈 ya listo para futuro
    )


# =========================================================
# 🧪 TOKEN DE PRUEBA
# =========================================================
@router.get(
    "/token",
    summary="Generar token de prueba (solo en DANGER_MODE)",
    response_model=StandardResponse,
)
@danger_mode_required
async def get_test_token(
    service: AuthService = Depends(get_service),
) -> StandardResponse:
    token_data = await service.generate_test_token()

    return StandardResponse(
        code=200,
        success=True,
        data=token_data,
        message="Token de prueba generado.",
    )


# =========================================================
# 🔐 LOGIN AZURE
# =========================================================
@router.post(
    "/login",
    response_model=StandardResponse,
    summary="Login with Azure AD token",
)
@handle_errors
async def login_with_azure(
    payload: TokenRequest,
    service: AuthService = Depends(get_service),
):
    auth_data = await service.login_with_azure(payload.token)

    return StandardResponse(
        code=200,
        success=True,
        data=auth_data,
        message="Usuario autenticado con éxito.",
    )


# =========================================================
# 🔐 Me user
# =========================================================
@router.get(
    "/me",
    response_model=StandardResponse,
    summary="Obtener los datos del usuario autenticado",
)
@handle_errors
async def get_me(
    user=Depends(is_authenticated),
):
    return StandardResponse(
        code=200,
        success=True,
        data=user,
        message="Usuario autenticado",
    )
