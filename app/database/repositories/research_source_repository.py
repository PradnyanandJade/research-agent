import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.research_source import ResearchSource
from app.database.models.research_task import ResearchTask


class ResearchSourceRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_task(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[ResearchSource]:
        result = await self.db.scalars(
            select(ResearchSource)
            .join(ResearchTask)
            .where(
                ResearchSource.research_task_id == task_id,
                ResearchTask.user_id == user_id,
            )
            .order_by(ResearchSource.created_at.asc())
        )
        return list(result.all())

    async def get_owned(
        self, source_id: uuid.UUID, user_id: uuid.UUID
    ) -> ResearchSource | None:
        result = await self.db.execute(
            select(ResearchSource)
            .join(ResearchTask)
            .where(
                ResearchSource.id == source_id,
                ResearchTask.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def create_many(
        self, sources: list[ResearchSource]
    ) -> list[ResearchSource]:
        self.db.add_all(sources)
        await self.db.flush()
        return sources
