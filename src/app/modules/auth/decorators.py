# modules/auth/decorators.py

from fastapi import Depends
from .dependencies import get_current_user, require_roles


def Auth(*roles: str):
    if not roles:
        return Depends(get_current_user)

    return Depends(require_roles(*roles))
