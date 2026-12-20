from pathlib import Path

from src.evidence.schema import ExecutionEvent, redact
from src.evidence.store import EventStore


def test_event_schema_and_redaction(tmp_path: Path):
    store = EventStore(tmp_path / "run1", tmp_path / "index.db")
    events = [
        ExecutionEvent(run_id="r1", sequence=1, agent="planner", event_type="start",
                       status="ok", content={"note": "sk-abc123456", "safe": 1}),
        ExecutionEvent(run_id="r1", sequence=2, agent="developer", event_type="tool",
                       status="ok", content={"api_key": "secret-value"}),
    ]
    store.append(events)
    read = store.read("r1")
    assert [e.sequence for e in read] == [1, 2]
    assert read[0].content["note"] == "***REDACTED***"
    assert read[1].content["api_key"] == "***REDACTED***"
    assert (tmp_path / "run1" / "events.jsonl").exists()
    store.close()


def test_redact_nested():
    assert redact({"nested": {"token": "abc"}, "x": [{"password": "p"}]}) == {
        "nested": {"token": "***REDACTED***"}, "x": [{"password": "***REDACTED***"}]
    }
