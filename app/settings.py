from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    app_api_key: str = "local-demo-secret"
    todo_api_url: str = "http://127.0.0.1:8000"
    todo_api_key: str = "local-demo-secret"
    todo_timeout_seconds: float = 5.0
    agent_timeout_seconds: float = 30.0

@lru_cache
def get_settings() -> Settings:
    return Settings()
