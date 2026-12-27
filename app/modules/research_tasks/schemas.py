import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ResearchTaskCreate(BaseModel):
    original_query: str = Field(min_length=1, max_length=10_000)
    conversation_id: uuid.UUID | None = None


class ResearchTaskUpdate(BaseModel):
    original_query: str = Field(min_length=1, max_length=10_000)


class ResearchTaskRun(BaseModel):
    provider: Literal["openai", "groq"] = "openai"


class ResearchTaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    conversation_id: uuid.UUID | None
    original_query: str
    rewritten_query: str | None
    research_plan: dict[str, Any] | None
    research_findings: dict[str, Any] | None
    analysis: str | None
    review_status: str | None
    revision_count: int
    status: str
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime
