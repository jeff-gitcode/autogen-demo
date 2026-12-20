"""OpenTelemetry tracing with optional Langfuse-style export."""

import os
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

_exporter = InMemorySpanExporter()
_provider = TracerProvider()
_provider.add_span_processor(SimpleSpanProcessor(_exporter))
if not trace.get_tracer_provider().__class__.__name__.startswith("Proxy"):
    trace.set_tracer_provider(_provider)
tracer = trace.get_tracer("autogen-evidence")


@contextmanager
def span(name: str, run_id: str | None = None):
    with tracer.start_as_current_span(name) as s:
        if run_id:
            s.set_attribute("run_id", run_id)
        try:
            yield s
        except Exception as exc:
            s.record_exception(exc)
            raise


def trace_url(run_id: str) -> str | None:
    base = os.getenv("LANGFUSE_HOST")
    return f"{base.rstrip('/')}/trace/{run_id}" if base else None
