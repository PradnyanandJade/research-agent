from fastapi import (
    APIRouter,
    BackgroundTasks,
    HTTPException,
    Request,
    Response,
    status,
)

from app.core.config import settings
from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.research_task import ResearchTask
from app.database.repositories.conversation_repository import ConversationRepository
from app.modules.research_tasks.dependencies import OwnedResearchTask
from app.modules.research_tasks.schemas import (
    ResearchTaskCreate,
    ResearchTaskRead,
    ResearchTaskRun,
    ResearchTaskUpdate,
)
from app.modules.research_tasks.services import ResearchTaskService
from app.modules.research_tasks.worker import execute_research_task

router = APIRouter(prefix="/research-tasks", tags=["research tasks"])


@router.get("", response_model=list[ResearchTaskRead])
async def list_research_tasks(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> list[ResearchTask]:
    return await ResearchTaskService(db).list_for_user(current_user)


@router.post(
    "",
    response_model=ResearchTaskRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_research_task(
    payload: ResearchTaskCreate,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> ResearchTask:
    if payload.conversation_id is not None:
        conversation = await ConversationRepository(db).get_owned(
            payload.conversation_id,
            current_user.id,
        )
        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found",
            )

    return await ResearchTaskService(db).create(
        current_user,
        payload.original_query,
        payload.conversation_id,
    )


@router.get("/{task_id}", response_model=ResearchTaskRead)
async def get_research_task(
    task: OwnedResearchTask,
) -> ResearchTask:
    return task


@router.post(
    "/{task_id}/run",
    response_model=ResearchTaskRead,
    status_code=status.HTTP_202_ACCEPTED,
)
async def run_research_task(
    payload: ResearchTaskRun,
    task: OwnedResearchTask,
    background_tasks: BackgroundTasks,
    request: Request,
) -> ResearchTask:
    if task.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending research tasks can be started",
        )
    if not settings.TAVILY_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Research search is unavailable because Tavily is not configured",
        )

    background_tasks.add_task(
        execute_research_task,
        task.id,
        task.user_id,
        payload.provider,
        request.app.state.research_workflows[payload.provider],
    )
    return task


@router.patch("/{task_id}", response_model=ResearchTaskRead)
async def update_research_task(
    payload: ResearchTaskUpdate,
    task: OwnedResearchTask,
    db: DatabaseSession,
) -> ResearchTask:
    if task.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending research tasks can be updated",
        )
    return await ResearchTaskService(db).update(task, payload.original_query)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_research_task(
    task: OwnedResearchTask,
    db: DatabaseSession,
) -> Response:
    if task.status == "running":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A running research task cannot be deleted",
        )
    await ResearchTaskService(db).delete(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
