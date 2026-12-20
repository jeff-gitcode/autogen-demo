import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.models import AskResponse, Todo, Usage

@pytest.mark.anyio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.json() == {"status": "ok"}

@pytest.mark.anyio
async def test_todo_endpoint_requires_key():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        assert (await client.get("/internal/todos")).status_code == 401
        good = await client.get("/internal/todos", headers={"X-API-Key": "local-demo-secret"})
    assert good.status_code == 200
    assert len(good.json()) == 3
    assert good.json()[0]["completed"] is False

@pytest.mark.anyio
async def test_ask_with_fake_agent(monkeypatch):
    async def fake_ask(message, client, settings):
        return AskResponse(answer="Two tasks are pending.", todos=[Todo(id=1,title="Learn AutoGen",completed=False)],
                           tool_called=True, usage=Usage(prompt_tokens=10, completion_tokens=5))
    monkeypatch.setattr("app.main.ask_todo_agent", fake_ask)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post("/agent/ask", headers={"X-API-Key": "local-demo-secret"},
                              json={"message": "Which are pending?"})
        invalid = await client.post("/agent/ask", headers={"X-API-Key": "local-demo-secret"},
                                    json={"message": ""})
    assert r.status_code == 200
    assert r.json()["tool_called"] is True
    assert invalid.status_code == 422


@pytest.mark.anyio
async def test_ask_endpoint_requires_key():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/agent/ask", json={"message": "Show todos"})
    assert response.status_code == 401


@pytest.mark.anyio
async def test_ask_endpoint_maps_agent_error_to_502(monkeypatch):
    from app.agent import AgentError

    async def failing_ask(message, client, settings):
        raise AgentError("boom")

    monkeypatch.setattr("app.main.ask_todo_agent", failing_ask)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/agent/ask",
            headers={"X-API-Key": "local-demo-secret"},
            json={"message": "Show todos"},
        )
    assert response.status_code == 502
    assert response.json() == {"detail": "Agent failed; check server logs"}


@pytest.mark.anyio
async def test_ask_rejects_oversized_message():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/agent/ask",
            headers={"X-API-Key": "local-demo-secret"},
            json={"message": "x" * 501},
        )
    assert response.status_code == 422
