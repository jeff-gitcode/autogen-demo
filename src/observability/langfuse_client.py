"""Optional Langfuse OTLP exporter; no-op when unconfigured."""

import os

from opentelemetry.sdk.trace.export import BatchSpanProcessor
try:
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
except ImportError:  # optional dependency
    OTLPSpanExporter = None

from .tracing import _provider


def configure_langfuse() -> bool:
    endpoint = os.getenv("LANGFUSE_OTLP_ENDPOINT")
    if not endpoint or OTLPSpanExporter is None:
        return False
    exporter = OTLPSpanExporter(
        endpoint=endpoint,
        headers=(("Authorization", "Basic " + os.getenv("LANGFUSE_BASIC_AUTH", "")),)
        if os.getenv("LANGFUSE_BASIC_AUTH") else None,
    )
    _provider.add_span_processor(BatchSpanProcessor(exporter))
    return True
