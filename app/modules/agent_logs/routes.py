from fastapi import APIRouter

from app.core.dependencies import DatabaseSession
from app.database.models.agent_log import AgentLog
from app.modules.agent_logs.dependencies import OwnedAgentLog
from app.modules.agent_logs.schemas import AgentLogRead
from app.modules.agent_logs.services import AgentLogService
from app.modules.research_tasks.dependencies import OwnedResearchTask

router = APIRouter(tags=["agent logs"])
log_router = APIRouter(prefix="/agent-logs")
task_log_router = APIRouter(prefix="/research-tasks")


@log_router.get("/{log_id}", response_model=AgentLogRead)
async def get_agent_log(log: OwnedAgentLog) -> AgentLog:
    return log


@task_log_router.get("/{task_id}/agent-logs", response_model=list[AgentLogRead])
async def list_agent_logs(
    task: OwnedResearchTask,
    db: DatabaseSession,
) -> list[AgentLog]:
    return await AgentLogService(db).list_for_task(
        task.id,
        task.user_id,
    )


router.include_router(log_router)
router.include_router(task_log_router)
