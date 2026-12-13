"""Service layer for campaign management."""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.campaign import Campaign
from app.services.core_errors import ResourceDatabaseError, ResourceNotFoundError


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


def get_campaign(db: Session, campaign_id: uuid.UUID | str, user_id: uuid.UUID | str) -> Campaign:
    try:
        result = db.execute(
            select(Campaign)
            .join(Business, Campaign.business_id == Business.id)
            .where(Campaign.id == _uuid(campaign_id), Business.user_id == _uuid(user_id))
        )
        campaign = result.scalar_one_or_none()
    except (SQLAlchemyError, ValueError) as exc:
        raise ResourceDatabaseError("Campaign lookup failed") from exc
    if campaign is None:
        raise ResourceNotFoundError("Campaign not found")
    return campaign


def create_campaign(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str, payload: Any) -> Campaign:
    business = get_owned_business(db, business_id, user_id)
    try:
        campaign = Campaign(business_id=business.id, **payload.model_dump(mode="python"))
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        return campaign
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Campaign creation failed") from exc


def list_campaigns(db: Session, business_id: uuid.UUID | str, user_id: uuid.UUID | str) -> list[Campaign]:
    business = get_owned_business(db, business_id, user_id)
    try:
        result = db.execute(select(Campaign).where(Campaign.business_id == business.id).order_by(Campaign.created_at.desc()))
        return list(result.scalars().all())
    except SQLAlchemyError as exc:
        raise ResourceDatabaseError("Campaign listing failed") from exc


def update_campaign(db: Session, campaign_id: uuid.UUID | str, user_id: uuid.UUID | str, payload: Any) -> Campaign:
    campaign = get_campaign(db, campaign_id, user_id)
    try:
        changes = payload.model_dump(exclude_unset=True, mode="python")
        for field, value in changes.items():
            setattr(campaign, field, value)
        if campaign.end_date and campaign.start_date and campaign.end_date < campaign.start_date:
            raise ValueError("end_date must be on or after start_date")
        db.commit()
        db.refresh(campaign)
        return campaign
    except ValueError as exc:
        db.rollback()
        raise exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Campaign update failed") from exc


def delete_campaign(db: Session, campaign_id: uuid.UUID | str, user_id: uuid.UUID | str) -> None:
    campaign = get_campaign(db, campaign_id, user_id)
    try:
        db.delete(campaign)
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise ResourceDatabaseError("Campaign deletion failed") from exc
