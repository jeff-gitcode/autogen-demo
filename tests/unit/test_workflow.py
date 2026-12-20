from types import SimpleNamespace
import pytest

from src.agents.team import SDLCWorkflow


@pytest.mark.anyio
async def test_workflow_requires_approval():
    wf = SDLCWorkflow("run-1")
    with pytest.raises(PermissionError):
        await wf.run("do work")
    assert any(e.event_type == "approval_gate" for e in wf.events)


@pytest.mark.anyio
async def test_workflow_emits_events_and_stops_on_tester():
    wf = SDLCWorkflow("run-2")
    wf.approve(True)

    async def fake_run(task):
        return SimpleNamespace(messages=[1, 2, 3])

    result = await wf.run("build feature", runner=fake_run)
    assert len(result.messages) == 3
    types = [e.event_type for e in wf.events]
    assert types == ["approval_granted", "run_started", "approval_requested", "run_completed"]
