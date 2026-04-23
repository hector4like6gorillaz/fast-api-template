from datetime import datetime, timedelta, timezone
from typing import Optional, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError, ExpiredSignatureError

from app.core.settings import get_settings
from app.modules.auth.enum.valid_roles import ValidRoles


security = HTTPBearer()


def create_access_token(
    data: dict,
    settings,
    expires_delta: Optional[timedelta] = None,
) -> str:
    to_encode = data.copy()

    if expires_delta is None:
        minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES or 1440
        expires_delta = timedelta(minutes=minutes)

    expire = datetime.now(timezone.utc) + expires_delta

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_token(token: str, settings):
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY.get_secret_value(),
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
    settings=Depends(get_settings),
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
