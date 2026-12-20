"""Live execution-service and Todo API evidence for the console demo."""
import asyncio, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from src.api.main import app

async def main():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://live") as c:
        r = await c.post("/runs", json={"task": "live SDLC demo", "approved": True})
        rid = r.json()["run_id"]
        print(f"  POST /runs -> {r.status_code} run_id={rid}", flush=True)
        await asyncio.sleep(0.5)
        status = (await c.get(f"/runs/{rid}")).json()
        print(f"  GET /runs/{rid} -> status={status['status']}", flush=True)
        events = (await c.get(f"/runs/{rid}/events")).json()
        print(f"  GET /runs/{rid}/events -> {len(events)} events", flush=True)
        ev = (await c.get(f"/runs/{rid}/evidence")).json()
        print(f"  GET /runs/{rid}/evidence -> {ev}", flush=True)
        todos = (await c.get("/todos")).json()
        print(f"  GET /todos -> 200 items={len(todos)}", flush=True)
        for t in todos:
            print(f"    {t}", flush=True)

asyncio.run(main())
