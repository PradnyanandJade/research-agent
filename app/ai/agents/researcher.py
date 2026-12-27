import asyncio
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from langchain_core.language_models.chat_models import BaseChatModel
from tavily import TavilyClient

from app.ai.agents.base import BaseAgent
from app.core.config import settings
from app.ai.graph.state import ResearchState

MAX_QUESTIONS_PER_PASS = 5
MAX_RESULTS_PER_QUESTION = 5
MAX_TOTAL_SOURCES = 20
MAX_SOURCE_TEXT_LENGTH = 2_500


def _canonical_url(url: str) -> str:
    parts = urlsplit(url.strip())
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        return ""
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), parts.query, "")
    )


class ResearcherAgent(BaseAgent):
    name = "researcher"

    def __init__(
        self,
        provider: str,
        llm: BaseChatModel | None = None,
    ):
        super().__init__(provider, llm)
        self.api_key = settings.TAVILY_API_KEY

    async def _search(self, query: str) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("TAVILY_API_KEY is not configured")
        client = TavilyClient(api_key=self.api_key)
        return await asyncio.to_thread(
            client.search,
            query=query,
            search_depth="advanced",
            max_results=MAX_RESULTS_PER_QUESTION,
            include_raw_content="markdown",
            timeout=30,
        )

    async def run(self, state: ResearchState) -> dict[str, Any]:
        questions = state.get("additional_questions") or state["research_questions"]
        questions = questions[:MAX_QUESTIONS_PER_PASS]
        all_questions = list(state["research_questions"])
        for question in questions:
            if question not in all_questions:
                all_questions.append(question)
        responses = await asyncio.gather(
            *(self._search(question) for question in questions),
            return_exceptions=True,
        )

        warnings = list(state.get("search_warnings", []))
        successful_searches = 0
        sources = list(state.get("sources", []))
        known_urls = {
            _canonical_url(source["url"])
            for source in sources
            if source.get("url")
        }

        for question, response in zip(questions, responses):
            if isinstance(response, Exception):
                warnings.append(f"Search failed for a planned question: {question}")
                continue
            successful_searches += 1

            for item in response.get("results", []):
                if not isinstance(item, dict):
                    continue
                url = item.get("url")
                if not isinstance(url, str):
                    continue
                canonical_url = _canonical_url(url)
                if not canonical_url or canonical_url in known_urls:
                    continue
                if len(sources) >= MAX_TOTAL_SOURCES:
                    break

                content = item.get("raw_content") or item.get("content") or ""
                published_at = item.get("published_date")
                sources.append(
                    {
                        "source_ref": f"S{len(sources) + 1}",
                        "title": str(item.get("title") or url)[:1_000],
                        "url": url,
                        "snippet": str(item.get("content") or "")[
                            :MAX_SOURCE_TEXT_LENGTH
                        ],
                        "source_content": str(content)[:MAX_SOURCE_TEXT_LENGTH],
                        "domain": urlsplit(canonical_url).hostname,
                        "published_at": (
                            published_at
                            if isinstance(published_at, str)
                            else None
                        ),
                    }
                )
                known_urls.add(canonical_url)

        if successful_searches == 0:
            raise RuntimeError("All Tavily searches failed")

        return {
            "sources": sources,
            "research_questions": all_questions,
            "search_warnings": warnings,
            "additional_questions": [],
        }
