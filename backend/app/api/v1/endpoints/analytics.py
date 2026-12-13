"""Stored-data business analytics API endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.schemas.analytics import (
    AnalyticsOverviewResponse,
    CampaignAnalyticsResponse,
    ContentAnalyticsResponse,
)
from app.schemas.auth import CurrentUserResponse
from app.services.analytics_service import campaign_analytics, content_analytics, overview
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError

router = APIRouter(tags=["analytics"])


def _require_db(db: Session | None) -> Session:
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return db


@router.get("/businesses/{business_id}/analytics/overview", response_model=AnalyticsOverviewResponse)
def analytics_overview(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return overview(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Analytics unavailable") from exc


@router.get("/businesses/{business_id}/analytics/campaigns", response_model=CampaignAnalyticsResponse)
def analytics_campaigns(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return campaign_analytics(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Analytics unavailable") from exc


@router.get("/businesses/{business_id}/analytics/content", response_model=ContentAnalyticsResponse)
def analytics_content(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return content_analytics(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Analytics unavailable") from exc
