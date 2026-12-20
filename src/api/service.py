"""FastAPI execution service for evidence runs."""

import asyncio
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel

from src.agents.team import SDLCWorkflow
from src.evidence.manifest import build_manifest, export_zip, validate_manifest
from src.evidence.store import EventStore

router = APIRouter(prefix="/runs", tags=["runs"])
BASE_DIR = Path("evidence/runs")
DB_PATH = Path("evidence/index.db")
RUNS: dict[str, dict] = {}


class RunRequest(BaseModel):
    task: str
    approved: bool = False


@router.post("", status_code=202)
async def create_run(req: RunRequest, background: BackgroundTasks) -> dict:
    if not req.task.strip():
        raise HTTPException(422, "task must not be empty")
    run_id = str(uuid4())
    run_dir = BASE_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    store = EventStore(run_dir, DB_PATH)
    wf = SDLCWorkflow(run_id)
    if req.approved:
        wf.approve(True)
    RUNS[run_id] = {"status": "pending", "workflow": wf, "store": store, "dir": run_dir}

    async def execute() -> None:
        entry = RUNS[run_id]
        entry["status"] = "running"
        try:
            await wf.run(req.task)
            store.append(wf.events)
            (run_dir / "run.json").write_text(wf.model_dump_json() if hasattr(wf, "model_dump_json") else '{"run_id":"'+run_id+'"}')
            (run_dir / "agents").mkdir(exist_ok=True)
            if hasattr(wf, "conversations"):
                (run_dir / "agents" / "conversations.json").write_text(
                    __import__('json').dumps(wf.conversations, indent=2), encoding="utf-8"
                )
            (run_dir / "execution-summary.json").write_text(
                '{"events": %d, "status": "completed"}' % len(wf.events)
            )
            build_manifest(run_dir)
            entry["status"] = "completed"
        except Exception as exc:
            entry["status"] = "failed"
            entry["error"] = str(exc)

    background.add_task(execute)
    return {"run_id": run_id, "status": "pending"}


@router.get("")
async def list_runs() -> list[dict]:
    return [{"run_id": k, "status": v["status"]} for k, v in RUNS.items()]


@router.get("/{run_id}")
async def get_run(run_id: str) -> dict:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    return {"run_id": run_id, "status": entry["status"], "error": entry.get("error")}


@router.get("/{run_id}/events")
async def get_events(run_id: str) -> list[dict]:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    return [e.model_dump() for e in entry["store"].read(run_id)]


@router.get("/{run_id}/evidence")
async def get_evidence(run_id: str) -> dict:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    return {"valid": validate_manifest(entry["dir"])}


@router.get("/{run_id}/tests")
async def get_tests(run_id: str) -> dict:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    test_events = [e for e in entry["store"].read(run_id) if e.event_type.startswith("test_")]
    return {"run_id": run_id, "tests": [e.model_dump() for e in test_events]}

@router.post("/{run_id}/cancel")
async def cancel_run(run_id: str) -> dict:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    entry["status"] = "cancelled"
    return {"run_id": run_id, "status": "cancelled"}


@router.get("/{run_id}/export")
async def export_run(run_id: str) -> dict:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    dest = entry["dir"].with_suffix(".zip")
    export_zip(entry["dir"], dest)
    return {"path": str(dest)}
