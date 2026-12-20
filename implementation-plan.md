# Implementation plan — Read-only Todo AutoGen POC

Step-by-step plan derived from `requirements.md` and `architecture.md`.

## Phase 1 — Requirements (done)

- Analysed FR-01..FR-10, technical constraints and testing requirements.
- Recorded assumptions (in-app mock API, OpenAI-compatible tool-calling model, demo auth) and acceptance criteria in `requirements.md`.

## Phase 2 — Architecture (done)

- Defined API, agent, tool, service and infrastructure layers and their responsibilities in `architecture.md`.
- Defined `/api/todos`, `/internal/todos` and `/agent/ask` contracts.
- Decision: tool-captured data is authoritative; agent text is advisory only.

## Phase 3 — Implementation

1. Confirm project skeleton and dependencies in `pyproject.toml` (FastAPI, HTTPX, Pydantic, AutoGen AgentChat, AutoGen OpenAI ext, pytest).
2. Infrastructure: keep `app/settings.py` env-based config and cached `get_settings()`; keep logging setup in `app/main.py`.
3. Contracts: keep `app/models.py` (`Todo`, `AskRequest`, `Usage`, `AskResponse`) with validation.
4. Service layer: keep/extend `app/todo_client.py` HTTP-only `list_todos()` with timeout, `X-API-Key`, status checks and Pydantic validation; ensure failures map to `TodoServiceError`; add explicit timeout coverage.
5. Tool layer: define `get_todos()` in a dedicated module (`app/tools.py`) that calls the service, captures exact validated output for the response, and returns plain dictionaries.
6. Agent layer: keep/extend `app/agent.py` with one `AssistantAgent`, system prompt enforcing read-only behaviour, `max_tool_iterations=1`, timeout, tool-call verification, token aggregation and no LLM-authored structured data.
7. API layer: keep/extend `app/main.py` with `/health`, `GET /api/todos` + `GET /internal/todos`, `POST /agent/ask`, DI for settings/client, API-key auth and safe 401/422/502 responses.
8. Packaging: ensure `.env.example`, `.gitignore`, `.dockerignore`, `Dockerfile` are correct and secrets are never committed.

## Phase 4 — Testing

1. Service unit tests: success parsing/auth, 500 response, invalid JSON/schema, timeout.
2. Tool unit tests: delegates to service, empty list, failure propagation, read-only (no write methods).
3. API endpoint tests: health, auth failures, Todo schema, validation (422), mocked agent success/failure.
4. Agent tests with mocked LLM/agent result: tool called, structured data from tool, empty list, no tool call → error, timeout → error.
5. Integration test: mock Todo API transport wired through tool and agent path using a fake agent result where needed; no real OpenAI calls.
6. Run `pytest -q`; fix all failures; report pass counts and what remains unverified (live LLM, Docker runtime).

## Phase 5 — Documentation

1. Update `README.md` with install, configuration, example requests/responses, tests and Docker instructions.
2. Document safety, limitations, lifecycle warning and acceptance-criteria status.
3. Final check: run tests again, verify all FR mapped to code/tests, report tested vs unverified.
