# Todo AutoGen read-only proof of concept

A complete **learning POC**, not a production service. One AutoGen `AssistantAgent` uses exactly one read-only `get_todos()` tool. That tool calls an HTTP GET API. FastAPI serves both the mock Todo API and the agent endpoint.

> **Lifecycle warning:** Microsoft archived AutoGen in November 2026. It is no longer supported or maintained. For new production applications, use Microsoft Agent Framework instead. This POC intentionally demonstrates AutoGen as requested.

## Project files

- `requirements.md`, `architecture.md`, `implementation-plan.md`: design documents written before implementation
- `docs/user-journey.md`: guide to using AutoGen across an application SDLC (patterns, guardrails, verified APIs)
- `app/main.py`: GET `/api/todos` and `/internal/todos`, POST `/agent/ask`, auth, health
- `app/agent.py`: one agent, one tool, timeout, tool-call checks, token telemetry
- `app/tools.py`: the single read-only `get_todos()` tool and authoritative result capture
- `app/todo_client.py`: HTTP-only read interface, response validation, timeout
- `app/models.py`: request and response schemas
- `app/settings.py`: env-based configuration
- `tests/`: service, tool, agent (mocked LLM), API and integration tests

## Install and run (Python 3.11+)

```sh
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e '.[test]'
cp .env.example .env        # Windows: copy .env.example .env
# Edit .env; set OPENAI_API_KEY to a real key
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs . Keep everything bound to localhost; demo tokens are not for internet exposure.

## Test GET endpoint without an LLM

```sh
curl -H 'X-API-Key: local-demo-secret' http://127.0.0.1:8000/api/todos
```

Response (200):

```json
[
  {"id": 1, "title": "Learn AutoGen", "completed": false},
  {"id": 2, "title": "Build Todo GET API", "completed": true},
  {"id": 3, "title": "Write tests", "completed": false}
]
```

`/internal/todos` is the same read-only handler and is what the tool calls over HTTP by default.

## Test AutoGen through POST endpoint (requires OpenAI key and a tool-calling model)

```sh
curl -X POST http://127.0.0.1:8000/agent/ask \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: local-demo-secret' \
  -d '{"message":"Which Todos are incomplete?"}'
```

Example *shape* of response (text/tokens vary by model):

```json
{
  "answer": "Learn AutoGen and Write tests are incomplete.",
  "todos": [
    {"id": 1, "title": "Learn AutoGen", "completed": false},
    {"id": 3, "title": "Write tests", "completed": false}
  ],
  "tool_called": true,
  "usage": {"prompt_tokens": 0, "completion_tokens": 0}
}
```

Note: Tool-sourced `todos` is authoritative, but the LLM-written `answer` can still be inaccurate. For critical logic filter `todos` in your application instead of trusting the text.

## Automated tests

```sh
pytest -q
```

Automated tests do **not** use OpenAI or the network. They cover:

- Todo service: auth header, schema parsing, 500 errors, invalid payloads and timeouts.
- Todo tool: delegation, empty lists, failure propagation and read-only surface.
- Agent with mocked LLM: tool invocation, tool-sourced structured data, empty list, missing tool call, timeout and missing API key.
- API endpoints: health, auth (401), input validation (422), mocked agent success/failure and safe 502 errors.
- Integration: mock Todo API through the tool path, upstream failures, `/api/todos` schema and absence of write routes.

A live OpenAI tool-calling run must be tested separately after configuring a key.

## OpenAI-compatible bridge (AutoGen → OpenCode Go)

`src/gateway/opencode_v1.py` adds `/v1/models` and `/v1/chat/completions` to the evidence API, backed by `opencode run -m opencode-go/hy4-flash --format json`. AutoGen's `OpenAIChatCompletionClient` can call it with `model="opencode-go/hy4-flash"`, `base_url="http://127.0.0.1:<port>/v1"`, `api_key="local"` and explicit `model_info` (function_calling=True). Verified live response: `AUTOGEN_V1_OK` with real token usage.

## End-to-end tests (e2e)

The project is set up for [e2e](https://e2e.com/docs) (locators-only, no model/API key needed for these tests). Node.js 24.8+ or 22.22+ is required.

```sh
npm install
# In one terminal, start the app:
APP_API_KEY=local-demo-secret .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 3000
# In another terminal:
APP_URL=http://127.0.0.1:3000 npm run test:e2e
```

`e2e.config.ts` uses the web engine with `APP_URL` (default `http://localhost:3000`). The generated skill is in `.agents/skills/e2e/`, with an `AGENTS.md` pointer. Tests:

- `tests/example.e2e.ts`: the app opens (no model call).
- `tests/todos-api.e2e.ts`: `GET /api/todos` returns the seeded todos; missing API key returns 401.
- `tests/agent-journey.e2e.ts`: agent endpoint auth (401), validation (422) and safe 502 without an OpenAI key.
- `tests/readonly-journey.e2e.ts`: POST/PUT/PATCH/DELETE on Todo routes are unavailable.
- `tests/example.e2e.ts`: app opens and Swagger docs are reachable.
- Full journey suite: **12 tests passed**; Allure shows 12 passed cases with 12 videos and 12 traces attached.

Verified: `npx e2e doctor` passes (node/config/browser; no model configured, which is fine for model-less tests) and all 3 e2e tests pass against the local FastAPI app. No login/API key was configured because this setup uses locators and HTTP assertions only.

### Latest e2e journey clip report

`tests/autogen-evidence-journey.e2e.ts` records a real e2e clip of the AutoGen evidence dashboard (run selection, conversations, timeline, observability, test and video evidence tabs). `./scripts-generate-allure3-current.sh` builds a clean Allure 3 report from only the latest passing journey result, and `./scripts-serve-allure.sh <port> allure-report3` serves it.

### Allure 3 report (current)

Allure 3 is installed at `/home/jeffl/.local/allure3` (`allure@3.34.1`, Node 22+). Generate and serve the v3 report:

```sh
./scripts-generate-allure3.sh          # writes allure-report3/
./scripts-serve-allure.sh 14123 allure-report3
# From Windows: http://<WSL-IP>:14123/ (the serve script prints the IP)
```

The older Allure 2 artifacts remain in `allure-results/`, `allure-report/` and `scripts-generate-allure.sh` for comparison.

### Video and Allure report

`e2e.config.ts` sets `video: 'on'` and `trace: 'on'`, so every attempt records a WebM video and a trace page under `.e2e/results/<test>/attempt-1/`. A custom reporter (`e2e.allure-reporter.ts`) converts each finished test into `allure-results/<id>-result.json`, including the trace and video as attachments.

```sh
# After npm run test:e2e, regenerate the HTML report:
./scripts-generate-allure.sh
# Serve it over HTTP (required: the viewer loads JSON via fetch, blocked on file://)
./scripts-serve-allure.sh 14121
# From WSL: http://127.0.0.1:14121/  |  From Windows: http://<WSL-IP>:14121/ (the script prints the IP)
```

Verified (third report run): 3 e2e tests passed; Allure shows 3 passed cases with 3 traces and 3 videos attached. In this WSL setup the Allure CLI launcher cannot use the Windows JDK path, so the script invokes `io.qameta.allure.CommandLine` directly with the installed Windows Java. Adjust `JAVA` and `ALLURE_LIB` for other machines (on a normal Linux install with Java on PATH, `npx allure generate allure-results --clean -o allure-report` works).

## Docker (optional)

```sh
docker build -t todo-autogen-poc .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -e TODO_API_URL=http://127.0.0.1:8000 todo-autogen-poc
```

**Docker note:** The container cannot access itself via `127.0.0.1` to reach the API bound to its host interface. For a successful tool-calling `/agent/ask` run in Docker, use a separate Todo API container/service and set `TODO_API_URL` to its network hostname, or use host networking on a compatible local Linux setup. The basic container run is verified for `/health`, `/api/todos` (200 with key, 401 without) and a safe 502 from `/agent/ask` when no valid OpenAI key is configured.

## Adapting to an existing Todo service

Change `TODO_API_URL` and `TODO_API_KEY` to point to a route that implements GET `/internal/todos`. In `app/todo_client.py`, modify the path and response mapping if needed. Never forward the user's free-form text to an unchecked URL. For authenticated production APIs, replace demonstration static API-key authentication with real identity/access control and per-user authorization.

## Safety, limitations, acceptance criteria

- Tool is read-only; no POST/PATCH/DELETE capability is registered with the agent.
- The `/agent/ask` and Todo routes are protected with demonstration `X-API-Key` authentication.
- Bounded prompt size, HTTP timeout, agent timeout, and a maximum of one tool iteration.
- Captured `todos` are returned separately from generated natural-language text.
- Basic logging captures duration and token counts. Logs omit Todo content.
- No retries on non-idempotent calls (only GET is used); no database, persistence, rate limiting or user-scoped Todo identity.
- Before public deployment: implement TLS, proper user auth, quotas, rate limiting, monitoring, health checks of dependencies, secret manager, threat tests and dependency/security review.
- Live LLM run is **not** tested by the provided automated tests and may incur API cost.

### Verified vs unverified

- **Verified:** 25 automated tests pass; FastAPI routes, validation, auth, mocked agent flow, tool capture, mock API integration, error paths and read-only enforcement are covered.
- **Verified later:** Docker build and runtime (image `todo-autogen-poc`, container served `/health` 200, `/api/todos` 200 with key, 401 without, `/agent/ask` safe 502 without a real key).
- **Live tool call (OpenCode Go, not AutoGen client):** verified with `opencode run -m opencode-go/hy4-flash --auto` against a running FastAPI app; the model performed a real HTTP GET of `/api/todos` with the API key, returned the exact JSON (`id/title/completed`) and correctly identified todos 1 and 3 as incomplete. The app access log confirmed `GET /api/todos 200 OK`.
- **Unverified:** AutoGen's own `OpenAIChatCompletionClient` speaking directly to an OpenAI-compatible `hy4-flash` endpoint (OpenCode Go is only exposed through `opencode run`/ACP here, not a plain `/v1` gateway), and production-behaviour claims. To close that last gap, expose an OpenAI-compatible `base_url` for `hy4-flash` and set `OPENAI_API_KEY`/`OPENAI_MODEL` accordingly, then POST `/agent/ask` and confirm `tool_called: true`, non-empty `todos` and `answer`.

## References

- https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html
- https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/agents.html
- https://github.com/microsoft/autogen
- https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-autogen/
