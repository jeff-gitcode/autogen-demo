import pytest
from src.orchestration.state import transition, StateError
from src.orchestration.sandbox import command_allowed, path_allowed
from src.observability.langfuse_client import configure_langfuse
from pathlib import Path


def test_state_machine():
    assert transition("PENDING", "PLANNING") == "PLANNING"
    with pytest.raises(StateError):
        transition("COMPLETED", "PLANNING")


def test_sandbox():
    assert command_allowed("pytest")
    assert not command_allowed("rm -rf /")
    assert path_allowed(Path("src/agents/team.py"))
    assert not path_allowed(Path("/etc/passwd"))


def test_langfuse_noop(monkeypatch):
    monkeypatch.delenv("LANGFUSE_OTLP_ENDPOINT", raising=False)
    assert configure_langfuse() is False
