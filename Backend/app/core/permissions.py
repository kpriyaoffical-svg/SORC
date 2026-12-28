from fastapi import Depends, HTTPException, status

from app.api.v1.endpoints.auth import get_current_user
from app.models.user import User


def require_role(*allowed_roles: str):
    """
    Restrict an endpoint to users with the specified roles.
    """

    def role_checker(
        current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource."
            )

        return current_user

    return role_checker


# Admin-only access
require_admin = require_role("admin")

# Regional-user-only access
require_regional_user = require_role("regional_user")

# Access for both roles
require_authenticated_user = require_role(
    "admin",
    "regional_user"
)