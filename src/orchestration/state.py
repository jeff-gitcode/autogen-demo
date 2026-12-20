"""Validated execution state machine."""

from enum import Enum

ALLOWED = {
    "PENDING": {"PLANNING", "CANCELLED", "FAILED"},
    "PLANNING": {"AWAITING_APPROVAL", "FAILED", "CANCELLED"},
    "AWAITING_APPROVAL": {"IMPLEMENTING", "FAILED", "CANCELLED"},
    "IMPLEMENTING": {"REVIEWING", "FAILED", "CANCELLED"},
    "REVIEWING": {"TESTING", "IMPLEMENTING", "FAILED", "CANCELLED"},
    "TESTING": {"COLLECTING_EVIDENCE", "FAILED", "CANCELLED"},
    "COLLECTING_EVIDENCE": {"COMPLETED", "FAILED"},
    "COMPLETED": set(),
    "FAILED": set(),
    "CANCELLED": set(),
}


class StateError(ValueError):
    pass


def transition(current: str, next_state: str) -> str:
    if next_state not in ALLOWED.get(current, set()):
        raise StateError(f"invalid transition {current} -> {next_state}")
    return next_state
