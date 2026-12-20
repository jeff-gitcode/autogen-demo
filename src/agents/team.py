"""Four-agent AutoGen SDLC workflow with evidence events."""

from collections.abc import Awaitable, Callable

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.base import OrTerminationCondition
from autogen_agentchat.conditions import MaxMessageTermination, SourceMatchTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.replay import ReplayChatCompletionClient

from src.evidence.schema import ExecutionEvent
from src.orchestration.runner import StreamCapture
from src.orchestration.approvals import ApprovalManager, GATES
from src.orchestration.state import transition
from src.orchestration.termination import should_retry

AgentFactory = Callable[[str], AssistantAgent]

ROLES = {
    "planner": "Analyze requirements, define tasks and dependencies. Produce a plan only; do not write code.",
    "developer": "Implement approved changes in source code; follow project conventions.",
    "reviewer": "Review code quality, security and architecture. Request corrections where necessary.",
    "tester": "Define and execute test cases through tools. Report actual results; never invent them.",
}


class SDLCWorkflow:
    def __init__(self, run_id: str, model_client_factory: Callable[[str], object] | None = None):
        self.run_id = run_id
        self.events: list[ExecutionEvent] = []
        self.seq = 0
        self.approval = False
        self.approvals = ApprovalManager()
        self.state = "PENDING"
        factory = model_client_factory or (lambda role: ReplayChatCompletionClient([f"{role} output"]))
        self.agents = [
            AssistantAgent(name=role, model_client=factory(role), system_message=prompt)
            for role, prompt in ROLES.items()
        ]
        self.team = RoundRobinGroupChat(
            self.agents,
            termination_condition=OrTerminationCondition(
                SourceMatchTermination("tester"), MaxMessageTermination(8)
            ),
            max_turns=8,
        )

    def _emit(self, agent: str, event_type: str, status: str, **content) -> None:
        self.seq += 1
        self.events.append(ExecutionEvent(
            run_id=self.run_id, sequence=self.seq, agent=agent,
            event_type=event_type, status=status, content=content,
        ))

    def approve(self, approved: bool, gate: str = GATES[0]) -> None:
        self.approval = approved
        (self.approvals.grant if approved else self.approvals.request)(gate)
        self._emit("human", "approval_granted" if approved else "approval_rejected", "ok", gate=gate)

    async def run(self, task: str, runner: Callable[..., Awaitable[object]] | None = None) -> object:
        self.state = transition(self.state, "PLANNING")
        self._emit("system", "run_started", "ok", task=task)
        self.state = transition(self.state, "AWAITING_APPROVAL")
        self._emit("human", "approval_requested", "ok", gate=GATES[0])
        if not self.approval:
            self._emit("human", "approval_gate", "blocked", reason="awaiting human approval")
            raise PermissionError("human approval required before workflow execution")
        if runner is None:
            runner = self.team.run
        if runner is None and hasattr(self.team, "run_stream"):
            capture = StreamCapture(self.run_id)
            self.events = await capture.capture(self.team.run_stream(task=task))
            self.conversations = capture.conversations
            return SimpleNamespace(messages=[e.model_dump() for e in capture.events])
        attempt = 0
        while True:
            try:
                result = await runner(task=task)
                break
            except Exception as exc:
                attempt += 1
                self._emit("system", "run_failed", "error", error=str(exc), attempt=attempt)
                if not should_retry(attempt):
                    raise
        self.state = "COMPLETING"
        self.state = "COMPLETED"
        self._emit("system", "run_completed", "ok", messages=len(getattr(result, "messages", [])))
        return result
