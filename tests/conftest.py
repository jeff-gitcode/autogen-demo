import pytest
import allure

from app.settings import Settings


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def settings() -> Settings:
    return Settings(
        openai_api_key="test-key",
        openai_model="gpt-4o",
        app_api_key="local-demo-secret",
        todo_api_url="http://example.test",
        todo_api_key="test-key",
        todo_timeout_seconds=0.2,
        agent_timeout_seconds=1.0,
    )


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"X-API-Key": "local-demo-secret"}


@pytest.fixture(autouse=True)
def _allure_sdlc_labels():
    allure.dynamic.label("run_id", "real-autogen-sdlc")
    allure.dynamic.label("framework", "autogen-agentchat")
    allure.dynamic.label("suite", "autogen-sdlc-verification")
