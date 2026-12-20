from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
import pytest

from src.api.service import router


@pytest.mark.anyio
async def test_run_approval_gate_and_manifest(tmp_path, monkeypatch):
    from src.api import service
    monkeypatch.setattr(service, "BASE_DIR", tmp_path / "runs")
    monkeypatch.setattr(service, "DB_PATH", tmp_path / "index.db")
    monkeypatch.setattr(service, "RUNS", {})
    app = FastAPI(); app.include_router(router)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        bad = await c.post("/runs", json={"task": "x", "approved": False})
        assert bad.status_code == 202
        await c.post("/runs", json={"task": "build", "approved": True})
        # background tasks run before response completes in ASGITransport
        runs = (await c.get("/runs")).json()
        rid = runs[-1]["run_id"]
        detail = (await c.get(f"/runs/{rid}")).json()
        assert detail["status"] == "completed"
        events = (await c.get(f"/runs/{rid}/events")).json()
        assert len(events) >= 3
        evidence = (await c.get(f"/runs/{rid}/evidence")).json()
        assert evidence["valid"] is True
        exp = (await c.get(f"/runs/{rid}/export")).json()
        assert exp["path"].endswith(".zip")
