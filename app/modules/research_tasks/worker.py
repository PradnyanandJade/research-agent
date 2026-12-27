import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from langchain_core.runnables import Runnable

from app.database.models.agent_log import AgentLog
from app.database.models.message import Message
from app.database.models.report import Report
from app.database.models.research_source import ResearchSource
from app.database.repositories.agent_log_repository import AgentLogRepository
from app.database.repositories.message_repository import MessageRepository
from app.database.repositories.report_repository import ReportRepository
from app.database.repositories.research_source_repository import (
    ResearchSourceRepository,
)
from app.database.repositories.research_task_repository import ResearchTaskRepository
from app.database.session import AsyncSessionLocal
from app.ai.graph.state import ResearchState

logger = logging.getLogger(__name__)


def _parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


async def _mark_failed(
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    error_message: str,
) -> None:
    async with AsyncSessionLocal() as db:
        repository = ResearchTaskRepository(db)
        task = await repository.get_owned(task_id, user_id)
        if task is None or task.status != "running":
            return
        task.status = "failed"
        task.error_message = error_message
        task.completed_at = datetime.now(timezone.utc)
        await AgentLogRepository(db).create_many(
            [
                AgentLog(
                    research_task_id=task.id,
                    agent_name="orchestrator",
                    execution_status="failed",
                    error_message=error_message,
                    completed_at=task.completed_at,
                )
            ]
        )
        await repository.update(task)
        await db.commit()


async def _persist_result(
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    result: ResearchState,
) -> None:
    async with AsyncSessionLocal() as db:
        task_repository = ResearchTaskRepository(db)
        task = await task_repository.get_owned(task_id, user_id)
        if task is None:
            raise RuntimeError("Research task disappeared during execution")

        task.rewritten_query = result.get("rewritten_query")
        task.research_plan = result.get("research_plan")
        findings = result.get("research_findings")
        if findings is not None:
            task.research_findings = {
                **findings,
                "search_warnings": result.get("search_warnings", []),
                "review_issues": result.get("review_issues", []),
            }
        task.analysis = result.get("analysis")
        task.review_status = result.get("review_status")
        task.revision_count = result.get("revision_count", 0)
        task.error_message = result.get("error_message")
        task.status = "failed" if task.error_message else "completed"
        task.completed_at = datetime.now(timezone.utc)

        source_rows = [
            ResearchSource(
                research_task_id=task.id,
                title=source["title"],
                url=source["url"],
                snippet=source.get("snippet"),
                source_content=source.get("source_content"),
                domain=source.get("domain"),
                published_at=_parse_datetime(source.get("published_at")),
            )
            for source in result.get("sources", [])
        ]
        if source_rows:
            await ResearchSourceRepository(db).create_many(source_rows)

        log_rows = [
            AgentLog(
                research_task_id=task.id,
                agent_name=log["agent_name"],
                execution_status=log["execution_status"],
                input_data=log.get("input_data"),
                output_data=log.get("output_data"),
                error_message=log.get("error_message"),
                execution_time_ms=log.get("execution_time_ms"),
                started_at=_parse_datetime(log.get("started_at")),
                completed_at=_parse_datetime(log.get("completed_at")),
            )
            for log in result.get("agent_logs", [])
        ]
        if log_rows:
            await AgentLogRepository(db).create_many(log_rows)

        draft_title = result.get("draft_title")
        draft_content = result.get("draft_content")
        if not task.error_message and draft_title and draft_content:
            report = Report(
                user_id=task.user_id,
                research_task_id=task.id,
                title=draft_title,
                content=draft_content,
                format="markdown",
                status=(
                    "saved"
                    if task.review_status == "approved"
                    else "needs_review"
                ),
            )
            await ReportRepository(db).create(report)
            if task.conversation_id is not None:
                await MessageRepository(db).create(
                    Message(
                        conversation_id=task.conversation_id,
                        role="assistant",
                        content=draft_content,
                    )
                )
        elif not task.error_message:
            raise RuntimeError("Research workflow ended without a report draft")

        await task_repository.update(task)
        await db.commit()


async def execute_research_task(
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    provider: str,
    workflow: Runnable[ResearchState, ResearchState],
) -> None:
    try:
        async with AsyncSessionLocal() as db:
            task_repository = ResearchTaskRepository(db)
            claimed = await task_repository.claim_for_execution(task_id, user_id)
            if not claimed:
                logger.info(
                    "Research task was not started because it is no longer pending",
                    extra={"task_id": str(task_id)},
                )
                return
            task = await task_repository.get_owned(task_id, user_id)
            if task is None:
                raise RuntimeError("Claimed research task could not be loaded")
            initial_state: ResearchState = {
                "task_id": str(task.id),
                "user_id": str(task.user_id),
                "provider": provider,
                "original_query": task.original_query,
                "revision_count": 0,
                "sources": [],
                "agent_logs": [],
            }
            thread_id = str(task.conversation_id or task.id)

        result = await workflow.ainvoke(
            initial_state,
            config={"configurable": {"thread_id": thread_id}},
        )
        await _persist_result(task_id, user_id, result)
    except Exception as exc:
        logger.exception(
            "Research task execution failed",
            extra={"task_id": str(task_id)},
        )
        await _mark_failed(
            task_id,
            user_id,
            f"Research workflow failed ({type(exc).__name__})",
        )
