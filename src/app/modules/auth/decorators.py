"""
Convenience `Depends()` wrappers around the canonical auth guards in
`app.core.security`. Kept as a small ergonomic helper for future modules.
"""

from fastapi import Depends

from app.core.security import get_current_user, has_roles
from app.modules.auth.enum.valid_roles import ValidRoles


def Auth(*roles: "str | ValidRoles"):
    """
    Usage:
        @router.get("/x", dependencies=[Auth()])          # any authenticated user
        @router.get("/y", dependencies=[Auth("admin")])   # role-restricted
    """
    if not roles:
        return Depends(get_current_user)

    coerced = tuple(r if isinstance(r, ValidRoles) else ValidRoles(r) for r in roles)
    return Depends(has_roles(*coerced))
