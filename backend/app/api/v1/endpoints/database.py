"""Database connectivity endpoint."""

import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db, sanitize_database_error

logger = logging.getLogger("marketflow.database")
router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "/database",
    response_model=None,
    responses={503: {"description": "Database unavailable"}},
)
def database_health(
    db: Session | None = Depends(get_db),
) -> dict[str, str] | JSONResponse:
    """Test the database connection with a simple SELECT 1 query."""
    if db is None:
        logger.warning("Database health check unavailable: missing or invalid configuration")
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "detail": "Database is not configured.",
            },
        )

    try:
        result = db.execute(text("SELECT 1")).scalar_one()
    except Exception as exc:
        logger.error(
            "Database health check failed: exception=%s message=%s",
            type(exc).__name__,
            sanitize_database_error(exc),
        )
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "detail": "Database connection failed.",
            },
        )

    if result == 1:
        return {
            "status": "healthy",
            "service": "MarketFlow database",
        }

    logger.error("Database health check failed: SELECT 1 returned an unexpected result")
    return JSONResponse(
        status_code=503,
        content={
            "status": "error",
            "detail": "Database health check failed.",
        },
    )
