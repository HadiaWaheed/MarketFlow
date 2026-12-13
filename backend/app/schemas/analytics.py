"""Pydantic schemas for stored-data analytics."""

from pydantic import BaseModel


class AnalyticsOverviewResponse(BaseModel):
    """High-level campaign and content counts."""

    total_campaigns: int
    active_campaigns: int
    completed_campaigns: int
    total_content_items: int
    draft_content: int
    scheduled_content: int
    published_content: int


class CampaignAnalyticsResponse(BaseModel):
    """Campaign counts grouped by status."""

    total_campaigns: int
    counts_by_status: dict[str, int]


class ContentAnalyticsResponse(BaseModel):
    """Content counts grouped by platform and content type."""

    total_content_items: int
    counts_by_platform: dict[str, int]
    counts_by_type: dict[str, int]
