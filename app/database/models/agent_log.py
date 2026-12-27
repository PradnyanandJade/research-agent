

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
    from app.database.models.research_task import ResearchTask

class AgentLog(Base):
    __tablename__ = "agent_logs"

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

    agent_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    execution_status: Mapped[str] = mapped_column(
        String(50), default="pending", nullable=False
    )

    input_data: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    output_data: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    token_usage: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    execution_time_ms: Mapped[int | None] = mapped_column(
        Integer, nullable=True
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

    research_task: Mapped["ResearchTask"] = relationship(
        back_populates="agent_logs"
    )
