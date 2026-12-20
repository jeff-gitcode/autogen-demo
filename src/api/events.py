"""SSE event stream endpoint."""

import asyncio
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from src.api.service import RUNS

router = APIRouter(prefix="/runs", tags=["events"])


async def stream_events(run_id: str) -> AsyncIterator[str]:
    entry = RUNS.get(run_id)
    if not entry:
        raise HTTPException(404, "run not found")
    last = 0
    for _ in range(120):
        events = entry["store"].read(run_id)
        for event in events[last:]:
            last += 1
            yield f"data: {event.model_dump_json()}\n\n"
        if entry["status"] in {"completed", "failed", "cancelled"} and last >= len(events):
            break
        await asyncio.sleep(0.25)


@router.get("/{run_id}/stream")
async def run_stream(run_id: str) -> StreamingResponse:
    return StreamingResponse(stream_events(run_id), media_type="text/event-stream")
