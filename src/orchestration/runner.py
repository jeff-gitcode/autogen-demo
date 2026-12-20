"""AutoGen run_stream capture mapped to normalized evidence events."""

from collections.abc import AsyncIterator
from typing import Any

from autogen_agentchat.base import TaskResult
from autogen_agentchat.messages import (
    HandoffMessage,
    TextMessage,
    ToolCallExecutionEvent,
    ToolCallRequestEvent,
)

from src.evidence.schema import ExecutionEvent
from src.observability.event_schema import EVENT_TYPES


def _ser(c):
    if hasattr(c, "model_dump"):
        return c.model_dump(mode="json")
    if hasattr(c, "__dict__"):
        return vars(c)
    return str(c)


class StreamCapture:
    def __init__(self, run_id: str):
        self.run_id = run_id
        self.events: list[ExecutionEvent] = []
        self.conversations: list[dict[str, Any]] = []
        self._seq = 0
        self.stop_reason: str | None = None

    def emit(self, event_type: str, agent: str, status: str = "completed", **content) -> ExecutionEvent:
        assert event_type in EVENT_TYPES, event_type
        self._seq += 1
        event = ExecutionEvent(
            run_id=self.run_id, sequence=self._seq, agent=agent,
            event_type=event_type, status=status, content=content,
        )
        self.events.append(event)
        return event

    async def capture(self, stream: AsyncIterator[Any]) -> list[ExecutionEvent]:
        self.emit("run_started", "system")
        async for message in stream:
            if isinstance(message, TaskResult):
                self.stop_reason = str(getattr(message, "stop_reason", ""))
                self.emit("run_completed", "system", stop_reason=self.stop_reason)
                continue
            name = type(message).__name__
            source = getattr(message, "source", "system")
            if isinstance(message, TextMessage):
                self.emit("agent_message", source, content=getattr(message, "content", ""))
                self.conversations.append({"agent": source, "content": getattr(message, "content", "")})
            elif isinstance(message, ToolCallRequestEvent):
                self.emit("tool_started", source, calls=[_ser(c) for c in message.content])
            elif isinstance(message, ToolCallExecutionEvent):
                self.emit("tool_completed", source, results=[_ser(c) for c in message.content])
            elif isinstance(message, HandoffMessage):
                self.emit("agent_message", source, handoff_to=message.target)
            else:
                self.emit("agent_message", source, type=name, content=str(message))
        return self.events
