"""Pydantic schemas for campaigns."""

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

CampaignStatus = Literal["draft", "active", "paused", "completed"]


class CampaignCreate(BaseModel):
    """Request schema for creating a campaign."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    campaign_type: str = Field(min_length=1, max_length=100)
    objective: str = Field(min_length=1)
    target_audience: str = Field(min_length=1)
    budget: float | None = Field(default=None, ge=0)
    start_date: date | None = None
    end_date: date | None = None
    status: CampaignStatus = "draft"

    @model_validator(mode="after")
    def validate_dates(self) -> "CampaignCreate":
        """Require end_date to follow start_date when both are supplied."""
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class CampaignUpdate(BaseModel):
    """Request schema for partial campaign updates."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1)
    campaign_type: str | None = Field(default=None, min_length=1, max_length=100)
    objective: str | None = Field(default=None, min_length=1)
    target_audience: str | None = Field(default=None, min_length=1)
    budget: float | None = Field(default=None, ge=0)
    start_date: date | None = None
    end_date: date | None = None
    status: CampaignStatus | None = None

    @model_validator(mode="after")
    def validate_supplied_dates(self) -> "CampaignUpdate":
        """Ensure end_date follows start_date for supplied dates."""
        if self.start_date is not None and self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class CampaignResponse(BaseModel):
    """Safe campaign response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    business_id: uuid.UUID
    name: str
    description: str
    campaign_type: str
    objective: str
    target_audience: str
    budget: float | None
    start_date: date | None
    end_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime
