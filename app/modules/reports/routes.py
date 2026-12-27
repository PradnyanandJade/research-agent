from fastapi import APIRouter, HTTPException, Response, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.report import Report
from app.database.repositories.research_task_repository import ResearchTaskRepository
from app.modules.reports.dependencies import OwnedReport
from app.modules.reports.schemas import ReportCreate, ReportRead, ReportUpdate
from app.modules.reports.services import DuplicateTaskReport, ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=list[ReportRead])
async def list_reports(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> list[Report]:
    return await ReportService(db).list_for_user(current_user)


@router.post(
    "",
    response_model=ReportRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_report(
    payload: ReportCreate,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> Report:
    task = await ResearchTaskRepository(db).get_owned(
        payload.research_task_id,
        current_user.id,
    )
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found",
        )

    if await ReportService(db).get_for_task(task.id, current_user):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A report already exists for this research task",
        )

    try:
        return await ReportService(db).create(
            current_user,
            task.id,
            payload.title,
            payload.content,
            payload.format,
        )
    except DuplicateTaskReport as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A report already exists for this research task",
        ) from exc


@router.get("/{report_id}", response_model=ReportRead)
async def get_report(report: OwnedReport) -> Report:
    return report


@router.put("/{report_id}", response_model=ReportRead)
async def update_report(
    payload: ReportUpdate,
    report: OwnedReport,
    db: DatabaseSession,
) -> Report:
    return await ReportService(db).update(
        report,
        payload.title,
        payload.content,
        payload.format,
    )


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_report(
    report: OwnedReport,
    db: DatabaseSession,
) -> Response:
    await ReportService(db).delete(report)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
