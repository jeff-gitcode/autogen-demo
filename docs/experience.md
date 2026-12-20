# Experience — Lessons Learned from the AutoGen SDLC Evidence Session

A practical retrospective from building the AutoGen Todo POC, the Evidence & Visualization platform, and its live visual evidence pipeline. Keep this file updated as the repo evolves.

## 1. Process lessons

1. **Use the source document as the contract.** The 1,372-line `docs/Microsoft AutoGen Evidence & Visualization POC.md` was the real spec. Implementing from a condensed prompt first caused rework (missing phases, `run_stream`, approvals, etc.). Always reconcile the implementation against the full source doc and record gaps in an audit/coverage matrix.
2. **Design before code.** `requirements.md`, `architecture.md`, `implementation-plan.md` and a task backlog with acceptance criteria + verification method made the work traceable. Use `docs/evidence-poc/IMPLEMENTATION_BACKLOG.md` and `PROGRESS.md` as persistent state across long sessions.
3. **"Real evidence" means actual tool output.** Slides, rendered text cards and replayed scripts are not live evidence. The user rejected: the slide video, the console transcript rendered as frames, and a screenshot slideshow. Accepted: continuous Playwright footage of the real UIs, a real Langfuse trace screenshot, real Swagger Try-it-out, real pytest and Docker output.
4. **Never fabricate success.** If a live key/service is missing, implement the path, use a clearly labelled mock, and report what is unverified. Later: real OpenCode Go bridge + real Langfuse trace closed those items properly.
5. **Verify frames and files, not assumptions.** After recording, extract frames (ffmpeg) and look at them. After generating an Allure report, check `missed: false` and attachment counts. After building a Docker image, run and curl it.
6. **Keep secrets out of everything.** Read keys programmatically from env/local files; never echo them; never commit `.env`; redact events before persistence. Use `gh auth token` via `GIT_ASKPASS` instead of URLs with credentials.
7. **Prune generated artifacts before pushing.** Tracked size went 150 MB → 22 MB after gitignoring `allure-report3/`, `allure-results-*/`, `playwright/evidence/` and raw frame directories.

## 2. AutoGen 0.7.5 lessons

- `AssistantAgent` + `RoundRobinGroupChat` + termination conditions work well for a bounded four-role workflow.
- `OrTerminationCondition(a, b)` takes `*conditions`, not a list. `SourceMatchTermination` must name an agent that actually speaks before `MaxMessageTermination` stops the team; otherwise the tester never responds (seen with 4-message cap: user, planner, developer, reviewer, stop).
- Capture real execution with `team.run_stream(task=...)` → `TaskResult` / `TextMessage` / `ToolCallRequestEvent` / `ToolCallExecutionEvent` / `HandoffMessage`.
- `FunctionCall` (from `autogen_core._types`) is a dataclass, not Pydantic — use `vars()`; `FunctionExecutionResult` requires `name`, `content`, `call_id`, `is_error`.
- `OpenAIChatCompletionClient` needs explicit `model_info=ModelInfo(...)` for non-OpenAI model names (`ValueError: model_info is required...`); missing `structured_output` is only a warning today.
- Sharing one `ReplayChatCompletionClient` between agents exhausts its scripted responses; use separate replay clients per agent in tests.
- AutoGen is archived (Nov 2026) — pin `autogen-agentchat==0.7.5`, `autogen-ext[openai]==0.7.5` and document the Agent Framework migration path.

## 3. Real model access via OpenCode Go

- OpenCode Go has **no native OpenAI `/v1` endpoint**. `opencode serve` is a Windows-side web UI (unreachable from WSL; `/v1/models` returns HTML).
- `opencode run -m opencode-go/hy4-flash --format json --auto` works from WSL and emits JSON rows (`step_start`, `text`, `tool_use`, `step_finish` incl. token usage).
- Built `src/gateway/opencode_v1.py` — an OpenAI-compatible `/v1/models` + `/v1/chat/completions` adapter around `opencode run` — and verified AutoGen's own `OpenAIChatCompletionClient` through it (`AUTOGEN_V1_OK`, real token usage). Label it clearly as an adapter, not an OpenCode feature.
- Local Ollama was a dead end here (no models pulled; GPU 6 GB); the user wanted OpenCode Go, not local Ollama.

## 4. Langfuse lessons

- Local Langfuse 4.101.0 runs in **`events_only` mode**: the public `/api/public/traces` read API and `/api/public/events` are disabled (`404`). Verify ingestion via the SDK-generated trace ID + UI URL, or the UI itself.
- OTLP ingest (without SDK) needs `POST /api/public/otel/v1/traces`, `Authorization: Bearer sk-lf-...` and `langfuse-project-id: <project-id>`; Basic public:secret auth returned 200 on empty POST but ingested nothing.
- **SDK v5** is the reliable path: `lf.start_as_current_observation(trace_context={'trace_id': tid}, name=..., as_type='agent'|'generation'|'tool', ...)`; nested `with` blocks create parent/child spans; `lf.get_trace_url(trace_id=...)`.
- A single generic generation span is weak evidence. Create a real trace with agent spans per AutoGen message plus tool spans (`tool: pytest suite`, `tool: GET /todos`).
- The Langfuse UI requires sign-in (`/auth/sign-in`, inputs `input[name=password]`, email via `input[name=email]`); credentials live in the local langfuse-demo `.env` and are loaded at runtime only.

## 5. Evidence platform lessons

- Separate **facts from claims**: tool/API results (`todos`, pytest output, trace refs, hashes) are authoritative; LLM prose is advisory.
- Event schema: `event_id, run_id, timestamp, sequence, agent, event_type, status, trace_id, content, metadata`; normalized types (`run_started`, `agent_message`, `tool_started/completed`, `approval_*`, `test_*`, `llm_*`); redact secrets at write.
- Persist `events.jsonl` + SQLite; per-run tree: `run.json`, `events.jsonl`, `execution-summary.json`, `agents/conversations.json`, `observability/trace-reference.json`, `tests/`, `screenshots/`, `videos/`, `manifest.json`.
- Manifest with SHA-256 of every file; rebuild it after adding ANY artifact or it validates false. Export to ZIP after rebuilding.
- Commit `evidence/runs/real-autogen-sdlc` (the primary run) so the dashboard and CI have data.

## 6. Testing, Playwright, Allure, e2e

- Pytest: `pytest` console script does not put the repo root on `sys.path` in CI — use `python -m pytest` or `[tool.pytest.ini_options] pythonpath = ["."]`.
- `allure-pytest` must be installed wherever `tests/conftest.py` imports `allure` (CI missed it first).
- Streamlit renders hidden tab panels in the DOM: scope Playwright locators to `page.getByRole('tabpanel', { name: '...' })`; `getByText` otherwise matches hidden nodes and `toBeVisible()` fails.
- Playwright recording: `video: 'on'`, `screenshot: 'on'`, `trace: 'on'`; `testInfo.attach(name, { path, contentType })` makes screenshots appear in Allure.
- Allure 3 (npm `allure@3.34.1`): no `--results-dir` flag (reads `allure-results/`), so swap dirs if needed; `file://` never works (JSON fetch), serve over HTTP; under WSL the CLI shell wrapper needs a Java path — invoke `io.qameta.allure.CommandLine` with the Windows JDK and Windows-form classpath.
- e2e (e2e-inc/e2e) gotchas: `test` from `@e2e-dev/web`, `expect` from `e2e`; `screen` has semantic getters only (`getByRole/getByText`, no `locator`); ambiguous text fails with `LOCATOR_AMBIGUOUS`; use `toHaveCount`; imports must be ESM; relative `webServer` paths depend on cwd.
- Fixed sleeps are discouraged; for footage dwell use an assertion-backed `expect.poll(() => Date.now())` or a deliberate short `waitForTimeout` in a demo test.

## 7. WSL / Windows environment

- The Windows browser cannot reach WSL `127.0.0.1` for services bound only to loopback; bind `0.0.0.0` and use the WSL IP (`hostname -I`) — verified via PowerShell `Invoke-WebRequest`.
- Many ports are occupied (3000, 8000, 5432, 6379, 8123, 3031...). Check with `ss -ltn` and pick free ports (18304, 18501, 141xx).
- No terminal emulator (`xterm`/Windows Terminal) and no root for apt. Real console footage was captured by launching a visible PowerShell console via `Start-Process` and capturing its window with .NET `CopyFromScreen` (find window by `EnumWindows` title, not `MainWindowTitle`). Browser UI footage came from Playwright video, which is cleaner and easier.
- `pkill -f 'pattern'` can match the invoking shell itself when the pattern appears in its command line — prefer PID files.
- GitNexus: the preinstalled Windows build has an invalid ELF binary in WSL. Install Linux-native GitNexus under `~/.local/npm-global`, run `gitnexus analyze .` (FTS needs no `--skip-fts`), then `context`/`query`/`trace` work. Repo must be a git repo.

## 8. Docker and CI

- The Dockerfile must copy `src/` and `dashboard/` and install runtime deps (streamlit, sqlmodel, opentelemetry, aiosqlite, otlp exporter). Verified: image built, container served `/runs` and `/todos` 200.
- Container cannot reach itself via `127.0.0.1`; use a separate Todo service/host networking for `/agent/ask` inside Docker.
- GitHub Actions: `python -m pytest`, `allure-pytest` installed, Playwright `webServer` must work without `.venv` (shell fallback), run only self-contained footage tests in CI (dashboard + autogen; Langfuse/Swagger/Allure footage tests need local services).
- `gh repo create autogen-demo --private --source=. --remote=origin --push` works; later `git push` needed `GIT_ASKPASS` calling `gh auth token` because no credential helper was configured.

## 9. Reusable checklist

- [ ] Read the full source doc; write requirements/architecture/plan/backlog.
- [ ] Implement with strict layer separation and typed schemas.
- [ ] Tests: unit + integration + API + failure + UI footage; run them; fix.
- [ ] Real runs persisted under `evidence/runs/<id>/` with valid manifest.
- [ ] Real Langfuse trace (agent + tool spans) with trace-reference.json.
- [ ] Live footage per tool (Playwright video) and/or overview GIF; verify frames.
- [ ] Allure 3 report from pytest + Playwright with run metadata and attachments; serve over HTTP.
- [ ] Docker build + smoke; CI green on GitHub.
- [ ] README with architecture diagram + embedded GIF + verified/unverified section.
- [ ] Never claim unverified items; list them explicitly.

## 10. What to do differently next time

- Start from the full source doc and build a coverage matrix before coding.
- Build the evidence/visualisation layer first, then add agent features (matches the doc's priority).
- Use real tool UIs (Playwright footage) instead of hand-rendered frames whenever possible.
- Keep ports/paths configurable and add one-command scripts per evidence pipeline.
- Keep this `docs/experience.md` updated after each milestone.
