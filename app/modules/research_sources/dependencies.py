import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.research_source import ResearchSource
from app.database.repositories.research_source_repository import ResearchSourceRepository


async def get_owned_research_source(
    source_id: uuid.UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> ResearchSource:
    source = await ResearchSourceRepository(db).get_owned(
        source_id,
        current_user.id,
    )
    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research source not found",
        )
    return source


OwnedResearchSource = Annotated[
    ResearchSource,
    Depends(get_owned_research_source),
]
