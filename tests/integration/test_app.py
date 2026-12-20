from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
import pytest

from src.api.main import app


@pytest.mark.anyio
async def test_app_routes():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        assert (await c.get("/todos")).status_code == 200
        assert (await c.get("/runs")).status_code == 200
        assert (await c.get("/openapi.json")).status_code == 200
