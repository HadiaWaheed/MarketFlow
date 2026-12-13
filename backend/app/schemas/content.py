"""Pydantic schemas for marketing content."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ContentType = Literal["post", "reel", "story", "video", "article"]
Platform = Literal["Instagram", "Facebook", "LinkedIn", "TikTok", "other"]
ContentStatus = Literal["draft", "scheduled", "published"]


class ContentCreate(BaseModel):
    """Request schema for creating content."""

    model_config = ConfigDict(extra="forbid")

    campaign_id: uuid.UUID | None = None
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)
    content_type: ContentType
    platform: Platform
    status: ContentStatus = "draft"
    scheduled_at: datetime | None = None


class ContentUpdate(BaseModel):
    """Request schema for partial content updates."""

    model_config = ConfigDict(extra="forbid")

    campaign_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    body: str | None = Field(default=None, min_length=1)
    content_type: ContentType | None = None
    platform: Platform | None = None
    status: ContentStatus | None = None
    scheduled_at: datetime | None = None


class ContentResponse(BaseModel):
    """Safe content response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    business_id: uuid.UUID
    campaign_id: uuid.UUID | None
    title: str
    body: str
    content_type: str
    platform: str
    status: str
    scheduled_at: datetime | None
    created_at: datetime
    updated_at: datetime
