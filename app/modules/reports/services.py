import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.report import Report
from app.database.models.user import User
from app.database.repositories.report_repository import ReportRepository


class DuplicateTaskReport(Exception):
    pass


class ReportService:
    def __init__(self, db: AsyncSession):
        self.repository = ReportRepository(db)
        self.db = db

    async def list_for_user(self, user: User) -> list[Report]:
        return await self.repository.list_for_user(user.id)

    async def get_for_task(
        self, task_id: uuid.UUID, user: User
    ) -> Report | None:
        return await self.repository.get_for_task(task_id, user.id)

    async def create(
        self,
        user: User,
        task_id: uuid.UUID,
        title: str,
        content: str,
        format: str,
    ) -> Report:
        report = Report(
            user_id=user.id,
            research_task_id=task_id,
            title=title,
            content=content,
            format=format,
        )
        try:
            await self.repository.create(report)
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            if await self.repository.get_for_task(task_id, user.id) is not None:
                raise DuplicateTaskReport from exc
            raise
        await self.db.refresh(report)
        return report

    async def update(
        self,
        report: Report,
        title: str,
        content: str,
        format: str,
    ) -> Report:
        report.title = title
        report.content = content
        report.format = format
        await self.repository.update(report)
        await self.db.commit()
        await self.db.refresh(report)
        return report

    async def delete(self, report: Report) -> None:
        await self.repository.delete(report)
        await self.db.commit()
