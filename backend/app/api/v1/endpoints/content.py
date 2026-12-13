"""Content API endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.schemas.auth import CurrentUserResponse
from app.schemas.content import ContentCreate, ContentResponse, ContentUpdate
from app.services.content_service import (
    CampaignConsistencyError,
    create_content,
    delete_content,
    get_content,
    list_content,
    update_content,
)
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError

router = APIRouter(tags=["content"])


def _require_db(db: Session | None) -> Session:
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return db


@router.post("/businesses/{business_id}/content/", response_model=ContentResponse, status_code=status.HTTP_201_CREATED)
def create(business_id: uuid.UUID, payload: ContentCreate, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return create_content(db, business_id, current_user.id, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except CampaignConsistencyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Content operation unavailable") from exc


@router.get("/businesses/{business_id}/content/", response_model=list[ContentResponse])
def list_all(business_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return list_content(db, business_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Content operation unavailable") from exc


@router.get("/content/{content_id}", response_model=ContentResponse)
def read(content_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return get_content(db, content_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Content not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Content operation unavailable") from exc


@router.patch("/content/{content_id}", response_model=ContentResponse)
def patch(content_id: uuid.UUID, payload: ContentUpdate, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        return update_content(db, content_id, current_user.id, payload)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Content not found") from exc
    except CampaignConsistencyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Content operation unavailable") from exc


@router.delete("/content/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(content_id: uuid.UUID, current_user: CurrentUserResponse = Depends(get_current_user), db: Session | None = Depends(get_db)):
    db = _require_db(db)
    try:
        delete_content(db, content_id, current_user.id)
    except ResourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Content not found") from exc
    except ResourceDatabaseError as exc:
        raise HTTPException(status_code=503, detail="Content operation unavailable") from exc
