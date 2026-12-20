import httpx
import pytest
from app.todo_client import TodoClient, TodoServiceError

@pytest.mark.anyio
async def test_todo_client_parses_list_and_auth():
    def handler(request):
        assert request.url.path == "/internal/todos"
        assert request.headers["X-API-Key"] == "test-key"
        return httpx.Response(200, json=[{"id": 7, "title": "A", "completed": False}])
    c = TodoClient("http://example.test", "test-key", 2, transport=httpx.MockTransport(handler))
    try:
        result = await c.list_todos()
        assert result[0].id == 7
    finally:
        await c.close()

@pytest.mark.anyio
async def test_todo_client_maps_failures():
    c = TodoClient("http://example.test", "test-key", 2,
                   transport=httpx.MockTransport(lambda req: httpx.Response(500)))
    try:
        with pytest.raises(TodoServiceError):
            await c.list_todos()
    finally:
        await c.close()


@pytest.mark.anyio
async def test_todo_client_rejects_invalid_payload():
    c = TodoClient(
        "http://example.test", "test-key", 2,
        transport=httpx.MockTransport(
            lambda req: httpx.Response(200, json=[{"id": "bad", "title": 1}])
        ),
    )
    try:
        with pytest.raises(TodoServiceError):
            await c.list_todos()
    finally:
        await c.close()


@pytest.mark.anyio
async def test_todo_client_timeout_maps_to_service_error():
    def slow_handler(request):
        raise httpx.ReadTimeout("timed out", request=request)

    c = TodoClient(
        "http://example.test", "test-key", 2, transport=httpx.MockTransport(slow_handler)
    )
    try:
        with pytest.raises(TodoServiceError):
            await c.list_todos()
    finally:
        await c.close()
