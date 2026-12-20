from src.observability.langfuse_client import configure_langfuse, trace_observation


def test_noop_without_keys(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
    assert configure_langfuse() is False
    with trace_observation("noop", run_id="r"):
        pass
