"""Langfuse v5 SDK integration with graceful no-op."""

import os

try:
    from langfuse import Langfuse
except ImportError:
    Langfuse = None

_client: object | None = None


def configure_langfuse() -> bool:
    global _client
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    if not public_key or not secret_key or Langfuse is None:
        return False
    _client = Langfuse(
        public_key=public_key,
        secret_key=secret_key,
        host=os.getenv("LANGFUSE_HOST", "http://127.0.0.1:3000"),
    )
    return bool(_client.auth_check())


def trace_observation(name: str, *, run_id: str, model: str = "hy4-flash", input: str = "", output: str = ""):
    """Context manager yielding a Langfuse span; no-op when unconfigured."""
    if _client is None:
        from contextlib import nullcontext
        return nullcontext(None)
    return _client.start_as_current_observation(
        name=name, as_type="generation", model=model,
        input=input, output=output, metadata={"run_id": run_id},
    )


def trace_url(run_id: str) -> str | None:
    host = os.getenv("LANGFUSE_HOST")
    return f"{host.rstrip('/')}/project/traces/{run_id}" if host else None
