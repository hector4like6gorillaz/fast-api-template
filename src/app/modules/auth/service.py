# Standard library imports
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

# Third-party imports
import requests
from jose import JWTError, jwt  # type: ignore
from sqlalchemy.ext.asyncio import AsyncSession

# App imports
from app.core.settings import Settings
from app.modules.auth.enum.valid_roles import ValidRoles
from app.core.security import create_access_token

from app.shared.exceptions import AzureADAuthError
from .schemas import TokenPayload


class AuthService:
    """Service class for authentication-related operations."""

    def __init__(
        self,
        settings: Settings,
        db: AsyncSession,
    ):
        self.settings = settings
        self.db = db  # 👈 listo para futuro uso

    def _verify_token_with_azure(self, token: str) -> Dict[str, Any]:
        try:
            client_id = self.settings.AZURE_CLIENT_ID
            keys_url = self.settings.AZURE_JWKS_KEYS_URL
            issuer_url = self.settings.AZURE_JWKS_URL

            jwks = requests.get(keys_url).json()

            decoded = jwt.decode(
                token,
                jwks,
                algorithms=["RS256"],
                audience=client_id,
                issuer=issuer_url,
            )

            return decoded

        except (requests.RequestException, JWTError) as e:
            raise AzureADAuthError(
                message="El token de Azure AD es inválido o no pudo ser verificado."
            ) from e

    async def login_with_azure(self, token: str) -> Dict[str, Any]:
        claims = self._verify_token_with_azure(token)

        email_azure = claims.get("preferred_username")
        nombre_azure = (
            claims.get("name")
            or f"{claims.get('given_name', '')} {claims.get('family_name', '')}".strip()
        )
        oid_azure = claims.get("oid")

        """
        🔮 LÓGICA FUTURA (cuando exista módulo de usuarios):

        - Buscar usuario en BD por azure_oid o email
        - Validar si está activo (soft delete, status, etc.)
        - Crear usuario si no existe
        - Obtener rol real desde BD

        usuario_db_model = await self.usuarios_service.get_user_by_email(email_azure)

        if not usuario_db_model:
            nuevo_usuario_req = UsuarioCreatePayload(
                azure_oid=oid_azure,
                nombre_usuario=nombre_azure,
                correo_usuario=email_azure,
                area_name="Azure Import",
                rol_usuario=ValidRoles.USER,
                password=None,
            )
            usuario_data = await self.usuarios_service.create_usuario(nuevo_usuario_req)
        else:
            usuario_data = UsuarioData.model_validate(
                usuario_db_model, from_attributes=True
            )

        usuario_db = usuario_data.model_dump(mode="json")
        """

        data_user = {
            "id": "123456789",
            "sub": oid_azure,
            "azure_oid": oid_azure,
            "correo_usuario": email_azure,
            "nombre_usuario": nombre_azure,
            "rol_usuario": ValidRoles.USER.value,
            "area_name": "template",
        }

        access_token = create_access_token(data_user, self.settings)

        minutes = self.settings.ACCESS_TOKEN_EXPIRE_MINUTES or 1440
        exp = datetime.now(timezone.utc) + timedelta(minutes=minutes)

        data_user["exp"] = exp

        #user_response = TokenPayload(**data_user)

        return {
            "token": access_token,
            "token_type": "bearer",
            #"user": user_response.model_dump(mode="json"),
        }

    async def generate_test_token(self) -> Dict[str, Any]:
        """Generates a test token for development purposes."""

        data_user = {
            "sub": "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11",
            "azure_oid": "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11",
            "correo_usuario": "test.user@anaseguros.com.mx",
            "nombre_usuario": "Pruebas Claveteo",
            "rol_usuario": ValidRoles.USER.value,
            "area_name": "template",
        }

        access_token = create_access_token(data_user, self.settings)

        minutes = self.settings.ACCESS_TOKEN_EXPIRE_MINUTES or 1440
        exp = datetime.now(timezone.utc) + timedelta(minutes=minutes)

        data_user["exp"] = exp

        return {
            "token": access_token,
            "token_type": "bearer",
            "user": TokenPayload(**data_user).model_dump(),
        }
