from pydantic.dataclasses import dataclass
from app.core.config import settings

@dataclass
class ModelConfig:
    provider:str
    model_name:str
    api_key:str
    temperature:float

LLM_CONFIGS = {
    "openai": ModelConfig(
        provider="openai",
        model_name=settings.OPENAI_MODEL_NAME,
        api_key=settings.OPENAI_API_KEY,
        temperature=0
    ),
    "groq": ModelConfig(
        provider="groq",
        model_name=settings.GROQ_MODEL_NAME,
        api_key=settings.GROQ_API_KEY,
        temperature=0
    )
}