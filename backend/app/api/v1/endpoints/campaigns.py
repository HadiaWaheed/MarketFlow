"""Campaign API endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.schemas.auth import CurrentUserResponse
from app.schemas.campaign import CampaignCreate, CampaignResponse, CampaignUpdate
from app.services.campaign_service import (
    create_campaign,
    delete_campaign,
    get_campaign,
    list_campaigns,
    update_campaign,
)
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError

router = APIRouter(tags=["campaigns"])


def _require_db(db: Session | None) -> Session:
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return db


@router.post("/businesses/{business_id}/campaigns/", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
def create(business_id: uuid.UUID, payload: CampaignCreate, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return create_campaign(db, business_id, current_user.id, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Campaign operation unavailable") from exc


@router.get("/businesses/{business_id}/campaigns/", response_model=list[CampaignResponse])
def list_all(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return list_campaigns(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Campaign operation unavailable") from exc


@router.get("/campaigns/{campaign_id}", response_model=CampaignResponse)
def read(campaign_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return get_campaign(db, campaign_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Campaign not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Campaign operation unavailable") from exc


@router.patch("/campaigns/{campaign_id}", response_model=CampaignResponse)
def patch(campaign_id: uuid.UUID, payload: CampaignUpdate, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return update_campaign(db, campaign_id, current_user.id, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Campaign not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Campaign operation unavailable") from exc


@router.delete("/campaigns/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(campaign_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        delete_campaign(db, campaign_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Campaign not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Campaign operation unavailable") from exc
