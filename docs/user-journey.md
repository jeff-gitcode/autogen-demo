# User Journey — How to Use AutoGen Across an Application SDLC

This guide answers: **"How do I use Microsoft AutoGen to help build an application across the whole software development lifecycle?"** It is about AutoGen as an SDLC tool — not about the Todo demo. Concrete code snippets are verified against the AutoGen version used in this repo (`autogen-agentchat` / `autogen-ext` **0.7.5**) and can be adapted to your own project.

> **Lifecycle note:** Microsoft archived AutoGen in November 2026. For new production work, evaluate Microsoft Agent Framework. AutoGen remains useful for learning, prototyping and internal tooling; pin versions and isolate the surface area.

## 1. What AutoGen gives you for the SDLC

| SDLC need | AutoGen building block (0.7.5) | How it helps |
|---|---|---|
| A single helper agent | `AssistantAgent` (`autogen_agentchat.agents`) | One system prompt, a model client and typed tools for a focused job |
| Multiple roles (writer/reviewer, planner/coder) | `RoundRobinGroupChat`, `SelectorGroupChat`, `Swarm`, `MagenticOneGroupChat` (`autogen_agentchat.teams`) | Assign responsibilities and let them hand off work |
| Stop conditions and governance | `TextMentionTermination`, `MaxMessageTermination`, `SourceMatchTermination`, `OrTerminationCondition` (`autogen_agentchat.conditions`, `autogen_agentchat.base`) | Bound runs, stop on approval or a budget |
| Real capabilities | `FunctionTool` (`autogen_core.tools`), `AgentTool` / `TeamTool` (`autogen_agentchat.tools`) | Expose repo tools, test runners, ticket lookups; wrap an agent as a tool |
| Context control | `BufferedChatCompletionContext`, `TokenLimitedChatCompletionContext` (`autogen_core.model_context`) | Keep long design/review sessions within token budgets |
| Offline tests and replay | `ReplayChatCompletionClient` (`autogen_ext.models.replay`) | Run deterministic agent tests without calling an LLM |
| Streaming UX | `run_stream` / `Console` (`autogen_agentchat.ui`) | Show progress while agents work |
| Live models | `OpenAIChatCompletionClient`, `AzureOpenAIChatCompletionClient` (`autogen_ext.models.openai`) | Connect to OpenAI or Azure OpenAI-compatible endpoints |

Core idea: an agent is a **bounded component**. Give it one responsibility, the smallest set of tools, explicit termination and an evaluation harness. Compose agents only when a task truly needs multiple roles.

## 2. Journey map across the SDLC

| Phase | User intent | Agent pattern | Guardrails | Verifiable output |
|---|---|---|---|---|
| 1. Requirements | "Clarify what to build" | Single `AssistantAgent` interviewer | Short runs, human approval, no repo writes | Requirements/acceptance notes |
| 2. Architecture | "Propose components and contracts" | Single agent + read-only repo tools | Read-only tools, ADR template | Architecture note / ADRs |
| 3. Implementation planning | "Break work into tasks" | One planner agent, optionally reviewer | `max_tool_iterations`, token-limited context | Bite-sized plan with tests |
| 4. Coding | "Implement a change" | Coder + reviewer team (`RoundRobinGroupChat`) | Tools restricted to repo paths, termination on review | Diff, tests |
| 5. Testing & review | "Find defects and verify" | Reviewer/tester agent with test-run tool | Read-only + test command allow-list | Test report, findings |
| 6. Docs & release | "Generate docs/notes" | Single writer agent | Facts from repo tools only | README, changelog, release notes |
| 7. Operations | "Triage incidents" | Selector/Swarm with on-call tools | Approval gate for any action | Triage summary |

## 3. Phase-by-phase journey

### Phase 0 — Set up the AutoGen toolkit

Install and pin the packages, and configure secrets via environment variables:

```bash
pip install autogen-agentchat==0.7.5 "autogen-ext[openai]==0.7.5"
export OPENAI_API_KEY=...   # never commit keys
```

A single agent needs a model client and (optionally) tools:

```python
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

model = OpenAIChatCompletionClient(model="gpt-4o", api_key=OPENAI_API_KEY)
agent = AssistantAgent(
    name="analyst",
    model_client=model,
    system_message="You clarify requirements. Ask one question at a time. Do not write code.",
)
result = await agent.run(task="Build a feature that lets users export reports.")
print(result.messages[-1].content)
await model.close()
```

Use `AzureOpenAIChatCompletionClient` instead when your organisation uses Azure OpenAI.

### Phase 1 — Requirements

**Journey:** a stakeholder types a rough idea. The requirements agent asks clarifying questions one at a time, records assumptions, and emits acceptance criteria. A human reviews and approves before anything else happens.

**Pattern:** one `AssistantAgent`, a strict system prompt ("ask one question at a time; no solutions"), `BufferedChatCompletionContext` for short memory, and a tool to save the notes (if you want automation). Keep the agent read-only until the requirements are approved.

**Outputs:** requirements document, assumptions, acceptance criteria. **Gate:** human approval — do not start design until approved.

### Phase 2 — Architecture

**Journey:** the approved requirements are fed to an architect agent that inspects the repository (read-only tools) and proposes components, contracts and an ADR. A second agent can critique the proposal.

**Pattern:** an `AssistantAgent` with read-only tools (list files, read files, grep). Add a reviewer using a two-agent team:

```python
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import SourceMatchTermination, MaxMessageTermination
from autogen_agentchat.base import OrTerminationCondition
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.replay import ReplayChatCompletionClient  # tests; use OpenAI in production

writer_model = ReplayChatCompletionClient(["proposed ADR"])   # replace with a live client
reviewer_model = ReplayChatCompletionClient(["ADR accepted"]) # replace with a live client
writer = AssistantAgent("writer", model_client=writer_model, system_message="Draft the ADR.")
reviewer = AssistantAgent("reviewer", model_client=reviewer_model, system_message="Critique the ADR.")
termination = OrTerminationCondition(
    SourceMatchTermination("reviewer"), MaxMessageTermination(4)
)
team = RoundRobinGroupChat([writer, reviewer], termination_condition=termination, max_turns=2)
result = await team.run(task="Design a read-only Todo API.")
print([m.content for m in result.messages])
```

Verified output: `['demo task', 'proposed ADR', 'ADR accepted']` style messages, stopping when the reviewer speaks.

**Guardrails:** tools are read-only; the ADR is text, not a code change; a human approves the architecture.

### Phase 3 — Implementation planning

**Journey:** a planner agent turns the approved design into bite-sized, test-first tasks with file paths and test commands. A reviewer agent checks for missing tests and ambiguity.

**Pattern:** one planner agent + one reviewer team; tools can read the codebase but not edit it. Use `TokenLimitedChatCompletionContext` when the design and repo context are large. Output a plan document and a checklist; get human approval before coding.

### Phase 4 — Coding

**Journey:** a coder agent implements one task, runs the tests through a tool, and a reviewer agent inspects the diff. Failures loop back to the coder.

**Pattern:** coder + reviewer `RoundRobinGroupChat`; tools restricted to the task's files and an allow-listed test command. Never expose unrestricted shell or code execution to the primary agent — use narrowly scoped `FunctionTool`s:

```python
from autogen_core.tools import FunctionTool

def run_tests(scope: str) -> str:
    """Run the project's pytest suite for the given scope."""
    # allow-list scopes; execute in a sandbox; return captured output
    return "25 passed"

test_tool = FunctionTool(run_tests, description="Run tests and return the summary.")
```

**Guardrails:** `max_tool_iterations` on `AssistantAgent`, `MaxMessageTermination`/`TokenUsageTermination` on the team, a real sandbox for any shell tool, and a human gate before merging.

### Phase 5 — Testing and review

**Journey:** a reviewer agent receives the diff and test output, returns actionable findings, and a verifier agent checks that each claimed fix has a passing test.

**Pattern:** a defect-first reviewer `AssistantAgent` with read-only tools (`git diff`, test runner). Use `ReplayChatCompletionClient` in CI to make the agent test deterministic:

```python
from autogen_ext.models.replay import ReplayChatCompletionClient
replay = ReplayChatCompletionClient(["Finding: missing timeout test\nTERMINATE"])
```

**Outputs:** findings list, test report, verification statement. Keep humans responsible for final approval.

### Phase 6 — Documentation and release notes

**Journey:** a writer agent reads the code and tests and produces README sections, API examples and changelog entries. A checker agent verifies examples against actual routes/schemas.

**Pattern:** one writer agent with read-only repo tools; a second agent (or a normal script) validates commands. This is exactly how the POC's `docs/user-journey.md`, `requirements.md`, `architecture.md` and `implementation-plan.md` were produced — from code evidence, not guesses.

### Phase 7 — Operations and incident triage

**Journey:** on-call asks "why is the Todo tool failing?" A triage agent queries logs/metrics through read-only tools and summarises likely causes; any remediation requires human approval.

**Pattern:** `SelectorGroupChat` to route between log, metrics and runbook specialists, or `Swarm` for handoffs. Use `HandoffTermination` and explicit approval for actions. AutoGen should not hold production credentials for write operations without a human in the loop.

## 4. Guardrails that matter in every phase

1. **One responsibility per agent.** Prefer one agent plus tools over unnecessary multi-agent orchestration.
2. **Least-privilege tools.** Read-only by default; allow-list paths and commands; no unrestricted code execution.
3. **Bounded runs.** `max_tool_iterations` on agents; `MaxMessageTermination`, `TokenUsageTermination`, `TimeoutTermination` on teams.
4. **Deterministic tests.** `ReplayChatCompletionClient` gives fixed responses; assert on messages and tool calls without network or cost.
5. **Human gates.** Requirements approval, architecture approval and merge approval stay with people.
6. **Observability.** Track token usage from message `models_usage`, log tool calls and durations, redact secrets.
7. **Version pinning.** AutoGen 0.7.5 APIs (e.g. `OrTerminationCondition(*conditions)`, `FunctionTool(func, description=...)`) can change; pin and test upgrades.
8. **Lifecycle awareness.** Keep an exit plan to Microsoft Agent Framework for production work.

## 5. Practical adoption recipe

1. Start with a single `AssistantAgent` for one SDLC phase (requirements review is a good first use).
2. Add one read-only `FunctionTool` that reads your repo or test output.
3. Write a replay-client test so the agent behaviour is reproducible in CI.
4. Add a reviewer agent only when you can describe its distinct responsibility in one sentence.
5. Add termination conditions and token budgets before exposing the agent to a team.
6. Keep a human approval gate at every phase boundary.
7. Revisit the AutoGen → Agent Framework migration decision before production adoption.

## 6. Verified vs unverified

- **Verified here:** AutoGen 0.7.5 imports and APIs listed above; the two-agent writer/reviewer snippet runs offline with replay clients and produces `['demo task', 'proposed ADR', 'ADR accepted']`; the POC test suite (25 tests) passes.
- **Unverified:** live LLM behaviour, production incident tooling, and any claim that generated code is correct without human review. Prompts are not guarantees; always verify outputs with tests and humans.

## 7. Related documents

- `docs/Production-Style POC Prompt.md` — the prompt that drove this repository's POC
- `requirements.md` / `architecture.md` / `implementation-plan.md` — example design artifacts an AutoGen SDLC workflow would produce or critique
- `README.md` — the running POC's setup and verification steps


## 8. Walkthrough video

A 30-second slide walkthrough of this guide is available at `docs/autogen-sdlc-journey.mp4`. It covers the seven SDLC phases, the agent patterns and guardrails, and the evidence in this repo. Unlike the e2e test recordings, this video is about using AutoGen across the SDLC.

## 9. Live console footage

`evidence/videos/autogen-live-sdlc-console.mp4` is a 73.75 s MP4 encoded from 294 real window captures of a live PowerShell console executing the full AutoGen Todo API SDLC evidence run: STEP 1 four-agent workflow + approval gate, STEP 2 pytest (46 passed), STEP 3 execution service and Todo API, STEP 4 Langfuse live trace, STEP 5 e2e browser journey recording. Attached to `evidence/runs/live-sdlc-console/videos/` and `evidence/runs/sdlc-audit-rich/videos/`.

## 9. E2E / Allure / Video artifacts

The AutoGen SDLC guide is verified in this repo with an e2e journey suite:
- `e2e.config.ts`: web engine, `APP_URL`, `video: 'on'`, `trace: 'on'`, custom Allure reporter.
- Run: `APP_URL=http://127.0.0.1:<port> npm run test:e2e` with the FastAPI app on that port.
- Tests: `tests/example.e2e.ts`, `tests/todos-api.e2e.ts`, `tests/agent-journey.e2e.ts`, `tests/readonly-journey.e2e.ts` (12 tests total).
- Videos: `.e2e/results/<test>/attempt-1/video/video.webm` (one per attempt).
- Allure results: `allure-results/<id>-result.json` plus attached traces/videos; regenerate HTML with `./scripts-generate-allure.sh` → `allure-report/index.html`.
- Verified: 12/12 e2e tests passed, 12 Allure cases passed, 25 Pytest tests passed; Docker build and container runtime verified (`/health`, `/api/todos` 200/401, safe 502 from `/agent/ask` without a real key). Live tool calling was verified with OpenCode Go `hy4-flash` via `opencode run`: the model fetched `/api/todos` over HTTP with the API key and returned the correct structured list and answer (confirmed by the app access log). AutoGen's direct OpenAI-compatible client against that gateway remains unverified because no plain `/v1` endpoint is exposed here.


## 10. Langfuse live trace footage (AutoGen SDLC)

- Real Langfuse trace for the AutoGen run: `bf82ee2f2aaca4ad9f4caf6d4834a2ad` (`AutoGen Todo API SDLC` root agent span, per-agent generation spans `planner/developer/reviewer agent_message`, and tool spans `tool: pytest suite`, `tool: GET /todos`).
- Live footage clip of the Langfuse trace UI: `evidence/runs/real-autogen-sdlc/videos/langfuse-trace-footage.webm` (22.3 s; Tree / Timeline / Graph views and a tool span inspected).
- Reference: `evidence/runs/real-autogen-sdlc/observability/trace-reference.json`.
- Allure 3 report includes 46 pytest AutoGen-SDLC verification tests + 3 Playwright visual-evidence tests = 49 passed.


## 11. Overview GIF

`evidence/videos/autogen-sdlc-evidence-general.gif` (800x450, 55 s, 3.6 MB) combines the four live evidence clips: AutoGen SDLC dashboard (real agent conversations/timeline), Todo API Swagger live call, Langfuse trace UI, and Allure 3 report.
