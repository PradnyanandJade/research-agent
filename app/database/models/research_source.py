
# app/database/models/research_source.py

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String, Text, ForeignKey, DateTime, func, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.database.models.research_task import ResearchTask

class ResearchSource(Base):
    __tablename__ = "research_sources"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    research_task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("research_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    url: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    snippet: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    source_content: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    domain: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    research_task: Mapped["ResearchTask"] = relationship(
        back_populates="sources"
    )
