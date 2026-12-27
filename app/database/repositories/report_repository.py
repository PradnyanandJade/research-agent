import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.report import Report
from app.database.models.research_task import ResearchTask


class ReportRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_user(self, user_id: uuid.UUID) -> list[Report]:
        result = await self.db.scalars(
            select(Report)
            .join(ResearchTask)
            .where(
                Report.user_id == user_id,
                ResearchTask.user_id == user_id,
            )
            .order_by(Report.updated_at.desc())
        )
        return list(result.all())

    async def get_owned(
        self, report_id: uuid.UUID, user_id: uuid.UUID
    ) -> Report | None:
        result = await self.db.execute(
            select(Report)
            .join(ResearchTask)
            .where(
                Report.id == report_id,
                Report.user_id == user_id,
                ResearchTask.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_for_task(
        self, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> Report | None:
        result = await self.db.execute(
            select(Report)
            .join(ResearchTask)
            .where(
                Report.research_task_id == task_id,
                Report.user_id == user_id,
                ResearchTask.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, report: Report) -> Report:
        self.db.add(report)
        await self.db.flush()
        return report

    async def update(self, report: Report) -> Report:
        await self.db.flush()
        return report

    async def delete(self, report: Report) -> None:
        await self.db.delete(report)
        await self.db.flush()
