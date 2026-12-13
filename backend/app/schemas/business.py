"""Pydantic schemas for business profiles."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class BusinessCreate(BaseModel):
    """Request schema for creating a business."""

    model_config = ConfigDict(extra="forbid")

    business_name: str = Field(min_length=1, max_length=200)
    industry: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1)
    website_url: HttpUrl | None = None
    target_audience: str = Field(min_length=1)
    location: str | None = Field(default=None, max_length=200)
    products_or_services: str = Field(min_length=1)
    social_links: dict | None = None


class BusinessUpdate(BaseModel):
    """Request schema for partial business updates."""

    model_config = ConfigDict(extra="forbid")

    business_name: str | None = Field(default=None, min_length=1, max_length=200)
    industry: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, min_length=1)
    website_url: HttpUrl | None = None
    target_audience: str | None = Field(default=None, min_length=1)
    location: str | None = Field(default=None, max_length=200)
    products_or_services: str | None = Field(default=None, min_length=1)
    social_links: dict | None = None


class BusinessResponse(BaseModel):
    """Safe public business response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    business_name: str
    industry: str
    description: str
    website_url: str | None
    target_audience: str
    location: str | None
    products_or_services: str
    social_links: dict | None
    created_at: datetime
    updated_at: datetime
