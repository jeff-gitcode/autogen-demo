"""Integration tests: mock Todo API through the tool path and API endpoints."""

import httpx
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.todo_client import TodoClient, TodoServiceError
from app.tools import TodoTool


def todo_handler(request: httpx.Request) -> httpx.Response:
    assert request.method == "GET"
    assert request.url.path == "/internal/todos"
    assert request.headers["X-API-Key"] == "test-key"
    return httpx.Response(
        200, json=[{"id": 5, "title": "Integration item", "completed": False}]
    )


@pytest.mark.anyio
async def test_tool_against_mock_todo_api():
    client = TodoClient(
        "http://example.test", "test-key", 2, transport=httpx.MockTransport(todo_handler)
    )
    tool = TodoTool(client)
    try:
        result = await tool.get_todos()
        assert result == [{"id": 5, "title": "Integration item", "completed": False}]
        assert tool.observed is not None
        assert tool.observed[0].title == "Integration item"
    finally:
        await client.close()


@pytest.mark.anyio
async def test_upstream_failure_surfaces_as_service_error():
    client = TodoClient(
        "http://example.test", "test-key", 2,
        transport=httpx.MockTransport(lambda req: httpx.Response(500)),
    )
    try:
        with pytest.raises(TodoServiceError):
            await TodoTool(client).get_todos()
    finally:
        await client.close()


@pytest.mark.anyio
async def test_public_todo_endpoint_and_no_write_routes(auth_headers):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        public = await client.get("/api/todos", headers=auth_headers)
        assert public.status_code == 200
        item = public.json()[0]
        assert set(item) == {"id", "title", "completed"}

        for method, path in (("post", "/api/todos"), ("put", "/api/todos/1"),
                             ("patch", "/api/todos/1"), ("delete", "/api/todos/1")):
            kwargs = {"headers": auth_headers}
            if method != "delete":
                kwargs["json"] = {}
            response = await getattr(client, method)(path, **kwargs)
            assert response.status_code in (404, 405), f"{method.upper()} {path} should not exist"


@pytest.mark.anyio
async def test_agent_endpoint_maps_todo_failure_to_502(monkeypatch, auth_headers):
    from app.todo_client import TodoServiceError

    async def failing_ask(message, client, settings):
        raise TodoServiceError("upstream down")

    monkeypatch.setattr("app.main.ask_todo_agent", failing_ask)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/agent/ask", headers=auth_headers, json={"message": "Show todos"}
        )
    assert response.status_code == 502
    assert response.json() == {"detail": "Todo service failed"}
