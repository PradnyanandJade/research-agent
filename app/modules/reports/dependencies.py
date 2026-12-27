import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DatabaseSession
from app.database.models.report import Report
from app.database.repositories.report_repository import ReportRepository


async def get_owned_report(
    report_id: uuid.UUID,
    db: DatabaseSession,
    current_user: CurrentUser,
) -> Report:
    report = await ReportRepository(db).get_owned(report_id, current_user.id)
    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )
    return report


OwnedReport = Annotated[Report, Depends(get_owned_report)]
