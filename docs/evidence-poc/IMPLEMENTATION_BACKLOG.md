# AutoGen Evidence & Visualization POC — Implementation Backlog

Source: `docs/autogen.evidence.prompt.md`. Status values: `todo`, `in_progress`, `done`, `blocked`, `unverified`.

| Task ID | Description | Dependencies | Acceptance criteria | Verification method | Status |
|---|---|---|---|---|---|
| T01 | Inspect repo and preserve existing Todo POC/e2e work | — | Existing tests still pass | `pytest -q`, `npm run test:e2e` (with app) | done |
| T02 | Write requirements/architecture for evidence platform | T01 | Design docs exist; storage/event schema defined | File review | done |
| T03 | Scaffold `src/` package, pyproject deps, env example | T02 | Importable modules; pinned deps | `python -c import ...` | done |
| T04 | Todo API `GET /todos` with deterministic seed data | T03 | 200/schema/empty/error handling | pytest API tests | done |
| T05 | Structured event collection (JSONL + SQLite, redaction) | T03 | Event schema valid; ordered; concurrent-safe | unit tests | done |
| T06 | AutoGen four-agent team with handoffs/termination/gates | T03,T05 | Planner→Developer→Reviewer→Tester emits events | mocked LLM integration test | done |
| T07 | FastAPI execution service (`/runs` endpoints) | T05,T06 | Validation; state; no request-bound long jobs | API tests | done |
| T08 | Evidence manifest, run.json, export ZIP | T05 | Required files/hashes validated; export works | unit + API tests | done |
| T09 | Streamlit dashboard pages 1–6 with live updates | T07 | Pages render; live event stream | browser test | done |
| T10 | OpenTelemetry + Langfuse integration | T05 | Spans/trace ids captured; graceful degradation | unit test with fake exporter; live unverified | done |
| T11 | Pytest unit/integration/API/failure tests | T03–T08 | Deterministic mocks; no secrets | `pytest -q` | done |
| T12 | Playwright browser recording journey | T09 | Videos/traces/screenshots under run id | `npx playwright test` | todo |
| T13 | Allure bridge for Playwright/e2e evidence | T12 | Allure results with real statuses/attachments | Allure 3 generate | todo |
| T14 | Docker Compose local setup + GitHub Actions | T03–T13 | Services start; CI runs tests | docker compose config | todo |
| T15 | Demo script and documentation set | T14 | `scripts/start_demo.sh` validates and runs | end-to-end demo | todo |
| T16 | Final audit vs master prompt | T15 | Coverage matrix; verified vs unverified | audit report | todo |
