# Requirements — Read-only Todo AutoGen POC

Source of truth: `docs/Production-Style POC Prompt.md`. This document captures the analysed requirements, assumptions and acceptance criteria before implementation.

## 1. Goal

Build a proof of concept where a user asks for Todo items in natural language and receives both a natural-language answer and the structured Todo data. The application can **read only**; no create, update or delete operations are supported anywhere in the agent surface.

## 2. Functional requirements

| ID | Requirement |
|----|-------------|
| FR-01 | Expose `GET /api/todos`. |
| FR-02 | Return Todo items containing `id`, `title` and `completed`. |
| FR-03 | Expose `POST /agent/ask`. |
| FR-04 | Accept natural-language user requests. |
| FR-05 | Implement exactly one AutoGen `AssistantAgent`. |
| FR-06 | Register `get_todos()` as an AutoGen tool. |
| FR-07 | The agent must invoke `get_todos()` for Todo queries. |
| FR-08 | Return structured Todo data and a natural-language answer. |
| FR-09 | Handle empty lists and API failures gracefully. |
| FR-10 | Disallow create, update and delete operations. |

## 3. Technical requirements

- Python 3.11+, Microsoft AutoGen AgentChat, FastAPI, Pydantic, HTTPX, pytest.
- Environment-variable configuration, async programming, OpenAI-compatible LLM client, Docker support.
- Clean separation of API, agent, tool, service and infrastructure layers (SOLID where practical).
- One agent and one read-only tool; no unrestricted code execution and no unnecessary multi-agent orchestration.
- Validate all API inputs and outputs; enforce timeouts; protect secrets; return safe error responses.
- Log agent and tool execution and track token usage; prevent hallucinated Todo records.

## 4. Testing requirements

1. Unit tests for Todo services.
2. Unit tests for Todo tools (including empty list and read-only behaviour).
3. API endpoint tests.
4. Agent tests using mocked LLM/tool responses (no real OpenAI calls).
5. Integration tests using a mock Todo API.
6. Tests for API failures and timeouts.
7. Tests verifying that only read operations are permitted.

## 5. Assumptions

- A mock Todo API is served by this same FastAPI app for the POC; the agent talks to it over HTTP, so swapping in a real Todo service only requires changing `TODO_API_URL`.
- An OpenAI-compatible model with function/tool calling is available via `OPENAI_API_KEY`. No live LLM call is made in automated tests.
- Demo static API-key auth is sufficient for localhost learning; it is not production identity/access control.
- `GET /internal/todos` is the internal upstream endpoint used by the tool. FR-01 is satisfied by a public read-only alias `GET /api/todos` backed by the same handler.
- AutoGen is archived/maintenance-mode; the POC intentionally uses it as requested and documents the lifecycle risk rather than silently swapping frameworks.

## 6. Acceptance criteria (Definition of Done)

- App starts and serves `GET /api/todos` (and the internal alias) with `id`, `title`, `completed`.
- `POST /agent/ask` accepts a natural-language message, invokes `get_todos()`, and returns `answer`, `todos`, `tool_called` and `usage`.
- Structured `todos` come only from tool output, never from the LLM; empty lists and upstream errors are handled safely.
- No create/update/delete capability is registered or reachable through the agent.
- Inputs and outputs are validated; timeouts and safe error responses are in place; secrets are not logged.
- Automated tests cover all testing requirements and pass; anything not verified (e.g. live LLM) is reported explicitly.
- README documents install, configuration, example requests/responses, tests and Docker usage.

## 7. Out of scope

Create/update/delete APIs, databases/persistence, user-scoped Todo identity, production auth/rate limiting, RAG/vector stores, multi-agent orchestration and arbitrary code execution tools.
