
from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.dashboard import router as dashboard_router
from app.api.v1.endpoints.stock import router as stock_router
from app.api.v1.endpoints.redistribution import router as redistribution_router
from app.api.v1.endpoints.transfer import router as transfer_router

api_router = APIRouter()

api_router.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    dashboard_router,
    prefix="/dashboard",
    tags=["Dashboard"]
)

api_router.include_router(
    stock_router,
    prefix="/stock",
    tags=["Stock Records"]
)

api_router.include_router(
    redistribution_router,
    prefix="/redistribution",
    tags=["Redistribution"]
)

api_router.include_router(
    transfer_router,
    prefix="/transfers",
    tags=["Transfer Management"]
)
