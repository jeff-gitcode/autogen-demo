# Architecture — Read-only Todo AutoGen POC

## 1. Component structure

```
client ──POST /agent/ask──► API layer (app/main.py)
                                 │  DI: settings, TodoClient
                                 ▼
                          Agent layer (app/agent.py)
                          one AssistantAgent + one get_todos() tool
                                 │  tool call
                                 ▼
                          Tool layer (get_todos closure)
                          validates/captures tool output
                                 │  HTTP GET
                                 ▼
                          Service layer (app/todo_client.py)
                          httpx async client, timeout, response validation
                                 │
                                 ▼
                          Mock Todo API (GET /internal/todos, aliased /api/todos)

Infrastructure: app/settings.py (env config), logging, dependency injection in app/main.py.
Contracts: app/models.py (Pydantic request/response models).
```

## 2. Responsibilities

- **API layer** — FastAPI endpoints (`/health`, `/api/todos`, `/internal/todos`, `/agent/ask`); request validation via `AskRequest`; response models via `AskResponse`/`Todo`; demo API-key auth; maps domain errors to safe HTTP responses.
- **Agent layer** — Builds one `AssistantAgent` per request with an OpenAI-compatible model client, a read-only system message, a single tool iteration and an agent timeout; verifies the tool was actually called; aggregates token usage; never trusts the LLM for the structured Todo list.
- **Tool layer** — `get_todos()` closure calls `TodoClient.list_todos()`, records the exact validated result in a request-local variable, and returns plain dictionaries to the agent. No write tool exists.
- **Service layer** — `TodoClient` performs `GET /internal/todos` with `X-API-Key`, timeout, HTTP status checks and Pydantic validation of the payload; raises `TodoServiceError` on failure.
- **Infrastructure layer** — `pydantic-settings` reads `.env` with safe defaults; `get_settings()` is cached; logging is configured once; FastAPI `Depends` provides settings and a per-request `TodoClient` with guaranteed close.

## 3. API contracts

### GET /api/todos (and GET /internal/todos)

- Auth: `X-API-Key: <APP_API_KEY>`.
- 200: `[{"id": 1, "title": "Learn AutoGen", "completed": false}, ...]`.
- 401: invalid/missing key; safe static detail.

### POST /agent/ask

- Auth: `X-API-Key: <APP_API_KEY>`.
- Request: `{"message": "Which Todos are incomplete?"}` with `1 <= len(message) <= 500`.
- 200:
  ```json
  {
    "answer": "Learn AutoGen and Write tests are incomplete.",
    "todos": [{"id": 1, "title": "Learn AutoGen", "completed": false}],
    "tool_called": true,
    "usage": {"prompt_tokens": 12, "completion_tokens": 8}
  }
  ```
- 422: invalid request body.
- 502: Todo service failure, agent timeout or agent error; generic detail, details only in logs.

## 4. Architectural decisions

1. **One agent, one tool** — satisfies the prompt and avoids unnecessary multi-agent orchestration.
2. **Tool output is authoritative** — the agent may write prose, but `todos` in the response is the exact validated list captured by the tool, preventing hallucinated records.
3. **HTTP boundary between tool and Todo API** — mirrors a real existing service; the mock is just an in-app handler that can be replaced with `TODO_API_URL`.
4. **Per-request agent and client** — no shared mutable state; model client and HTTP client are always closed in `finally`.
5. **Bounded execution** — `max_tool_iterations=1`, `AGENT_TIMEOUT_SECONDS`, `TODO_TIMEOUT_SECONDS`, message length cap; no code-execution tool.
6. **Safe failures** — upstream errors/timeouts map to 502 with static details; secrets and Todo content are omitted from logs.
7. **Explicit lifecycle note** — AutoGen usage is intentional; README links Microsoft Agent Framework migration guidance.

## 5. Framework lifecycle risk

Microsoft archived AutoGen in November 2026 and recommends Microsoft Agent Framework for new production work. This POC uses `autogen-agentchat`/`autogen-ext[openai]` 0.7.5 as requested. Risks: no future security fixes, API drift, dependency pinning required. Mitigation: small surface area, pinned versions, documented migration path; the POC is learning-only, not for production deployment.
