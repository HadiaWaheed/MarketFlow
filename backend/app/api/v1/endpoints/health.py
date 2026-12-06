"""Health-check endpoint for the MarketFlow API."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return the current health status of the service."""
    return {
        "status": "healthy",
        "service": "MarketFlow API",
    }
