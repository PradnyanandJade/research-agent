from abc import ABC, abstractmethod
from typing import Any, TypeVar

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

from app.ai.graph.state import ResearchState
from app.ai.llm.factory import LLMFactory

OutputModel = TypeVar("OutputModel", bound=BaseModel)


class BaseAgent(ABC):
    name: str

    def __init__(
        self,
        provider: str,
        llm: BaseChatModel | None = None,
    ):
        self.provider = provider
        self._llm = llm

    def _get_llm(self) -> BaseChatModel:
        if self._llm is None:
            self._llm = LLMFactory.create_llm(self.provider)
        return self._llm

    async def invoke_structured(
        self,
        output_schema: type[OutputModel],
        system_prompt: str,
        user_prompt: str,
    ) -> OutputModel:
        runnable = self._get_llm().with_structured_output(output_schema)
        result: Any = await runnable.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        if isinstance(result, output_schema):
            return result
        return output_schema.model_validate(result)

    @abstractmethod
    async def run(self, state: ResearchState) -> dict[str, Any]:
        raise NotImplementedError
