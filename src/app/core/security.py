from datetime import datetime, timedelta, timezone
from typing import Optional, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError, ExpiredSignatureError

from app.core.settings import Settings, get_settings
from app.modules.auth.enum.valid_roles import ValidRoles


security = HTTPBearer()


def _require_jwt_secret(settings: Settings) -> str:
    """
    Returns the configured JWT secret or raises a clear 503.

    JWT auth is an optional capability of the template: it is only usable once
    JWT_SECRET_KEY is provided. This avoids an opaque AttributeError on None.
    """
    if not settings.JWT_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Autenticación JWT no configurada (falta JWT_SECRET_KEY).",
        )
    return settings.JWT_SECRET_KEY.get_secret_value()


def create_access_token(
    data: dict,
    settings: Settings,
    expires_delta: Optional[timedelta] = None,
) -> str:
    secret = _require_jwt_secret(settings)
    to_encode = data.copy()

    if expires_delta is None:
        minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES or 1440
        expires_delta = timedelta(minutes=minutes)

    expire = datetime.now(timezone.utc) + expires_delta

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        secret,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_token(token: str, settings: Settings):
    secret = _require_jwt_secret(settings)
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=[settings.JWT_ALGORITHM],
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


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    settings: Settings = Depends(get_settings),
):
    token = credentials.credentials
    return decode_token(token, settings)


def is_authenticated(user=Depends(get_current_user)):
    return user


def has_roles(*roles: ValidRoles) -> Callable:
    def role_checker(user=Depends(get_current_user)):
        user_role = user.get("rol_usuario")

        if not user_role:
            raise HTTPException(status_code=403, detail="No role found")

        try:
            user_role_enum = ValidRoles(user_role)
        except ValueError:
            raise HTTPException(status_code=403, detail="Invalid role")

        if user_role_enum not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")

        return user

    return role_checker


def is_admin(user=Depends(has_roles(ValidRoles.ADMIN))):
    return user


def is_user(user=Depends(has_roles(ValidRoles.USER, ValidRoles.ADMIN))):
    return user
