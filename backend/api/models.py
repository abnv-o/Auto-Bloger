from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime

class ArticleSummary(BaseModel):
    id: int
    title: str
    slug: str
    meta_description: Optional[str]
    word_count: Optional[int]
    scheduled_date: Optional[date]
    published_at: Optional[datetime]
    status: str
    pillar_title: Optional[str]
    persona_name: Optional[str]

class ArticleFull(BaseModel):
    id: int
    title: str
    meta_title: Optional[str]
    meta_description: Optional[str]
    slug: str
    article_body: str
    faq: Optional[str]
    internal_links: Optional[str]
    image_suggestions: Optional[str]
    word_count: Optional[int]
    status: str
    scheduled_date: Optional[date]
    published_at: Optional[datetime]
    pillar_title: Optional[str]
    pillar_id: Optional[int]
    persona_name: Optional[str]

class PillarSummary(BaseModel):
    id: int
    pillar_title: str
    pillar_description: Optional[str]
    target_audience: Optional[str]
    estimated_monthly_searches: Optional[int]
    article_count: Optional[int]

class PublishRequest(BaseModel):
    article_id: int

class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None