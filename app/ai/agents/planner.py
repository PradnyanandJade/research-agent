import json
from typing import Any

from app.ai.agents.base import BaseAgent
from app.ai.agents.schemas import ResearchPlanOutput
from app.ai.graph.state import ResearchState


class QueryPlannerAgent(BaseAgent):
    name = "query_planner"

    async def run(self, state: ResearchState) -> dict[str, Any]:
        result = await self.invoke_structured(
            ResearchPlanOutput,
            (
                "You are a research query planner. Preserve the user's intent and "
                "do not add unsupported assumptions. Rewrite the request for clear "
                "web research, then create at most five distinct answerable research "
                "questions and an ordered plan. Questions must cover the original "
                "request without expanding its scope."
            ),
            json.dumps(
                {"original_query": state["original_query"]},
                ensure_ascii=False,
            ),
        )
        return {
            "rewritten_query": result.rewritten_query,
            "research_questions": result.questions,
            "research_plan": {
                "questions": result.questions,
                "steps": result.plan_steps,
            },
        }
