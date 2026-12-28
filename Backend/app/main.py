
"""
SOGR - Stockpile Optimization with Geopolitical Risk
Main FastAPI application entry point.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.api import api_router


# --------------------------------------------------
# 1. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. APPLICATION LIFECYCLE
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("SOGR Backend is starting...")
    logger.info("Environment: %s", settings.ENVIRONMENT)

    yield

    logger.info("SOGR Backend is shutting down...")


# --------------------------------------------------
# 3. CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)


# --------------------------------------------------
# 4. CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# --------------------------------------------------
# 5. API ROUTER INTEGRATION
# --------------------------------------------------

app.include_router(
    api_router,
    prefix="/api/v1"
)

# --------------------------------------------------
# 6. ROOT ENDPOINT
# --------------------------------------------------

@app.get("/", tags=["General"])
async def root():

    return {
        "success": True,
        "message": "Welcome to SOGR Backend API",
        "project": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "status": "running"
    }


# --------------------------------------------------
# 7. HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/health", tags=["General"])
async def health_check():

    return {
        "success": True,
        "status": "healthy",
        "message": "SOGR Backend is working properly."
    }

