# AutoGen Todo API — SDLC Evidence & Visualization POC

A complete Microsoft **AutoGen AgentChat** proof of concept plus an **evidence & visualization platform** that captures what the agents actually did, verifies the Todo API, records live browser footage, traces LLM operations with Langfuse, and reports test evidence with Allure 3.

![AutoGen SDLC live evidence overview](evidence/videos/autogen-sdlc-evidence-general.gif)

> The GIF above combines four live footage clips: AutoGen SDLC dashboard → Todo API Swagger call → Langfuse trace UI → Allure 3 report.
> **Lifecycle note:** Microsoft archived AutoGen in November 2026; this POC intentionally uses AutoGen 0.7.5 and keeps the evidence layer framework-independent (see `docs/Microsoft AutoGen Evidence & Visualization POC.md`).

## What is in this repository

| Area | Location | Purpose |
|---|---|---|
| Read-only AutoGen Todo POC | `app/` | One `AssistantAgent`, one read-only `get_todos()` tool, `GET /api/todos`, `POST /agent/ask` |
| Evidence & visualization platform | `src/` | Four-agent SDLC workflow, event store, execution service, evidence manifest, OTel/Langfuse, Todo API |
| Streamlit evidence dashboard | `dashboard/` | Overview, Conversations, Timeline, LLM Observability, Test Evidence, Video Evidence |
| OpenAI-compatible bridge | `src/gateway/opencode_v1.py` | `/v1/models` + `/v1/chat/completions` backed by `opencode run -m opencode-go/hy4-flash` |
| Tests | `tests/`, `playwright/tests/` | 46 pytest tests, 6 Playwright footage tests, 13 e2e journey tests |
| Evidence runs | `evidence/runs/` | `real-autogen-sdlc` is the primary run (events, conversations, trace, screenshots, videos, manifest) |
| Footage & GIF | `evidence/videos/` | Live evidence clips and `autogen-sdlc-evidence-general.gif` |
| Design docs | `docs/evidence-poc/`, `requirements.md`, `architecture.md`, `implementation-plan.md`, `docs/user-journey.md` | Architecture, audit, backlog, progress, workflows |

## Architecture

```mermaid
flowchart LR
    U[User / client] --> EAPI[Evidence API · FastAPI<br/>src/api/main.py]
    EAPI --> TODOS[Todo API<br/>GET /todos · src/todo_api]
    EAPI --> RUNS[Run service<br/>POST /runs · GET /runs/*]
    RUNS --> WF[AutoGen SDLC team<br/>planner → developer → reviewer → tester]
    WF --> STREAM[StreamCapture<br/>run_stream → normalized events]
    STREAM --> STORE[(Event store<br/>events.jsonl + SQLite)]
    STORE --> DASH[Streamlit evidence dashboard<br/>6 pages]
    STORE --> MAN[Evidence manifest<br/>SHA-256 + ZIP export]
    WF -. LLM calls .-> BRIDGE[OpenAI-compatible v1 bridge<br/>/v1/chat/completions]
    BRIDGE --> OPENCODE[OpenCode Go · hy4-flash]
    WF -. OTel spans .-> LF[(Langfuse v4<br/>SDK v5 / OTLP)]
    DASH -. trace link .-> LF
    PW[Playwright footage tests] --> DASH
    PW --> SWAG[Swagger UI]
    PW --> LF
    PW --> ALLURE[Allure 3 report]
    E2E[e2e journey suite] --> TODOS
    CI[GitHub Actions] --> PYTEST[pytest · 46]
    CI --> PW
```

| Layer | Component | Responsibility |
| --- | --- | --- |
| API | `src/api/main.py`, `service.py`, `events.py` | Todo API, `/runs` endpoints (SSE stream, tests, evidence, export, cancel) |
| Agent | `src/agents/team.py`, `src/orchestration/` | Four AutoGen agents, approval gates G1–G4, retries, state machine, `run_stream` capture |
| Model bridge | `src/gateway/opencode_v1.py` | OpenAI-compatible `/v1` adapter backed by `opencode run -m opencode-go/hy4-flash` |
| Tool | `src/orchestration/sandbox.py`, `app/tools.py` | Read-only `get_todos()`, command/path allowlist |
| Evidence | `src/evidence/` | Event schema, JSONL + SQLite store, manifest/hash validation, ZIP export |
| Observability | `src/observability/` | OpenTelemetry spans, Langfuse SDK v5 trace, trace reference |
| Visualization | `dashboard/streamlit_app.py` | Overview, Conversations, Timeline, LLM Observability, Test Evidence, Video Evidence |
| POC | `app/` | Read-only Todo `AssistantAgent` (`/api/todos`, `/agent/ask`) |
| Footage & tests | `playwright/tests/`, `tests/` | 6 Playwright footage tests, 46 pytest tests, 13 e2e tests |
| Reporting | `allure-report3/` (generated), `scripts/` | Allure 3 report, report/serve helpers |
| CI | `.github/workflows/evidence-poc.yml` | pytest + Playwright dashboard footage on GitHub Actions |

## Quick start

Requirements: Python 3.11+, Node.js 22/24 (for Playwright/e2e), Docker (optional), a local Langfuse instance for trace evidence.

```bash
# Python environment (uv recommended)
uv venv .venv --python 3.11
uv pip install --python .venv/bin/python -e '.[test]' \
  streamlit sqlmodel opentelemetry-api opentelemetry-sdk \
  opentelemetry-exporter-otlp-proto-http aiosqlite playwright langfuse allure-pytest

# Frontend test/report tooling
npm install
npx playwright install chromium
```

## Run the applications

**1. Evidence & visualization API** (includes Todo API, runs API and the v1 bridge):

```bash
.venv/bin/uvicorn src.api.main:app --host 127.0.0.1 --port 18304
# Swagger UI: http://127.0.0.1:18304/docs
curl http://127.0.0.1:18304/todos
```

**2. Streamlit evidence dashboard:**

```bash
.venv/bin/streamlit run dashboard/streamlit_app.py --server.address 127.0.0.1 --server.port 18501
# Open http://127.0.0.1:18501/ (from Windows use http://<WSL-IP>:18501/)
```

**3. Original read-only AutoGen POC:**

```bash
OPENAI_API_KEY=replace-with-your-key APP_API_KEY=local-demo-secret \
  .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 13100
curl -H 'X-API-Key: local-demo-secret' http://127.0.0.1:13100/api/todos
```

### AutoGen with a real model (OpenCode Go bridge)

`src/gateway/opencode_v1.py` exposes `/v1/models` and `/v1/chat/completions`, delegating each request to `opencode run -m opencode-go/hy4-flash --format json`. AutoGen's own `OpenAIChatCompletionClient` can use it:

```python
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo
client = OpenAIChatCompletionClient(
    model="opencode-go/hy4-flash", api_key="local", base_url="http://127.0.0.1:18304/v1",
    model_info=ModelInfo(vision=False, function_calling=True, json_output=True, family="unknown"),
)
```

Verified live response: `AUTOGEN_V1_OK` with real token usage. A real four-agent AutoGen SDLC run (`scripts/real_autogen_sdlc.py`) is stored in `evidence/runs/real-autogen-sdlc/`.

### Langfuse live trace

The AutoGen SDLC run has a real Langfuse trace `bf82ee2f2aaca4ad9f4caf6d4834a2ad` with agent spans (`AutoGen Todo API SDLC`, `planner/developer/reviewer/user agent_message`) and tool spans (`tool: pytest suite`, `tool: GET /todos`). Trace reference: `evidence/runs/real-autogen-sdlc/observability/trace-reference.json`. Credentials for the local Langfuse instance are read from a local env file and are never committed.

## Tests

```bash
# Python: AutoGen workflow, evidence, manifest, API, v1 bridge, failure scenarios
.venv/bin/python -m pytest -q            # 46 passed

# Playwright: live visual evidence footage (dashboard, Langfuse, Swagger, Allure)
npx playwright test --config playwright/playwright.config.ts   # 6 passed

# e2e journey suite (spa app on a free port)
OPENAI_API_KEY=replace-with-your-key APP_API_KEY=local-demo-secret \
  .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 13100 &
APP_URL=http://127.0.0.1:13100 npm run test:e2e   # 13 passed
```

Latest verification (this workspace): **46 pytest passed**, **6 Playwright footage tests passed**, **13 e2e tests passed**, Docker image built and smoke-tested, Langfuse live trace verified.

## Allure 3 report

Allure 3 (`npm allure@3.34.1`) reports pytest + Playwright results together with run metadata:

```bash
.venv/bin/python -m pytest -q --alluredir=allure-results-pytest --clean-alluredir
cp allure-results-pytest/* allure-results/
npx playwright test --config playwright/playwright.config.ts
/usr/bin/node /home/jeffl/.local/allure3/node_modules/allure/cli.js generate --clean \
  --output ./allure-report3 --name "AutoGen SDLC - verification evidence"
./scripts-serve-allure.sh 14134 allure-report3   # open the printed WSL / Windows URL
```

The report contains **52 passed cases** (46 pytest AutoGen-SDLC verification tests + 6 Playwright footage tests), run metadata (`run.id=real-autogen-sdlc`, `framework=autogen-agentchat 0.7.5`, `model=opencode-go/hy4-flash`, `langfuse.trace`, `todo.api`), plus screenshots, video and trace attachments. Served reports are WSL-only after `file://` does not work for Allure's JSON fetches.

## Evidence package

Each run lives in `evidence/runs/<run_id>/`:

```
run.json, events.jsonl, execution-summary.json, manifest.json
agents/conversations.json
observability/trace-reference.json
tests/pytest-results.xml, tests/pytest-output.txt
screenshots/*.png
videos/*.webm
```

The primary run is `evidence/runs/real-autogen-sdlc` (manifest valid, 46 files, SHA-256 for every file).

### Footage and GIF

| File | Content | Length |
|---|---|---|
| `evidence/videos/autogen-sdlc-evidence-general.gif` | Combined overview GIF: AutoGen dashboard → API → Langfuse → Allure | 55 s |
| `evidence/runs/real-autogen-sdlc/videos/autogen-sdlc-dashboard-footage.webm` | Real AutoGen run dashboard (conversations, timeline, tests) | 14.2 s |
| `evidence/runs/real-autogen-sdlc/videos/api-swagger-footage.webm` | Live Swagger `GET /todos` Try it out → 200 response | 9.2 s |
| `evidence/runs/real-autogen-sdlc/videos/langfuse-trace-footage.webm` | Langfuse trace UI (Tree/Timeline/Graph, tool span) | 22.3 s |
| `evidence/runs/real-autogen-sdlc/videos/allure-report-footage.webm` | Allure 3 report overview, test detail, attachments | 9.4 s |
| `evidence/runs/real-autogen-sdlc/videos/tools-live-visual-evidence.webm` | Continuous walkthrough of all four tool UIs | 30.4 s |
| `evidence/videos/autogen-live-sdlc-console.mp4` | Live console SDLC run (pytest, workflow, service, Langfuse, e2e) | 73.8 s |

Regenerate footage: `npx playwright test --config playwright/playwright.config.ts` (Playwright writes videos under `playwright/evidence/playwright-results/`). Allure attachments include every screenshot and video.

## Docker

```bash
docker build -t autogen-evidence-poc .
docker run --rm -p 127.0.0.1:18000:8000 autogen-evidence-poc   # /runs, /todos, /docs
docker compose config                                          # compose file validated
```

Docker build was verified: container served `/runs` and `/todos` with HTTP 200. Docker Compose provides `evidence-api` and `dashboard` services.

## Documentation

- `docs/Microsoft AutoGen Evidence & Visualization POC.md` — full source design (1,372 lines)
- `docs/evidence-poc/ARCHITECTURE.md`, `FINAL_AUDIT.md`, `IMPLEMENTATION_BACKLOG.md`, `PROGRESS.md`, `RECONCILIATION.md`
- `docs/evidence-poc/agent-workflow.md`, `observability.md`, `testing.md`, `evidence-management.md`, `demo-guide.md`, `troubleshooting.md`
- `docs/user-journey.md` — how to use AutoGen across an application SDLC, with all evidence artifacts
- `requirements.md`, `architecture.md`, `implementation-plan.md` — POC design docs written before code
- `docs/prompts-e2e-autogen-sdlc.md` — ordered prompts used to generate the e2e journey

## Verified vs unverified

**Verified in this workspace:**
- 46 pytest tests passed; 6 Playwright footage tests passed; 13 e2e tests passed.
- Real AutoGen four-agent run through `OpenAIChatCompletionClient` + OpenCode Go bridge (`hy4-flash`).
- Live Langfuse trace with agent/tool spans (trace page HTTP 200, footage recorded).
- Live Todo API over HTTP + Swagger `GET /todos` 200; Docker image build and smoke test.
- Allure 3 report: 52 passed cases with metadata, screenshots, video and trace attachments.
- Evidence manifest valid with SHA-256 for 46 files.

**Not verified / known limits:**
- GitHub-hosted CI run (workflow steps were verified locally; `.github/workflows/evidence-poc.yml`).
- A direct OpenAI key was not used; `opencode-go/hy4-flash` was used via the v1 bridge.
- e2e journey tests use deterministic/mocked agent paths (no live LLM required).
- Under WSL the Allure CLI launcher needs a Windows JDK path; the helper scripts invoke the Allure classpath directly.

## References

- https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html
- https://github.com/microsoft/autogen
- https://langfuse.com/docs
- https://allurereport.org/docs/
- https://playwright.dev/docs/test-use-options
