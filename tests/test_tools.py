"""Unit tests for the read-only tool layer."""

import httpx
import pytest

from app.models import Todo
from app.todo_client import TodoClient, TodoServiceError
from app.tools import TodoTool


def make_client(handler, timeout: float = 2) -> TodoClient:
    return TodoClient(
        "http://example.test", "test-key", timeout, transport=httpx.MockTransport(handler)
    )


@pytest.mark.anyio
async def test_get_todos_captures_and_returns_service_result():
    items = [{"id": 4, "title": "From service", "completed": True}]
    client = make_client(lambda req: httpx.Response(200, json=items))
    tool = TodoTool(client)
    try:
        result = await tool.get_todos()
        assert result == items
        assert tool.observed == [Todo(id=4, title="From service", completed=True)]
    finally:
        await client.close()


@pytest.mark.anyio
async def test_get_todos_handles_empty_list():
    client = make_client(lambda req: httpx.Response(200, json=[]))
    tool = TodoTool(client)
    try:
        assert await tool.get_todos() == []
        assert tool.observed == []
    finally:
        await client.close()


@pytest.mark.anyio
async def test_get_todos_propagates_service_failure():
    client = make_client(lambda req: httpx.Response(503))
    tool = TodoTool(client)
    try:
        with pytest.raises(TodoServiceError):
            await tool.get_todos()
        assert tool.observed is None
    finally:
        await client.close()


def test_tool_exposes_only_read_operation():
    tool = TodoTool(client=None)  # type: ignore[arg-type]
    names = {name for name in dir(tool) if not name.startswith("_")}
    assert "get_todos" in names
    assert not (names & {"create_todo", "update_todo", "delete_todo", "add_todo"})
