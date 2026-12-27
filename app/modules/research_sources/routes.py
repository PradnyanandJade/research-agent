from fastapi import APIRouter

from app.core.dependencies import DatabaseSession
from app.database.models.research_source import ResearchSource
from app.modules.research_sources.dependencies import OwnedResearchSource
from app.modules.research_sources.schemas import ResearchSourceRead
from app.modules.research_sources.services import ResearchSourceService
from app.modules.research_tasks.dependencies import OwnedResearchTask

router = APIRouter(tags=["research sources"])
source_router = APIRouter(prefix="/research-sources")
task_source_router = APIRouter(prefix="/research-tasks")


@source_router.get("/{source_id}", response_model=ResearchSourceRead)
async def get_research_source(
    source: OwnedResearchSource,
) -> ResearchSource:
    return source


@task_source_router.get(
    "/{task_id}/sources",
    response_model=list[ResearchSourceRead],
)
async def list_research_sources(
    task: OwnedResearchTask,
    db: DatabaseSession,
) -> list[ResearchSource]:
    return await ResearchSourceService(db).list_for_task(
        task.id,
        task.user_id,
    )


router.include_router(source_router)
router.include_router(task_source_router)
