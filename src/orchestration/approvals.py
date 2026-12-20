"""Explicit human approval gates G1–G4."""

GATES = ["G1_requirements", "G2_source_changes", "G3_execute_code", "G4_publish_evidence"]


class ApprovalManager:
    def __init__(self):
        self.decisions: dict[str, bool] = {}

    def request(self, gate: str) -> None:
        if gate not in GATES:
            raise ValueError(f"unknown gate {gate}")
        self.decisions.setdefault(gate, False)

    def grant(self, gate: str) -> None:
        self.request(gate)
        self.decisions[gate] = True

    def granted(self, gate: str) -> bool:
        return self.decisions.get(gate, False)
