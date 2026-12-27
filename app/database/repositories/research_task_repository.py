import uuid

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.research_task import ResearchTask


class ResearchTaskRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_user(self, user_id: uuid.UUID) -> list[ResearchTask]:
        result = await self.db.scalars(
            select(ResearchTask)
            .where(ResearchTask.user_id == user_id)
            .order_by(ResearchTask.created_at.desc())
        )
        return list(result.all())

    async def get_owned(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> ResearchTask | None:
        result = await self.db.execute(
            select(ResearchTask).where(
                ResearchTask.id == task_id,
                ResearchTask.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, task: ResearchTask) -> ResearchTask:
        self.db.add(task)
        await self.db.flush()
        return task

    async def update(self, task: ResearchTask) -> ResearchTask:
        await self.db.flush()
        return task

    async def claim_for_execution(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            update(ResearchTask)
            .where(
                ResearchTask.id == task_id,
                ResearchTask.user_id == user_id,
                ResearchTask.status == "pending",
            )
            .values(
                status="running",
                started_at=func.now(),
                completed_at=None,
                error_message=None,
            )
            .returning(ResearchTask.id)
        )
        claimed = result.scalar_one_or_none() is not None
        await self.db.commit()
        return claimed

    async def delete(self, task: ResearchTask) -> None:
        await self.db.delete(task)
        await self.db.flush()
