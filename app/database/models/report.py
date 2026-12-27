
# app/database/models/report.py

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String, Text, ForeignKey, DateTime,
    func, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.database.models.research_task import ResearchTask
    from app.database.models.user import User


class Report(Base):
    __tablename__ = "reports"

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

    research_task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("research_tasks.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    title: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    format: Mapped[str] = mapped_column(
        String(30), default="markdown", nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="saved", nullable=False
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

    user: Mapped["User"] = relationship(
        back_populates="reports"
    )

    research_task: Mapped["ResearchTask"] = relationship(
        back_populates="report"
    )
