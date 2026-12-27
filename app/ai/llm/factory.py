from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from app.ai.llm.providers import LLM_CONFIGS

class LLMFactory:

    @staticmethod
    def create_llm(provider: str):
        if provider not in LLM_CONFIGS:
            raise ValueError(f"Unsupported provider: {provider}")

        config = LLM_CONFIGS[provider]

        if provider == "openai":
            return ChatOpenAI(
                model_name=config.model_name,
                openai_api_key=config.api_key,
                temperature=config.temperature
            )
        elif provider == "groq":
            return ChatGroq(
                model_name=config.model_name,
                groq_api_key=config.api_key,
                temperature=config.temperature
            )