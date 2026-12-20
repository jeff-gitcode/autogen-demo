from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
import pytest

from src.todo_api.routes import router


@pytest.mark.anyio
async def test_get_todos_schema():
    app = FastAPI()
    app.include_router(router)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        r = await c.get("/todos")
    assert r.status_code == 200
    assert set(r.json()[0]) == {"id", "title", "completed"}
