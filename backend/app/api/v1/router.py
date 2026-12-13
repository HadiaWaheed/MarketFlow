"""Top-level router for version 1 of the MarketFlow API."""

from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.auth import users_router
from app.api.v1.endpoints.analytics import router as analytics_router
from app.api.v1.endpoints.businesses import router as businesses_router
from app.api.v1.endpoints.campaigns import router as campaigns_router
from app.api.v1.endpoints.content import router as content_router
from app.api.v1.endpoints.database import router as database_router
from app.api.v1.endpoints.health import router as health_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)
api_router.include_router(database_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(businesses_router)
api_router.include_router(campaigns_router)
api_router.include_router(content_router)
api_router.include_router(analytics_router)
