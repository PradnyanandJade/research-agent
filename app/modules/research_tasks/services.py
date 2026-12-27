import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.research_task import ResearchTask
from app.database.models.user import User
from app.database.repositories.research_task_repository import ResearchTaskRepository


class ResearchTaskService:
    def __init__(self, db: AsyncSession):
        self.repository = ResearchTaskRepository(db)
        self.db = db

    async def list_for_user(self, user: User) -> list[ResearchTask]:
        return await self.repository.list_for_user(user.id)

    async def create(
        self,
        user: User,
        original_query: str,
        conversation_id: uuid.UUID | None,
    ) -> ResearchTask:
        task = ResearchTask(
            user_id=user.id,
            original_query=original_query,
            conversation_id=conversation_id,
        )
        await self.repository.create(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def update(
        self,
        task: ResearchTask,
        original_query: str,
    ) -> ResearchTask:
        task.original_query = original_query
        await self.repository.update(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete(self, task: ResearchTask) -> None:
        await self.repository.delete(task)
        await self.db.commit()
