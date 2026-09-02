"""
Auth dependencies for the `auth` module.

The single source of truth for authentication / role guards is
`app.core.security`. This module only re-exports those guards under the names
historically used inside `app.modules.auth`, so both import paths stay valid
without duplicating (and drifting) the JWT logic.
"""

from app.core.security import decode_token, get_current_user, has_roles

# Backwards-compatible alias: `require_roles` is the same guard factory as
# `has_roles` in app.core.security.
require_roles = has_roles

__all__ = ["decode_token", "get_current_user", "has_roles", "require_roles"]
