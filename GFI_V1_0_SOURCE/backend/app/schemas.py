from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl

class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=500)
    summary: str | None = None
    category: str = "other"
    country_code: str | None = Field(default=None, min_length=2, max_length=2)
    region: str | None = None
    source_url: str | None = None
    published_at: datetime | None = None
    verification_status: str = "unverified"
    raw_metadata: dict = {}

class PredictionCreate(BaseModel):
    event_type: str
    country_code: str | None = None
    horizon: str
    probability: float | None = Field(default=None, ge=0, le=1)
    impact_level: str = "unknown"
    confidence_level: str = "unassessed"
    status: str = "research"
    explanation: str | None = None
    model_version: str = "untrained"
    valid_until: datetime | None = None
