# Agent workflow

Planner → human approval → Developer → Reviewer → Tester. The team uses `RoundRobinGroupChat`, `SourceMatchTermination("tester")` and a message cap. `StreamCapture` converts `run_stream()` messages to normalized evidence events. Approval gates G1–G4 are in `src/orchestration/approvals.py`.
