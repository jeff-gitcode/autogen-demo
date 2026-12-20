# Prompts — Generate an End-to-End User Journey with e2e for an AutoGen Todo App SDLC, with Video and Allure Report

These prompts are meant to be given **in order** to a coding agent in a project that has the AutoGen Todo POC, the `e2e` framework and the `gitnexus-exploring` skill available. Each prompt is self-contained and states what to produce and how to verify. Replace `<...>` placeholders only where noted.

Grounded facts in this repository (as of this setup): Node.js 24.22.3; `e2e@0.26.1`, `@e2e-dev/web@0.17.2`; config `e2e.config.ts` (web engine, `APP_URL` default `http://localhost:3000`); `test:e2e` script; generated skill at `.agents/skills/e2e/SKILL.md`; AutoGen 0.7.5; GitNexus index at commit `fe7e659`.

---

## Prompt 1 — Explore the repo and derive the journey

```text
Use the gitnexus-exploring skill to explore this repository. Index it if the index is stale (gitnexus analyze), then report:
1. The main execution flow from POST /agent/ask to Todo data, with file paths and callers/callees.
2. The read-only boundary: the single tool and the absence of write routes.
3. The failure paths (401, 422, 502, timeouts, missing tool call).
4. The SDLC artifacts already present (requirements.md, architecture.md, implementation-plan.md, docs/user-journey.md).
Then propose the user journey that e2e tests should cover: app/direct API read, Todo listing with API key, auth failure, and the agent endpoint contract. Do not write code in this step; return a short journey outline with proposed test file names.
```

---

## Prompt 2 — Set up e2e if missing (locators/API only, no model)

```text
Set up e2e in this project for web + HTTP API tests. The project already has Node 24 and, if not already present, run:
  npx e2e init --yes --engine web --gateway none --skills .agents/skills --mcp none --ci none --install
Constraints:
- Keep the existing e2e.config.ts, package.json and tests if they exist.
- Use the web engine with app.url = process.env.APP_URL ?? 'http://localhost:3000'.
- Do not configure a model or agent.* steps; tests must be deterministic and need no API key.
- Follow .agents/skills/e2e/SKILL.md and its setup + writing-tests references.
- Run npx e2e doctor and report the result.
```

---

## Prompt 3 — Generate the full user-journey test suite

```text
Using the e2e skill (writing-tests reference), create a complete user-journey test suite for the AutoGen Todo app. Cover, in separate e2e test files:
1. Browser smoke: app opens and Swagger docs are reachable.
2. Public Todo journey: GET /api/todos with X-API-Key returns exactly the seeded todos {id,title,completed}; missing key returns 401.
3. Agent endpoint journey: POST /agent/ask with a natural-language message returns tool_called=true, a non-empty answer, todos from the tool, and a usage object. Use a mocked/fake agent path if live OpenAI is not configured; never require a real LLM in CI.
4. Read-only enforcement: POST/PUT/PATCH/DELETE on Todo routes are unavailable (404/405).
5. Failure journeys: invalid message length returns 422; upstream/agent errors map to a safe 502.
Rules:
- Read e2e.config.ts, package.json and existing tests first; reuse fixtures and locators.
- One behavior per test, arrange -> act -> assert, all expect() at the end.
- Use the request fixture for API checks and expect(response.status) / toBeOK() / plain value matchers; no new dependencies.
- Import test/expect from 'e2e' or '@e2e-dev/web' as the skill prescribes.
- Start the FastAPI app on a free port (e.g. 13100) and run: APP_URL=http://127.0.0.1:13100 npm run test:e2e
- Fix failures from .e2e/results/<test>/trace.md, then report the final pass count.
Do not claim completion until all tests pass.
```

---

## Prompt 4 — Record a video of the whole journey

```text
Configure e2e to record a video of every test attempt, then run the complete user-journey suite and keep the videos.
- In e2e.config.ts set top-level video: 'on' and trace: 'on' (RecordingMode 'on' records every attempt, passing ones included).
- Per e2e docs: videos are written under .e2e/results/<test>/attempt-<n>/; no redaction is applied, so do not record secrets.
- Run the suite against a running FastAPI app with APP_URL set to a free port.
- List the produced video files with sizes, and verify they are non-empty. Set video back to 'retain-on-failure' only if the user asks to reduce artifacts.
Return the exact config change, run command, and video paths.
```

---

## Prompt 5 — Add an Allure report (custom reporter bridge)

```text
e2e has no built-in Allure reporter. Add an Allure report by writing a custom e2e Reporter that converts the finished run into Allure result JSON files.
Steps:
1. Read node_modules/e2e/docs/reference/reporters.mdx (Custom reporters, onRunFinished, FinishedRun.report) and node_modules/e2e/docs/reference/report.mdx (schema of the run report and test cases).
2. Install allure-playwright or the Allure JS result writer only if needed; prefer writing allure-results/*.json directly from the e2e report with a small helper.
3. Create e2e.allure-reporter.ts exporting a Reporter object { name: 'allure', reportFiles(run) { ... } } or { name: 'allure', async onRunFinished(run) { ... } } that writes one Allure result per e2e test case: uuid, name, status (passed/failed/skipped/broken), stage, start/end from timing, fullName from file+title, labels (suite, framework: e2e), and attachments for trace.md / video paths when present.
4. Add the reporter to e2e.config.ts: reporters: ['list', allureReporter]. Keep 'list' for terminal output.
5. Run the suite; verify allure-results/ contains one JSON per test with correct statuses.
6. Generate the HTML with: npx allure generate allure-results --clean -o allure-report  (install allure CLI if missing) or use allure-playwright's generator. Report the HTML path.
Constraints: no invented fields; if the e2e report lacks a field, omit it and say so. Do not modify .e2e/ generated files. Treat report data as the source of truth.
```

---

## Prompt 6 — Final verification and documentation

```text
Finish the SDLC journey:
1. Run npx e2e doctor, the full e2e suite, and the AutoGen POC pytest suite; report exact pass counts.
2. Confirm video files exist and the Allure HTML opens (check file existence and report.json statuses).
3. Update README.md with: e2e setup, how to run the journey suite, where videos are written, how to regenerate the Allure report, and which parts (live LLM tool-calling, Docker) remain unverified.
4. Update docs/user-journey.md with an e2e/Allure/Video section pointing to the generated artifacts.
5. Commit the source changes (exclude .e2e/ output and node_modules; include e2e config, tests, reporter and docs). Re-run gitnexus analyze so the knowledge graph stays current.
Return a final checklist: tests passed, videos, Allure HTML, docs updated, commit id, gitnexus index status.
```

---

## Notes and limits

- **Allure:** not a built-in e2e reporter; the bridge in Prompt 5 is required. No Allure dependency was installed in the current setup — the prompt asks the agent to install only what is needed and to avoid inventing report fields.
- **Video:** `video: 'on'` is the correct e2e mode for a complete recording; `retain-on-failure` records only failures. Videos are unredacted.
- **LLM:** the e2e suite uses `--gateway none`; agent steps would require a model login/API key, which the user has not chosen. Prompt 3 deliberately mocks the agent path.
- **Orca:** the requested tab could not be inspected because the Orca runtime was not running; these prompts do not depend on Orca state.

---

## Execution record (Prompt 6, final run)

- `npx e2e doctor`: node/config/browser OK; no model configured (intended: all suite tests are locators/API only).
- Full journey suite against the FastAPI app: **12/12 tests passed** (4 files).
- Pytest: **25 passed**.
- Allure: **12 cases passed**; `allure-report/index.html` generated; 12 videos + 12 traces attached (24 attachment files); all attachment sources verified present.
- Docker: build and container runtime verified (`/health` 200, `/api/todos` 200/401, safe 502 from `/agent/ask` without a real key).
- Live tool call: `opencode run -m opencode-go/hy4-flash --auto` performed a real GET of `/api/todos` with the API key and returned correct structured data/answer (confirmed by app access log). AutoGen's direct OpenAI-compatible `hy4-flash` endpoint remains unverified because no plain `/v1` gateway is exposed here.
- Documentation: README and `docs/user-journey.md` reflect the above; generated artifacts are gitignored.
