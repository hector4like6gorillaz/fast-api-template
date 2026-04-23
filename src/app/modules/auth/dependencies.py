from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError, ExpiredSignatureError
from backend.src.app.modules.auth.enum.valid_roles import ValidRoles
from typing import Callable

from app.core.settings import get_settings

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    settings=Depends(get_settings),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.config.JWT_SECRET_KEY.get_secret_value(),
            algorithms=[settings.config.JWT_ALGORITHM],
        )

        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado",
        )

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )


def require_roles(*roles: ValidRoles) -> Callable:
    def role_checker(user=Depends(get_current_user)):
        user_role = user.get("rol_usuario")

        if not user_role:
            raise HTTPException(status_code=403, detail="No role found")

        try:
            user_role_enum = ValidRoles(user_role)
        except ValueError:
            raise HTTPException(status_code=403, detail="Invalid role in token")

        if user_role_enum not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")

        return user

    return role_checker
