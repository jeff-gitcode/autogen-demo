# Evidence Platform Architecture

## Components

- `src/todo_api`: deterministic Todo REST endpoint (`GET /todos`).
- `src/agents`: four AutoGen AgentChat agents: planner, developer, reviewer, tester.
- `src/orchestration`: workflow runner with run_id, timeouts, retry limits and human approval gate.
- `src/evidence`: event schema, JSONL writer, SQLite index, manifest builder and ZIP export.
- `src/observability`: OpenTelemetry spans and optional Langfuse exporter; no-op when unconfigured.
- `src/api`: FastAPI execution service with `/runs` endpoints; long work in background tasks.
- `dashboard/`: Streamlit pages for overview, conversations, timeline, observability, tests, video.
- `playwright/`: browser recording of the dashboard journey.
- `tests/`: unit, integration, API and e2e suites.

## Event schema

Every event: `event_id`, `run_id`, `timestamp`, `sequence`, `agent`, `event_type`, `status`, `trace_id`, `content`, `metadata`. Written to `evidence/runs/{run_id}/events.jsonl` with monotonic sequence and mirrored into SQLite (`runs`, `events`, `tests`, `artifacts`). Secrets are redacted before persistence.

## Flow

Client POST /runs → orchestrator starts background run → events persisted → dashboard reads/polls event stream → evidence package assembled → tests/recordings attached → manifest validated → Allure report generated.

No long-running agent work is tied to the HTTP request. Approval gates are explicit and recorded as events.
