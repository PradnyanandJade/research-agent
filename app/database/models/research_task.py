
# app/database/models/research_task.py

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String, Text, Integer, ForeignKey,
    DateTime, func, Uuid
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.database.models.agent_log import AgentLog
    from app.database.models.conversation import Conversation
    from app.database.models.report import Report
    from app.database.models.research_source import ResearchSource
    from app.database.models.user import User


class ResearchTask(Base):
    __tablename__ = "research_tasks"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("conversations.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    original_query: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    rewritten_query: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    research_plan: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    research_findings: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    analysis: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    review_status: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )

    revision_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50), default="pending", nullable=False, index=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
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

    # ORM relationships
    user: Mapped["User"] = relationship(
        back_populates="research_tasks"
    )

    conversation: Mapped["Conversation | None"] = relationship(
        back_populates="research_tasks"
    )

    sources: Mapped[list["ResearchSource"]] = relationship(
        back_populates="research_task",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    report: Mapped["Report | None"] = relationship(
        back_populates="research_task",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False
    )

    agent_logs: Mapped[list["AgentLog"]] = relationship(
        back_populates="research_task",
        cascade="all, delete-orphan",
        passive_deletes=True
    )
