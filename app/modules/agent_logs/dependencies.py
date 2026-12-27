import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.agent_log import AgentLog
from app.database.repositories.agent_log_repository import AgentLogRepository


async def get_owned_agent_log(
    log_id: uuid.UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> AgentLog:
    log = await AgentLogRepository(db).get_owned(log_id, current_user.id)
    if log is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent log not found",
        )
    return log


OwnedAgentLog = Annotated[AgentLog, Depends(get_owned_agent_log)]
