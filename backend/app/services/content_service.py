"""Service layer for marketing content management."""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.campaign import Campaign
from app.models.content import Content
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError


class CampaignConsistencyError(ValueError):
    """Raised when a campaign is not owned by the content's business."""


def _uuid(value: uuid.UUID | str) -> uuid.UUID:
    return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))


def get_owned_business(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> Business:
    try:
        result = db.execute(select(Business).where(Business.id == _uuid(business_id), Business.user_id == _uuid(user_id)))
        business = result.scalar_one_or_none()
    except (SQLAlchemyError, ValueError) as exc:
        raise ResourceDatabaseError("Business lookup failed") from exc
    if business is None:
        raise ResourceNotFoundError("Business not found")
    return business


def validate_campaign(db: Session, business_id: uuid.UUID, campaign_id: uuid.UUID | None) -> None:
    if campaign_id is None:
        return
    try:
        result = db.execute(select(Campaign).where(Campaign.id == campaign_id, Campaign.business_id == business_id))
        campaign = result.scalar_one_or_none()
    except SQLAlchemyError as exc:
        raise ResourceDatabaseError("Campaign lookup failed") from exc
    if campaign is None:
        raise CampaignConsistencyError("campaign_id must belong to the same business")


def get_content(db: Session, content_id: uuid.UUID | str, user_id: uuid.UUID | str) -> Content:
    try:
        result = db.execute(
            select(Content)
            .join(Business, Content.business_id == Business.id)
            .where(Content.id == _uuid(content_id), Business.user_id == _uuid(user_id))
        )
        content = result.scalar_one_or_none()
    except (SQLAlchemyError, ValueError) as exc:
        raise ResourceDatabaseError("Content lookup failed") from exc
    if content is None:
        raise ResourceNotFoundError("Content not found")
    return content


def create_content(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str, payload: Any) -> Content:
    business = get_owned_business(db, business_id, user_id)
    changes = payload.model_dump(mode="python")
    campaign_id = changes.get("campaign_id")
    validate_campaign(db, business.id, campaign_id)
    try:
        content = Content(business_id=business.id, **changes)
        db.add(content)
        db.commit()
        db.refresh(content)
        return content
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Content creation failed") from exc


def list_content(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> list[Content]:
    business = get_owned_business(db, business_id, user_id)
    try:
        result = db.execute(select(Content).where(Content.business_id == business.id).order_by(Content.created_at.desc()))
        return list(result.scalars().all())
    except SQLAlchemyError as exc:
        raise ResourceDatabaseError("Content listing failed") from exc


def update_content(db: Session, content_id: uuid.UUID | str, user_id: uuid.UUID | str, payload: Any) -> Content:
    content = get_content(db, content_id, user_id)
    changes = payload.model_dump(exclude_unset=True, mode="python")
    if "campaign_id" in changes:
        validate_campaign(db, content.business_id, changes["campaign_id"])
    try:
        for field, value in changes.items():
            setattr(content, field, value)
        db.commit()
        db.refresh(content)
        return content
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Content update failed") from exc


def delete_content(db: Session, content_id: uuid.UUID | str, user_id: uuid.UUID | str) -> None:
    content = get_content(db, content_id, user_id)
    try:
        db.delete(content)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Content deletion failed") from exc
