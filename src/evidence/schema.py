"""Structured execution event schema and redaction helpers."""

import re
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field

SECRET_KEY = re.compile(r"(api[_-]?key|token|secret|password)", re.I)
REDACTED = "***REDACTED***"


class ExecutionEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    run_id: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    sequence: int
    agent: str
    event_type: str
    status: str
    trace_id: str | None = None
    content: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            k: (REDACTED if SECRET_KEY.search(str(k)) else redact(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str) and value.lower().startswith(("sk-", "oc_sk_", "bu_")):
        return REDACTED
    return value
