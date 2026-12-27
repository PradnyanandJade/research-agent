import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.research_source import ResearchSource
from app.database.repositories.research_source_repository import ResearchSourceRepository


class ResearchSourceService:
    def __init__(self, db: AsyncSession):
        self.repository = ResearchSourceRepository(db)

    async def list_for_task(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[ResearchSource]:
        return await self.repository.list_for_task(task_id, user_id)
