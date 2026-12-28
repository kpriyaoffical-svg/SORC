from fastapi import APIRouter, Depends

from app.models.user import User
from app.core.permissions import (
    require_admin,
    require_regional_user,
    require_authenticated_user
)

router = APIRouter()


# Accessible only to Admin
@router.get("/admin")
def admin_dashboard(
    current_user: User = Depends(require_admin)
):
    return {
        "message": "Welcome to the Admin Dashboard",
        "user": current_user.full_name,
        "role": current_user.role
    }


# Accessible only to Regional User
@router.get("/regional")
def regional_dashboard(
    current_user: User = Depends(require_regional_user)
):
    return {
        "message": "Welcome to the Regional User Dashboard",
        "user": current_user.full_name,
        "role": current_user.role,
        "region_id": current_user.region_id
    }


# Accessible to both roles
@router.get("/overview")
def dashboard_overview(
    current_user: User = Depends(require_authenticated_user)
):
    return {
        "message": "Welcome to SOGR Dashboard",
        "user": current_user.full_name,
        "role": current_user.role
    }