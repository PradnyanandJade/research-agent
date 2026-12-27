import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.research_task import ResearchTask
from app.database.repositories.research_task_repository import ResearchTaskRepository


async def get_owned_research_task(
    task_id: uuid.UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> ResearchTask:
    task = await ResearchTaskRepository(db).get_owned(task_id, current_user.id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found",
        )
    return task


OwnedResearchTask = Annotated[
    ResearchTask,
    Depends(get_owned_research_task),
]
