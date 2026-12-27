import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_log import AgentLog
from app.database.models.research_task import ResearchTask


class AgentLogRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_task(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[AgentLog]:
        result = await self.db.scalars(
            select(AgentLog)
            .join(ResearchTask)
            .where(
                AgentLog.research_task_id == task_id,
                ResearchTask.user_id == user_id,
            )
            .order_by(AgentLog.created_at.asc())
        )
        return list(result.all())

    async def get_owned(
        self, log_id: uuid.UUID, user_id: uuid.UUID
    ) -> AgentLog | None:
        result = await self.db.execute(
            select(AgentLog)
            .join(ResearchTask)
            .where(
                AgentLog.id == log_id,
                ResearchTask.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def create_many(self, logs: list[AgentLog]) -> list[AgentLog]:
        self.db.add_all(logs)
        await self.db.flush()
        return logs
