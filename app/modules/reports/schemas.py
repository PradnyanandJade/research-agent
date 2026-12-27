import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ReportCreate(BaseModel):
    research_task_id: uuid.UUID
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    format: Literal["markdown", "html", "text"] = "markdown"


class ReportUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    format: Literal["markdown", "html", "text"]


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    research_task_id: uuid.UUID
    title: str
    content: str
    format: str
    status: str
    created_at: datetime
    updated_at: datetime
