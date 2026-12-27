import logging
from datetime import datetime, timezone
from time import perf_counter
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from app.ai.agents.analyst import AnalystAgent
from app.ai.agents.base import BaseAgent
from app.ai.agents.planner import QueryPlannerAgent
from app.ai.agents.researcher import ResearcherAgent
from app.ai.agents.reviewer import ReviewerAgent
from app.ai.agents.writer import WriterAgent
from app.ai.graph.state import ResearchState

logger = logging.getLogger(__name__)
MAX_REVISIONS = 2


def _input_summary(state: ResearchState) -> dict[str, Any]:
    return {
        "task_id": state.get("task_id"),
        "provider": state.get("provider"),
        "query": state.get("rewritten_query", state.get("original_query", ""))[:500],
        "question_count": len(state.get("research_questions", [])),
        "source_count": len(state.get("sources", [])),
        "revision_count": state.get("revision_count", 0),
        "search_warning_count": len(state.get("search_warnings", [])),
    }


def _output_summary(result: dict[str, Any]) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for key, value in result.items():
        if isinstance(value, list):
            summary[key] = {"count": len(value)}
        elif isinstance(value, dict):
            summary[key] = {"fields": list(value)[:20]}
        elif isinstance(value, str):
            summary[key] = value[:500]
        else:
            summary[key] = value
    return summary


def _agent_node(agent: BaseAgent):
    async def execute(state: ResearchState) -> dict[str, Any]:
        started = datetime.now(timezone.utc)
        timer = perf_counter()
        execution_status = "completed"
        error_message: str | None = None

        try:
            result = await agent.run(state)
        except Exception as exc:
            logger.exception(
                "Research agent stage failed",
                extra={
                    "agent_name": agent.name,
                    "task_id": state.get("task_id"),
                },
            )
            execution_status = "failed"
            error_message = f"{agent.name} failed ({type(exc).__name__})"
            result = {}

        completed = datetime.now(timezone.utc)
        agent_log = {
            "agent_name": agent.name,
            "execution_status": execution_status,
            "input_data": _input_summary(state),
            "output_data": _output_summary(result),
            "error_message": error_message,
            "execution_time_ms": int((perf_counter() - timer) * 1000),
            "started_at": started.isoformat(),
            "completed_at": completed.isoformat(),
        }

        updates: dict[str, Any] = {
            **result,
            "agent_logs": [*state.get("agent_logs", []), agent_log],
        }
        if error_message:
            updates["error_message"] = error_message
        return updates

    return execute


def _after_stage(state: ResearchState) -> str:
    return "failed" if state.get("error_message") else "continue"


def _review_supervisor(state: ResearchState) -> dict[str, Any]:
    if (
        state.get("error_message")
        or state.get("review_status") == "approved"
        or state.get("revision_count", 0) >= MAX_REVISIONS
    ):
        return {"supervisor_next": "done"}
    next_stage = "research" if state.get("additional_questions") else "rewrite"
    return {
        "revision_count": state.get("revision_count", 0) + 1,
        "supervisor_next": next_stage,
    }


def _after_review_supervision(state: ResearchState) -> str:
    return state.get("supervisor_next", "done")


def build_research_workflow(
    provider: str = "openai",
    agents: dict[str, BaseAgent] | None = None,
    checkpointer: BaseCheckpointSaver | None = None,
    llm: BaseChatModel | None = None,
):
    configured_agents = (
        agents
        if agents is not None
        else {
            "planner": QueryPlannerAgent(provider, llm),
            "researcher": ResearcherAgent(provider, llm),
            "analyst": AnalystAgent(provider, llm),
            "writer": WriterAgent(provider, llm),
            "reviewer": ReviewerAgent(provider, llm),
        }
    )
    required_agents = {"planner", "researcher", "analyst", "writer", "reviewer"}
    if set(configured_agents) != required_agents:
        raise ValueError(f"Workflow agents must be exactly {sorted(required_agents)}")

    workflow = StateGraph(ResearchState)
    for name in sorted(required_agents):
        workflow.add_node(name, _agent_node(configured_agents[name]))
    workflow.add_node("supervisor", _review_supervisor)

    workflow.add_edge(START, "planner")
    for stage, next_stage in (
        ("planner", "researcher"),
        ("researcher", "analyst"),
        ("analyst", "writer"),
        ("writer", "reviewer"),
    ):
        workflow.add_conditional_edges(
            stage,
            _after_stage,
            {"failed": END, "continue": next_stage},
        )
    workflow.add_edge("reviewer", "supervisor")
    workflow.add_conditional_edges(
        "supervisor",
        _after_review_supervision,
        {"done": END, "research": "researcher", "rewrite": "writer"},
    )
    return workflow.compile(checkpointer=checkpointer)