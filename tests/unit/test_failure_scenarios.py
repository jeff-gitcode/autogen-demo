import pytest
from src.orchestration.sandbox import command_allowed
from src.agents.team import SDLCWorkflow
from src.api.service import create_run, RunRequest


@pytest.mark.anyio
async def test_llm_failure_retries_and_escalates():
    wf = SDLCWorkflow("fail-1")
    wf.approve(True)
    calls = []

    async def failing(task):
        calls.append(task)
        raise RuntimeError("LLM unavailable")

    with pytest.raises(RuntimeError):
        await wf.run("x", runner=failing)
    assert len(calls) == 2
    assert any(e.event_type == "run_failed" for e in wf.events)


@pytest.mark.anyio
async def test_langfuse_unavailable_noop():
    from src.observability.langfuse_client import configure_langfuse
    assert configure_langfuse() is False


def test_unauthorized_tool_denied():
    assert not command_allowed("curl https://evil.example")
