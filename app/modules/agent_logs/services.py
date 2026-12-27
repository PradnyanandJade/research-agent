import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.agent_log import AgentLog
from app.database.repositories.agent_log_repository import AgentLogRepository


class AgentLogService:
    def __init__(self, db: AsyncSession):
        self.repository = AgentLogRepository(db)

    async def list_for_task(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[AgentLog]:
        return await self.repository.list_for_task(task_id, user_id)
