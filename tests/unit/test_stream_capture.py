from types import SimpleNamespace
import pytest

from autogen_agentchat.base import TaskResult
from autogen_agentchat.messages import TextMessage
from src.orchestration.runner import StreamCapture


@pytest.mark.anyio
async def test_capture_stream_events():
    async def stream():
        yield TextMessage(source="planner", content="plan")
        yield TaskResult(messages=[], stop_reason="TERMINATE")

    cap = StreamCapture("r1")
    events = await cap.capture(stream())
    types = [e.event_type for e in events]
    assert types == ["run_started", "agent_message", "run_completed"]
    assert cap.conversations[0]["agent"] == "planner"
    assert cap.stop_reason == "TERMINATE"
