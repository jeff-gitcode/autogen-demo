"""Termination conditions and bounded retry policy."""

from autogen_agentchat.base import OrTerminationCondition
from autogen_agentchat.conditions import MaxMessageTermination, SourceMatchTermination


def team_termination(max_messages: int = 8, final_agent: str = "tester"):
    return OrTerminationCondition(
        SourceMatchTermination(final_agent), MaxMessageTermination(max_messages)
    )


RETRY_LIMIT = 2


def should_retry(attempt: int) -> bool:
    return attempt < RETRY_LIMIT
