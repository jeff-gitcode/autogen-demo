# Reconciliation — Source Document vs Current Implementation

Source of truth: `docs/Microsoft AutoGen Evidence & Visualization POC.md` (1,372 lines). I initially worked from the condensed `docs/autogen.evidence.prompt.md`; this report reconciles the actual build against the full document.

## Requirement IDs (section 1)

| ID | Requirement | Current status | Evidence / gap |
|---|---|---|---|
| R01 Execute AutoGen agents | Partial | Four `AssistantAgent`s and team exist in `src/agents/team.py`; real console run recorded in `evidence/console/`; live LLM still mocked. |
| R02 Visualize agent collaboration | Partial | Streamlit dashboard exists (`dashboard/streamlit_app.py`) with replay view; not yet browser-verified. |
| R03 Monitor LLM operations (Langfuse) | Partial | OpenTelemetry spans exist (`src/observability/tracing.py`); Langfuse exporter/live trace not implemented. |
| R04 Verify generated results | Done | `src/todo_api/routes.py`, 32 pytest tests passing. |
| R05 Record complete execution | Partial | Real console typescript captured; Playwright dashboard recording not implemented. |
| R06 Generate evidence reports | Partial | Existing Todo POC Allure 3 report is unrelated to this evidence platform; new evidence tests have no Allure bridge yet. |

## Architecture (section 3)

| Layer | Expected | Current |
|---|---|---|
| Streamlit dashboard | Start run, conversations, timeline, traces, tests, video, export | Read-only replay of events; six tabs; no start/export controls. |
| FastAPI execution service | 9 endpoints incl. `/stream` and `/tests` | Implemented `/runs`, GET list/detail, `/events`, `/evidence`, `/export`, `/cancel`. Missing `/stream`, `/tests`. Long work uses BackgroundTasks (not a managed worker). |
| AutoGen team | Planner/Developer/Reviewer/Tester, handoffs, termination | Four agents + RoundRobinGroupChat + SourceMatchTermination; handoffs not individually emitted. |
| Observability | OpenTelemetry + Langfuse + trace correlation | OTel in-memory spans; no Langfuse client or trace URL persistence. |
| Evidence/reporting | Playwright + Pytest + Allure + packages | JSONL/SQLite/manifest/ZIP exist; Playwright/Allure for this platform do not. |

## Directory structure (section 4)

Expected modular files (`src/agents/planner.py`, `developer.py`, ..., `src/orchestration/runner.py`, `termination.py`, `approvals.py`, `src/observability/event_store.py`, `event_schema.py`, `langfuse_client.py`, `src/api/main.py`, `runs.py`, `events.py`, `dashboard/app.py`, `playwright/...`, `scripts/...`). Current implementation consolidated roles into `team.py`, `store.py`, `schema.py`, `service.py`. Functionally partially equivalent but not the requested modular structure. Need to split into the documented files.

## Event schema (section 2, 5)

Expected `content` is a string in the illustrative schema; my schema uses `dict`. The condensed prompt asked for dict. Expected normalized event types: `run_started`, `run_completed`, `agent_started`, `agent_message`, `tool_started`, `tool_completed`, `llm_request`, `llm_response`, `approval_requested/granted/rejected`, `test_started/passed/failed`, etc. Current emits only `run_start`, `run_complete`, `approval_gate`, `approval`. Need full event taxonomy and `run_stream()` capture.

## Phases (sections 5–13)

| Phase | Expected | Current |
|---|---|---|
| 1 AutoGen team | Bounded task, streamed events, saved result | Team exists; no `run_stream()` capture; result not persisted. |
| 2 Evidence collection | Every required event, JSONL+SQLite, bounded size, redaction | Store exists; event taxonomy incomplete. |
| 3 OTel/Langfuse | Real trace in Langfuse, trace links | OTel only; unverified/absent Langfuse. |
| 4 Dashboard | 5 pages + live SSE | 6 tabs, replay-only; no SSE. |
| 5 Todo API | GET /todos verified, results stored | API + tests pass; results not attached to runs. |
| 6 Playwright | Dashboard journey recording | Not implemented. |
| 7 Allure | Allure results with screenshots/video | Not implemented for this platform. |
| 8 Packaging | evidence/runs/{id} full tree + manifest | Core files + empty dirs exist; agents/observability/tests/screenshots/videos content missing. |
| 9 Approval/retry/failure | G1–G4 gates, state machine, retry policy, sandbox | Single approval gate only; no state machine/retries/sandbox. |
| 10 Demo script | `scripts/start_demo.sh` full workflow | Missing. |

## Testing (section 14)

Current 32 tests cover schema, store, workflow approval, service, manifest, Todo API, tracing. Missing: failure scenarios (LLM failure, tool failure, Langfuse unavailable, recording failure, unauthorized tool), dashboard tests, Playwright E2E, security tests, observability correlation tests.

## Priority (section 16)

Milestone 1 (team + events + simple dashboard + Todo API + pytest) is mostly implemented but lacks full event taxonomy and `run_stream()` capture. Milestone 2 (OTel/Langfuse/live/Playwright/Allure) is partial. Milestone 3 (approvals/retries/export/CI/security) is partial (export and one approval gate exist).

## Corrective actions (next implementation order)

1. Refactor into the documented modular file structure; add explicit agent files and orchestration runner/termination/approvals.
2. Expand event schema/taxonomy; capture AutoGen `run_stream()` messages, tool calls and handoffs; persist `run.json`, `execution-summary.json`, `agents/conversations.json`.
3. Add `/runs/{id}/stream` (SSE) and `/runs/{id}/tests`; implement central state machine and retries.
4. Add Langfuse client with graceful no-op and trace-reference evidence file; live verification stays blocked without credentials.
5. Add Playwright test/recording of the dashboard and Allure bridge attached to each run id.
6. Fill evidence folders (tests XML/JSON, screenshots, videos, artifacts) and strengthen manifest validation.
7. Add G1–G4 approvals, sandbox/tool allowlist, failure tests, `scripts/start_demo.sh`, Docker Compose and GitHub Actions.
8. Run the final audit prompt from the source document and report verified vs unverified truthfully.

## Honest note

The console typescript in `evidence/console/console-demo.typescript` is real executed output from the current implementation. It is **not** yet the full AutoGen console footage requested in the source document; that should come from the completed Streamlit + Playwright workflow.
