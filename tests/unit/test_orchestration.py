from src.orchestration.approvals import ApprovalManager, GATES
from src.orchestration.termination import should_retry, team_termination
from src.observability.event_schema import EVENT_TYPES


def test_approval_gates():
    m = ApprovalManager()
    assert not m.granted("G1_requirements")
    m.grant("G1_requirements")
    assert m.granted("G1_requirements")
    assert len(GATES) == 4


def test_retry_and_termination():
    assert should_retry(0) and not should_retry(2)
    assert team_termination() is not None


def test_event_taxonomy():
    for name in ["run_started", "tool_completed", "llm_error", "test_passed"]:
        assert name in EVENT_TYPES
