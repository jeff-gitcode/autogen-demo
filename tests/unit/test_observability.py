from src.observability.tracing import span, trace_url


def test_span_and_trace_url(monkeypatch):
    with span("unit", "run-1") as s:
        s.set_attribute("test", True)
    monkeypatch.delenv("LANGFUSE_HOST", raising=False)
    assert trace_url("r") is None
    monkeypatch.setenv("LANGFUSE_HOST", "https://lf.example/")
    assert trace_url("r") == "https://lf.example/trace/r"
