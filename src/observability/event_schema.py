"""Normalized event types required by the source document."""

EVENT_TYPES = {
    "run_started", "run_completed", "run_failed",
    "agent_started", "agent_message", "agent_completed",
    "tool_started", "tool_completed", "tool_failed",
    "llm_request", "llm_response", "llm_error",
    "approval_requested", "approval_granted", "approval_rejected",
    "test_started", "test_passed", "test_failed",
}
