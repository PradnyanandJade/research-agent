import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResearchSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    research_task_id: uuid.UUID
    title: str | None
    url: str
    snippet: str | None
    source_content: str | None
    domain: str | None
    published_at: datetime | None
    retrieved_at: datetime
    created_at: datetime
    updated_at: datetime
