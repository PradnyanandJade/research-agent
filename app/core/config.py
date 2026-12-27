from pydantic_settings import BaseSettings,SettingsConfigDict   
from pathlib import Path

BASE_URL = Path(__file__).resolve().parents[2].resolve()

class Settings(BaseSettings):    
    APP_NAME : str = "Research Multi-Agent"
    BASE_URL : Path = BASE_URL
    DEBUG: bool = False
    DATABASE_URL : str
    GROQ_API_KEY : str                                                                  
    GROQ_MODEL_NAME : str   
    OPENAI_API_KEY : str
    OPENAI_MODEL_NAME : str
    TAVILY_API_KEY: str | None = None
    KEYCLOAK_URL: str = "http://localhost:8080"
    KEYCLOAK_REALM: str = "research-agent"
    KEYCLOAK_AUDIENCE: str = "research-agent-api"
    KEYCLOAK_ISSUER_URL: str | None = None
    KEYCLOAK_JWKS_URL: str | None = None
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    @property
    def keycloak_issuer_url(self) -> str:
        if self.KEYCLOAK_ISSUER_URL:
            return self.KEYCLOAK_ISSUER_URL.rstrip("/")
        return f"{self.KEYCLOAK_URL.rstrip('/')}/realms/{self.KEYCLOAK_REALM}"

    @property
    def keycloak_jwks_url(self) -> str:
        if self.KEYCLOAK_JWKS_URL:
            return self.KEYCLOAK_JWKS_URL
        return f"{self.keycloak_issuer_url}/protocol/openid-connect/certs"

    model_config = SettingsConfigDict(
        env_file= BASE_URL / ".env", 
        env_file_encoding="utf-8"
    )


def _get_settings() -> Settings:
    return Settings()

settings = _get_settings()
