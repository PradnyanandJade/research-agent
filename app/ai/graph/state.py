from typing import Any, TypedDict


class ResearchState(TypedDict, total=False):
    task_id: str
    user_id: str
    provider: str
    original_query: str
    rewritten_query: str
    research_questions: list[str]
    research_plan: dict[str, Any]
    sources: list[dict[str, Any]]
    additional_questions: list[str]
    search_warnings: list[str]
    research_findings: dict[str, Any]
    analysis: str
    draft_title: str
    draft_content: str
    review_status: str
    review_feedback: str
    review_issues: list[str]
    supervisor_next: str
    revision_count: int
    agent_logs: list[dict[str, Any]]
    error_message: str