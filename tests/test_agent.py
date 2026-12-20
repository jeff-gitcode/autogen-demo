"""Agent tests using mocked LLM/agent results — no real OpenAI calls."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from autogen_agentchat.messages import ToolCallExecutionEvent
from autogen_core.models import FunctionExecutionResult, RequestUsage

from app.agent import AgentError, ask_todo_agent
from app.models import Todo
from app.settings import Settings


class FakeTodoClient:
    def __init__(self, todos: list[Todo] | None = None, error: Exception | None = None):
        self.todos = todos or []
        self.error = error
        self.calls = 0

    async def list_todos(self) -> list[Todo]:
        self.calls += 1
        if self.error:
            raise self.error
        return self.todos


class FakeModel:
    model_info = {"function_calling": True}
    close = AsyncMock()


def usage(prompt: int, completion: int) -> RequestUsage:
    return RequestUsage(prompt_tokens=prompt, completion_tokens=completion)


def success_event() -> ToolCallExecutionEvent:
    return ToolCallExecutionEvent(
        source="todo_reader",
        content=[FunctionExecutionResult(content="[]", name="get_todos", call_id="1", is_error=False)],
        models_usage=usage(0, 0),
    )


def success_result(text: str = "Here are your todos."):
    return SimpleNamespace(
        messages=[
            SimpleNamespace(models_usage=usage(10, 4)),
            SimpleNamespace(content="[tool call]", models_usage=usage(2, 1)),
            SimpleNamespace(content="[tool result]", models_usage=None),
            success_event(),
            SimpleNamespace(content=text, models_usage=usage(0, 3)),
        ]
    )


def patch_model(monkeypatch):
    monkeypatch.setattr("app.agent.OpenAIChatCompletionClient", lambda **kw: FakeModel())


@pytest.mark.anyio
async def test_agent_returns_tool_data_and_natural_answer(monkeypatch, settings):
    client = FakeTodoClient([Todo(id=9, title="Real item", completed=False)])
    built: dict = {}

    def build_agent(model, tool, settings):
        built["tool"] = tool
        return SimpleNamespace(run=AsyncMock())

    async def fake_run(agent, message, timeout):
        built["message"] = message
        await built["tool"].get_todos()
        return success_result("The list has one item.")

    patch_model(monkeypatch)
    monkeypatch.setattr("app.agent.build_agent", build_agent)
    response = await ask_todo_agent("Show todos", client, settings, agent_factory=fake_run)

    assert response.todos == [Todo(id=9, title="Real item", completed=False)]
    assert response.answer == "The list has one item."
    assert response.tool_called is True
    assert response.usage.prompt_tokens == 12
    assert response.usage.completion_tokens == 8
    assert client.calls == 1
    assert built["message"] == "Show todos"


@pytest.mark.anyio
async def test_build_agent_registers_one_read_only_tool(settings):
    async def get_todos() -> list[dict]:
        """Fetch todos."""
        return []

    agent = __import__("app.agent", fromlist=["build_agent"]).build_agent(
        FakeModel(), SimpleNamespace(get_todos=get_todos), settings
    )
    registered = getattr(agent, "_tools", None) or getattr(agent, "tools", None)
    assert registered is not None
    assert len(registered) == 1
    assert not any(hasattr(agent, name) for name in ("create_todo", "delete_todo"))


@pytest.mark.anyio
async def test_agent_handles_empty_list(monkeypatch, settings):
    client = FakeTodoClient([])

    async def fake_run(agent, message, timeout):
        for tool in agent.tools:
            await tool()
        return success_result("No todos found.")

    patch_model(monkeypatch)
    monkeypatch.setattr(
        "app.agent.build_agent",
        lambda model, tool, settings: SimpleNamespace(tools=[tool.get_todos]),
    )
    response = await ask_todo_agent("Any todos?", client, settings, agent_factory=fake_run)

    assert response.todos == []
    assert response.answer == "No todos found."


@pytest.mark.anyio
async def test_agent_rejects_missing_tool_call(monkeypatch, settings):
    client = FakeTodoClient([Todo(id=1, title="X", completed=False)])

    async def fake_run(agent, message, timeout):
        return SimpleNamespace(messages=[SimpleNamespace(content="I guessed.", models_usage=None)])

    patch_model(monkeypatch)
    monkeypatch.setattr("app.agent.build_agent", lambda model, tool, settings: SimpleNamespace())
    with pytest.raises(AgentError, match="did not complete the read-only tool call"):
        await ask_todo_agent("Show todos", client, settings, agent_factory=fake_run)


@pytest.mark.anyio
async def test_agent_rejects_empty_tool_result(monkeypatch, settings):
    client = FakeTodoClient([])

    async def fake_run(agent, message, timeout):
        return success_result("Done.")

    patch_model(monkeypatch)
    monkeypatch.setattr("app.agent.build_agent", lambda model, tool, settings: SimpleNamespace())
    with pytest.raises(AgentError, match="Tool returned no Todo data"):
        await ask_todo_agent("Show todos", client, settings, agent_factory=fake_run)


@pytest.mark.anyio
async def test_agent_timeout_maps_to_agent_error(monkeypatch, settings):
    client = FakeTodoClient([Todo(id=1, title="X", completed=False)])

    async def slow_run(agent, message, timeout):
        await agent.tool.get_todos()
        raise TimeoutError()

    patch_model(monkeypatch)
    monkeypatch.setattr(
        "app.agent.build_agent",
        lambda model, tool, settings: SimpleNamespace(tool=tool),
    )
    with pytest.raises(AgentError, match="timed out"):
        await ask_todo_agent("Show todos", client, settings, agent_factory=slow_run)


@pytest.mark.anyio
async def test_agent_requires_configured_api_key(settings):
    settings.openai_api_key = ""
    with pytest.raises(AgentError, match="not configured"):
        await ask_todo_agent("Show todos", FakeTodoClient(), settings)
