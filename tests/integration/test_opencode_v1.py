from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
import pytest
from src.api.main import app


@pytest.mark.anyio
async def test_v1_models():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        r = await c.get("/v1/models")
    assert r.status_code == 200
    assert r.json()["data"][0]["id"] == "opencode-go/hy4-flash"


@pytest.mark.anyio
async def test_v1_chat_non_stream(monkeypatch):
    from src.gateway import opencode_v1
    monkeypatch.setattr(opencode_v1, "_run", lambda prompt: {"text": "OK", "tool_calls": [], "usage": {"prompt_tokens": 1, "completion_tokens": 1}})
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        r = await c.post("/v1/chat/completions", json={"messages": [{"role": "user", "content": "hi"}]})
    assert r.status_code == 200
    assert r.json()["choices"][0]["message"]["content"] == "OK"
