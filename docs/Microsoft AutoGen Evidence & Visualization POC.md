Complete Implementation Plan: Microsoft AutoGen Evidence & Visualization POC

Project: AutoGen Todo API POC with Agent Visualization, Observability, Automated Testing, and Video Evidence

Objective: Build a complete, end-to-end demonstration showing how Microsoft AutoGen agents collaborate, execute tasks, interact with LLMs, and produce verifiable results, without AutoGen Studio.

We'll use your existing interests in AutoGen, Langfuse, Playwright, Allure, and Python to create a reusable evidence framework.

Important update: Microsoft archived AutoGen on November 20, 2026. It remains available for experimentation, but Microsoft recommends its successor, Microsoft Agent Framework, for new projects. Since your POC specifically targets AutoGen, this plan uses AutoGen AgentChat while keeping the evidence architecture framework-independent.

1\. Project goals

The system should demonstrate six capabilities.

ID	Requirement	Expected evidence
R01	Execute AutoGen agents	Agent execution logs
R02	Visualize agent collaboration	Interactive timeline and messages
R03	Monitor LLM operations	Langfuse traces
R04	Verify generated results	API tests and assertions
R05	Record complete execution	Video footage and screenshots
R06	Generate evidence reports	Allure report and evidence package
Success criteria

The POC is complete when:

Every execution has a unique run\_id.
Individual agent messages are recorded.
Agent execution can be inspected visually.
Actual tool calls and results are captured.
Langfuse displays the available LLM traces.
GET /todos passes automated tests.
Playwright produces browser footage.
Allure provides a test report.
Evidence is linked to its original execution.
A failed execution can be investigated without rerunning it.

Key principle: We must distinguish between what an agent claims it did and what the system actually executed.

2. Technology stack
Component	Technology	Responsibility
Agent orchestration	Microsoft AutoGen AgentChat	Multi-agent execution
Application backend	Python + FastAPI	REST endpoints and event streaming
Visualization	Streamlit	Agent evidence dashboard
LLM observability	Langfuse	Trace visualization
Telemetry	OpenTelemetry	Distributed tracing
Evidence persistence	SQLite + JSONL	Execution history
API testing	Pytest + HTTPX	Validate Todo API
Browser testing	Playwright	E2E tests and recordings
Reporting	Allure	Test evidence reports
Containerization	Docker Compose	Local environment
CI	GitHub Actions	Automated verification

AutoGen provides team execution and message streaming, and Microsoft also published an AgentChat + Streamlit example.

3. Proposed system architecture

The following is the recommended logical architecture.

Layer 1: User interface

Streamlit Evidence Dashboard

Responsibilities:

Start a new POC run.
Display execution progress.
Show agent conversations.
Display tool calls.
Show execution timelines.
Provide Langfuse trace links.
Display test results.
Access screenshots and recordings.
Export evidence.
Layer 2: Execution API

FastAPI Evidence Service

Suggested endpoints:

Endpoint	Method	Purpose
/runs	POST	Start execution
/runs	GET	List executions
/runs/{id}	GET	Execution details
/runs/{id}/events	GET	Agent events
/runs/{id}/stream	GET	Live event stream
/runs/{id}/tests	GET	Test results
/runs/{id}/evidence	GET	Evidence inventory
/runs/{id}/cancel	POST	Request cancellation
/runs/{id}/export	GET	Download evidence

These are proposed application endpoints, not built-in AutoGen APIs.

Layer 3: Agent orchestration

AutoGen Team

Recommended agents:

Planner Agent
Developer Agent
Reviewer Agent
Tester Agent

The agents cooperate to implement the GET /todos endpoint.

Layer 4: Observability

OpenTelemetry + Langfuse

Responsibilities:

Record LLM operations.
Trace execution.
Capture available token usage information.
Capture errors.
Correlate traces with application execution IDs.
Layer 5: Evidence and reporting

Playwright + Pytest + Allure

Responsibilities:

Execute automated tests.
Capture browser sessions.
Record screenshots.
Publish test results.
Assemble evidence packages.
4. Project directory structure

Recommended structure:

autogen-evidence-poc/
│
├── README.md
├── pyproject.toml
├── .env.example
├── docker-compose.yml
│
├── src/
│   ├── agents/
│   │   ├── planner.py
│   │   ├── developer.py
│   │   ├── reviewer.py
│   │   └── tester.py
│   │
│   ├── orchestration/
│   │   ├── team.py
│   │   ├── runner.py
│   │   ├── termination.py
│   │   └── approvals.py
│   │
│   ├── observability/
│   │   ├── telemetry.py
│   │   ├── event\_store.py
│   │   ├── event\_schema.py
│   │   └── langfuse\_client.py
│   │
│   ├── api/
│   │   ├── main.py
│   │   ├── runs.py
│   │   └── events.py
│   │
│   └── todo\_api/
│       ├── main.py
│       ├── models.py
│       └── repository.py
│
├── dashboard/
│   ├── app.py
│   ├── pages/
│   │   ├── executions.py
│   │   ├── timeline.py
│   │   ├── traces.py
│   │   └── evidence.py
│   └── components/
│       ├── agent\_messages.py
│       └── execution\_status.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── api/
│   └── e2e/
│
├── playwright/
│   ├── playwright.config.ts
│   ├── tests/
│   │   └── autogen-journey.spec.ts
│   └── package.json
│
├── evidence/
│   └── runs/
│
├── scripts/
│   ├── start\_demo.sh
│   ├── run\_tests.sh
│   └── export\_evidence.py
│
└── docs/
    ├── architecture.md
    ├── workflow.md
    ├── testing.md
    └── demo-script.md


Design decision: Keep agent execution, evidence collection, visualization, and testing separate.

That allows you to replace AutoGen with Microsoft Agent Framework later without rebuilding the evidence system.

5. Implementation phases
Phase 1: Establish the AutoGen POC
Objective

Create a reproducible multi-agent execution.

Tasks
Configure a model provider.
Define four agents.
Configure a team.
Implement termination rules.
Stream execution events.
Execute a sample task.
Persist the final result.
Agent responsibilities
Agent	Responsibilities	Deliverable
Planner	Analyze requirements	Implementation plan
Developer	Generate or modify code	Code changes
Reviewer	Review implementation	Review findings
Tester	Define and execute tests	Test evidence
Recommended workflow
User submits the requirement.
Planner defines implementation tasks.
Human approves implementation scope.
Developer implements the endpoint.
Reviewer inspects the implementation.
Developer resolves review findings where necessary.
Tester runs automated tests.
Human reviews the final evidence.
Important implementation detail

Simply creating four agents does not guarantee that their conversations produce executable code.

Therefore, implement explicit tools for:

Reading approved project files.
Writing files within a sandbox.
Running permitted commands.
Running test suites.
Retrieving test results.

Use a bounded workspace and command allowlist. Never give an agent unrestricted access to your normal development environment.

Completion criteria
Four agents can participate in one run.
Execution terminates predictably.
The final outcome is saved.
Agent handoffs are observable.
Actual implementation is distinguishable from agent-generated explanations.
Phase 2: Build structured evidence collection
Objective

Capture everything necessary to reconstruct an execution.

Evidence event schema

Use a consistent format.

{
  "event\_id": "evt-001",
  "run\_id": "run-001",
  "timestamp": "ISO-8601 timestamp",
  "sequence": 1,
  "agent": "planner",
  "event\_type": "agent\_message",
  "status": "completed",
  "content": "Implementation plan created",
  "trace\_id": null,
  "metadata": {}
}


The values above are illustrative, not actual run data.

Required event types
run\_started
run\_completed
run\_failed

agent\_started
agent\_message
agent\_completed

tool\_started
tool\_completed
tool\_failed

llm\_request
llm\_response
llm\_error

approval\_requested
approval\_granted
approval\_rejected

test\_started
test\_passed
test\_failed


Note that these are normalized application events. Not every event is emitted natively by AutoGen. Your orchestration and tool wrappers must produce the missing events.

Basic AutoGen event capture

AutoGen's run\_stream() exposes execution messages and events, while TaskResult represents the final team result.

Example:

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from autogen\_agentchat.base import TaskResult


async def capture\_execution(team, task: str):
    run\_id = str(uuid4())

    output\_dir = Path("evidence/runs") / run\_id
    output\_dir.mkdir(parents=True, exist\_ok=True)

    events\_file = output\_dir / "events.jsonl"

    sequence = 0

    with events\_file.open("w", encoding="utf-8") as file:
        async for message in team.run\_stream(task=task):

            sequence += 1

            event = {
                "run\_id": run\_id,
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),
                "sequence": sequence,
                "type": type(message).\_\_name\_\_,
                "source": getattr(
                    message, "source", "system"
                ),
                "content": message.model\_dump(
                    mode="json"
                ) if hasattr(message, "model\_dump")
                else str(message)
            }

            file.write(
                json.dumps(event, default=str) + "\\n"
            )
            file.flush()

            if isinstance(message, TaskResult):
                print("Stop reason:", message.stop\_reason)

    return run\_id


This is a starting point for a single execution.

For the finished system, add:

A persistent run record.
Failure handling.
Redaction before persistence.
Bounded event sizes.
Concurrent-run safety.
Correlation with telemetry.
Separate handling for sensitive model output.
Evidence storage design

Use SQLite for run metadata and JSONL for the detailed event history.

Suggested database tables:

runs
run\_events
agent\_executions
tool\_executions
test\_executions
evidence\_files
approval\_decisions

Completion criteria

Every AutoGen run must produce:

run.json
events.jsonl
execution-summary.json

6. Phase 3: Implement OpenTelemetry and Langfuse
Objective

Provide visibility into model and tool execution.

AutoGen includes native OpenTelemetry instrumentation for its runtime, agents and tools.

Langfuse supports OpenTelemetry-based observation and custom instrumentation.

Implementation tasks
Install OpenTelemetry packages.
Configure a tracer provider.
Configure trace export.
Instrument agent execution.
Instrument approved tools.
Configure Langfuse integration.
Connect execution IDs to traces.
Verify trace arrival.
Add error reporting.
Validate data redaction.
Recommended correlation model

Each run should have:

run\_id
trace\_id
session\_id
agent\_name
tool\_call\_id
test\_execution\_id


Do not assume run\_id and trace\_id are interchangeable.

Use your application run\_id as the primary evidence reference, and store the associated Langfuse trace identifier.

Langfuse supports accessing trace IDs and URLs programmatically.

Langfuse evidence requirements

For every instrumented operation, capture where available:

Field	Purpose
Trace ID	Correlation
Agent name	Identify executor
Model identifier	Identify LLM
Start/end time	Measure latency
Token usage	Monitor consumption
Tool information	Observe execution
Error status	Troubleshooting
Parent trace/span	Reconstruct hierarchy
Important limitation

Do not assume AutoGen automatically sends every agent conversation to Langfuse.

You need to verify what the selected instrumentation captures and add custom spans for missing business-level operations.

Completion criteria
A real execution appears in Langfuse.
Relevant operations are associated with the run.
Agent and tool spans can be inspected.
Errors are visible.
Trace links work from the dashboard.
7. Phase 4: Build the Streamlit Evidence Dashboard
Objective

Replace AutoGen Studio with your own execution visualization.

Streamlit provides chat UI components, streaming output and status displays suitable for building the dashboard.

Dashboard pages
Page 1: Run overview

Show:

Run ID
Execution status
Start time
Duration
Number of agent messages
Number of tool calls
Test outcome
Langfuse trace link
Page 2: Agent collaboration

Display the messages from:

Planner
Developer
Reviewer
Tester

Use separate message containers with the source agent clearly identified.

Page 3: Execution timeline

Each event should display:

Timestamp
Agent
Action
Status
Duration, where measurable
Associated details

Group related tool and agent operations.

Page 4: Observability

Show:

Langfuse trace URL
Available latency measurements
Token usage
Recorded errors
Tool invocation details
Page 5: Evidence library

Show:

Execution logs
Generated artifacts
API test results
Screenshots
Video recordings
Allure report
Minimal dashboard example
import json
from pathlib import Path

import streamlit as st

st.title("AutoGen Evidence Dashboard")

runs\_dir = Path("evidence/runs")

run\_dirs = (
    sorted(
        \[p for p in runs\_dir.iterdir() if p.is\_dir()\],
        reverse=True
    )
    if runs\_dir.exists()
    else \[\]
)

if not run\_dirs:
    st.info("No execution evidence available.")
else:
    selected = st.selectbox(
        "Select execution",
        run\_dirs,
        format\_func=lambda p: p.name
    )

    events\_file = selected / "events.jsonl"

    if events\_file.exists():
        with events\_file.open(encoding="utf-8") as f:
            events = \[
                json.loads(line)
                for line in f
                if line.strip()
            \]

        st.metric("Recorded events", len(events))

        for event in events:
            source = event.get("source", "system")

            with st.chat\_message("assistant"):
                st.caption(
                    f"{source} | {event.get('type')}"
                )
                st.json(event.get("content"))


This initial version is a replay dashboard.

Live execution enhancement

For live updates, implement:

Backend starts the execution.
Each event is persisted.
Backend broadcasts events through SSE.
Streamlit receives events through a dedicated client.
UI updates the timeline.
Reconnection resumes from the last sequence number.

I recommend building replay first, then adding live mode.

Completion criteria
Historic runs can be replayed.
Agent messages display correctly.
The timeline preserves event ordering.
Tool details can be inspected.
Missing telemetry is clearly indicated.
Evidence links are accessible.
8. Phase 5: Implement Todo API verification
Objective

Prove the agents produced a functioning application.

For the initial POC, keep the application simple.

API contract

Endpoint

GET /todos


Suggested response

\[
  {
    "id": 1,
    "title": "Learn AutoGen",
    "completed": false
  }
\]

Acceptance criteria
Returns HTTP 200.
Returns a JSON array.
Each item has the required fields.
Field types match the contract.
Empty results return an empty array.
Unexpected failures are reported appropriately.
Unit tests

Test:

Repository data retrieval.
Todo model validation.
Empty collections.
Error handling.
Integration tests

Test:

FastAPI route registration.
Response schema.
Repository integration.
Exception handling.
API test example
from fastapi.testclient import TestClient

from src.todo\_api.main import app

client = TestClient(app)


def test\_get\_todos():
    response = client.get("/todos")

    assert response.status\_code == 200

    body = response.json()

    assert isinstance(body, list)

    for todo in body:
        assert isinstance(todo\["id"\], int)
        assert isinstance(todo\["title"\], str)
        assert isinstance(todo\["completed"\], bool)


This verifies the basic contract without relying on a particular dataset.

Completion criteria
Unit tests pass.
API integration tests pass.
Test results are stored.
Test failures are associated with the execution ID.
9. Phase 6: Automate Playwright recording
Objective

Create repeatable execution footage of the dashboard.

Playwright supports capturing browser video during automated tests.

Recording scope

Record the following journey:

Open dashboard.
Select execution.
Show agent messages.
Inspect timeline.
Open recorded tool details.
Access trace information.
Show API test results.
View evidence summary.

For live mode, the recording can start before the run is launched.

Install dependencies
npm install -D @playwright/test
npx playwright install chromium

Playwright configuration
import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",

  use: {
    baseURL: "http://localhost:8501",

    viewport: {
      width: 1600,
      height: 900,
    },

    screenshot: "on",

    video: "on",

    trace: "on",
  },
});

Example test
import { test, expect } from "@playwright/test";

test("AutoGen evidence dashboard", async ({ page }) =&gt; {
  await page.goto("/");

  await expect(
    page.getByText("AutoGen Evidence Dashboard")
  ).toBeVisible();

  await expect(
    page.getByText("Recorded events")
  ).toBeVisible();

  await page.screenshot({
    path: "evidence-dashboard.png",
    fullPage: true,
  });
});


This example validates the initial replay dashboard.

The full workflow test should use stable test IDs for buttons, navigation, agent cards and evidence links.

Video output

By default, Playwright generates browser recordings in WebM format.

If MP4 is required, add a conversion stage using FFmpeg.

Avoid recording API keys, personal information or private prompts.

Completion criteria
Automated browser test passes.
Recording is generated.
Screenshot is generated.
Video belongs to the intended run.
Recording contains the expected evidence views.
10. Phase 7: Integrate Allure reporting
Objective

Present automated test evidence in a professional report.

Allure provides Playwright integration for generating HTML test reports and attaching evidence.

Install
npm install -D allure allure-playwright

Configure

Update Playwright configuration:

reporter: \[
  \["list"\],
  \["allure-playwright"\]
\]

Execute
npx playwright test


Generate report:

npx allure generate allure-results --clean


Open report:

npx allure open allure-report

Required report information

Each test should identify:

Test name
Execution status
Run ID
Environment
Expected behavior
Recorded evidence
Failure details
Associated trace where available
Completion criteria
Allure report generated.
Pass/fail results are correct.
Screenshots are attached.
Relevant browser recordings are available.
Report links to the corresponding execution.
11. Phase 8: Evidence correlation and packaging
Objective

Generate one evidence package per execution.

Recommended output:

evidence/
└── runs/
    └── run-001/
        ├── run.json
        ├── events.jsonl
        ├── execution-summary.json
        │
        ├── agents/
        │   └── conversations.json
        │
        ├── observability/
        │   └── trace-reference.json
        │
        ├── tests/
        │   ├── pytest-results.xml
        │   └── playwright-results.json
        │
        ├── screenshots/
        │   ├── overview.png
        │   ├── timeline.png
        │   └── evidence.png
        │
        ├── videos/
        │   └── browser-demo.webm
        │
        ├── artifacts/
        │   └── generated-code/
        │
        └── manifest.json


The Allure report can be stored separately and referenced in the manifest.

Evidence manifest
{
  "run\_id": "run-001",
  "status": "completed",
  "evidence": \[
    {
      "type": "agent\_events",
      "path": "events.jsonl"
    },
    {
      "type": "browser\_video",
      "path": "videos/browser-demo.webm"
    },
    {
      "type": "screenshot",
      "path": "screenshots/overview.png"
    }
  \]
}

Additional controls

Implement:

File checksums.
Immutable finalized evidence.
Redaction before export.
Evidence retention settings.
Missing-file detection.
Explicit links between test IDs and run IDs.
A distinction between recorded facts and generated summaries.
12. Phase 9: Human approval, retries and failure handling

Given your interest in AI-native SDLC workflows, I recommend explicit approval gates rather than allowing agents to control the whole process.

Approval gates
Gate	Trigger	Approver
G1	Requirements finalized	Human
G2	Before modifying source files	Human
G3	Before executing generated code	Human
G4	Before publishing final evidence	Human

For a local demonstration, approvals can be recorded through dashboard buttons.

Retry policy

My recommended policy:

Failure	Action
Transient LLM failure	Retry with exponential backoff
Agent produces invalid output	Request one correction
Code fails review	Return to Developer
Test fails	Return failure evidence for correction
Repeated failure	Stop and escalate
Missing trace	Mark observability evidence incomplete
Video failure	Preserve logs and report recording failure separately

Set a maximum correction count for each stage.

I suggest two automated correction attempts for the demo, followed by human review.

Execution states

Use:

PENDING
PLANNING
AWAITING\_APPROVAL
IMPLEMENTING
REVIEWING
TESTING
COLLECTING\_EVIDENCE
COMPLETED
FAILED
CANCELLED


Status transitions should be validated centrally by the backend.

Security controls
Run generated code only in a sandbox.
Disable unnecessary network access.
Enforce timeouts and resource limits.
Do not run shell commands supplied directly by LLM output.
Keep credentials out of agent context.
Restrict accessible files.
Record the exact approved execution scope.
Never treat an agent's completion message as independent proof of success.
13. Phase 10: Automate the full demonstration
Entry point

Create a script:

./scripts/start\_demo.sh

Recommended execution flow

Preparation

Validate environment.
Start the backend.
Start the Todo API.
Start the Streamlit dashboard.
Check Langfuse connectivity.
Verify evidence storage.

Execution

Create a unique run ID.
Launch the AutoGen team.
Capture execution events.
Record agent and tool activities.
Export telemetry.
Complete the workflow.

Verification

Execute API tests.
Save test results.
Update execution status.

Recording

Launch Playwright.
Navigate through dashboard evidence.
Capture screenshots.
Save browser footage.

Reporting

Generate Allure report.
Build evidence manifest.
Validate required evidence files.
Finalize the evidence package.
Critical design consideration

The workflow should not require one long-running HTTP request.

The backend should execute runs in a managed worker, while the dashboard independently reads their state.

This avoids losing the execution simply because a browser refreshes or disconnects.

14. Testing strategy

Separate verification into multiple layers.

Layer	What to test	Required
Unit	Event schema, state transitions, serialization	Yes
Integration	AutoGen orchestration and evidence persistence	Yes
API	Todo endpoint contract	Yes
Observability	Trace correlation and export	Yes
Dashboard	Event display and navigation	Yes
E2E	Full browser journey	Yes
Evidence	Manifest and file integrity	Yes
Failure	Error handling and recovery	Yes
Security	Secrets, execution limits and sandbox	Yes
Recommended scenarios

Scenario A: Successful execution

AutoGen completes the workflow.
Agents produce their outputs.
Tests pass.
Evidence is generated.

Scenario B: Application test failure

API test fails.
Failure is recorded.
Tester reports the specific assertion.
Dashboard shows failure evidence.

Scenario C: LLM failure

Model request fails.
Error is captured.
Retry policy is applied.
Final state is recorded.

Scenario D: Observability failure

Langfuse is unavailable.
Execution logs remain available.
Missing traces are reported explicitly.

Scenario E: Recording failure

Playwright recording fails.
Generated logs remain available.
Evidence manifest identifies the missing video.

Scenario F: Unauthorized tool access

Agent requests an operation outside the allowlist.
Execution is denied.
Denial is recorded.
Human escalation occurs where appropriate.
15. Deliverables by phase
Phase	Deliverable	Exit condition
1	Working AutoGen team	Agents complete a bounded task
2	Evidence collector	Every run records structured events
3	Langfuse integration	Real trace verified
4	Streamlit dashboard	Runs and events visually inspectable
5	Todo API tests	API contract verified
6	Playwright automation	Browser recording generated
7	Allure reporting	HTML report generated
8	Evidence package	Manifest validated
9	Approval and recovery controls	Failure cases tested
10	Automated demonstration	Entire workflow reproducible

Each phase should have automated tests and a human review checkpoint before moving to the next major stage.

16. Implementation priority

I recommend building the project in three milestones.

Milestone 1: Working evidence POC

Highest priority

Implement:

AutoGen agents
Event collection
JSONL persistence
Simple Streamlit dashboard
Todo API
Pytest API verification

Outcome: You can demonstrate actual agent execution and prove the API works.

Milestone 2: Complete visual demonstration

Implement:

OpenTelemetry
Langfuse
Live dashboard updates
Playwright recording
Allure reporting

Outcome: You can present both agent interactions and independently verified execution evidence.

Milestone 3: Reproducible evidence framework

Implement:

Approval gates
Retry and escalation
Evidence manifest
Video conversion
Evidence export
CI automation
Security testing
Failure recovery

Outcome: You have a reusable demonstration platform for other agent orchestration frameworks.

17. Suggested Claude Code implementation prompt

Since you use Claude Code, the following prompt can guide implementation directly.

You are a senior Python architect, AI systems engineer,
and test automation engineer.

Build a complete AutoGen Evidence and Visualization POC.

PROJECT OBJECTIVE
Create a reusable system that captures, visualizes,
tests, and records Microsoft AutoGen multi-agent
execution without AutoGen Studio.

TECHNOLOGY STACK
\- Python
\- Microsoft AutoGen AgentChat
\- FastAPI
\- Streamlit
\- SQLite
\- OpenTelemetry
\- Langfuse
\- Pytest
\- Playwright
\- Allure
\- Docker Compose

BUSINESS SCENARIO
A multi-agent team implements and verifies
GET /todos.

AGENTS
1\. Planner
2. Developer
3. Reviewer
4. Tester

CORE REQUIREMENTS

1\. Agent orchestration
   \- Explicit roles and responsibilities
   \- Controlled execution
   \- Termination conditions
   \- Bounded retries
   \- Human approval gates

2. Evidence collection
   \- Unique run IDs
   \- Structured execution events
   \- Agent messages
   \- Tool invocations and results
   \- Model operation metadata
   \- Error information
   \- Persistent execution history

3. Observability
   \- OpenTelemetry instrumentation
   \- Langfuse trace integration
   \- Trace correlation
   \- Model usage and latency where available
   \- Error handling
   \- Sensitive data protection

4. Dashboard
   \- Execution overview
   \- Agent conversations
   \- Execution timeline
   \- Tool execution details
   \- Langfuse trace links
   \- Test outcomes
   \- Evidence inventory
   \- Historic execution replay

5. Automated verification
   \- Unit tests
   \- Integration tests
   \- Todo API tests
   \- Browser E2E tests
   \- Failure scenarios

6. Evidence recording
   \- Playwright video
   \- Screenshots
   \- Browser traces
   \- Allure reports
   \- Evidence manifest
   \- Exportable evidence package

7. Security
   \- Sandboxed generated-code execution
   \- Restricted tools
   \- Secret redaction
   \- Execution timeouts
   \- Human approval for external changes

ARCHITECTURE REQUIREMENTS

Separate:
\- Agent orchestrator
\- Execution API
\- Observability
\- Evidence storage
\- Visualization
\- Testing
\- Reporting

Use explicit interfaces and structured schemas.

Maintain traceability through run\_id.

IMPLEMENTATION WORKFLOW

Stage 1:
Analyze requirements and identify assumptions.

Stage 2:
Design architecture, data schemas, and APIs.

Stage 3:
Create implementation tasks with dependencies.

Stage 4:
Implement AutoGen orchestration.

Stage 5:
Implement evidence capture.

Stage 6:
Implement Streamlit dashboard.

Stage 7:
Integrate OpenTelemetry and Langfuse.

Stage 8:
Implement Todo API verification.

Stage 9:
Implement Playwright recording.

Stage 10:
Implement Allure reporting.

Stage 11:
Add security and failure handling.

Stage 12:
Create automated demonstration scripts.

Stage 13:
Run verification and generate actual evidence.

QUALITY REQUIREMENTS

\- No fabricated execution evidence
\- No simulated LLM results in integration tests
  unless explicitly marked as mocks
\- Use deterministic fixtures for unit tests
\- Separate tests using mocks from live integration tests
\- Verify artifacts exist before reporting success
\- Preserve detailed failure diagnostics
\- Never expose API keys in logs or recordings
\- Document any incomplete functionality
\- Do not claim 100% coverage without measurements

HUMAN REVIEW GATES

Require human review before:
\- Editing files outside the sandbox
\- Executing generated code
\- Performing external operations
\- Publishing evidence externally

DELIVERABLES

1\. Complete project source
2. Architecture documentation
3. Working agent orchestration
4. Evidence dashboard
5. Langfuse integration
6. Automated tests
7. Playwright recordings
8. Allure reports
9. Docker Compose setup
10. README with installation instructions
11. Evidence manifest
12. Demo execution script

Use current official documentation and pin dependencies.

Implement incrementally.

At each stage:
\- Run relevant tests.
\- Verify expected outputs.
\- Document any failures.
\- Record completion evidence.
\- Do not continue past a failed quality gate
  without resolving or explicitly recording it.

Start by generating:
1\. Architecture
2. Repository structure
3. Implementation backlog
4. Acceptance criteria

Then implement the plan stage by stage.

18. Final acceptance checklist
Agent execution
Agents execute successfully.
Roles are distinguishable.
Handoffs are recorded.
Approval decisions are preserved.
Termination conditions work.
Evidence
Run ID generated.
Structured events persisted.
Tool execution recorded.
Failed operations captured.
Evidence can be replayed.
Observability
OpenTelemetry configured.
Langfuse receives traces.
Trace correlation verified.
Sensitive information protected.
Visualization
Dashboard displays run history.
Agent conversations visible.
Execution timeline visible.
Test results accessible.
Evidence links work.
Verification
API unit tests pass.
Integration tests pass.
GET /todos verified.
Failure scenarios tested.
Actual execution is distinguished from agent claims.
Recording
Playwright captures the browser.
Screenshots are saved.
Video is saved.
Allure report generated.
Evidence files linked to run ID.
Reproducibility
Setup documented.
Dependencies pinned.
Automated demo available.
Evidence manifest validated.
Fresh-environment execution verified.
Final recommendation

For your immediate AutoGen POC, build the evidence system before adding complex agent functionality.

Start with:

AutoGen → Structured Events → Streamlit → Langfuse → Playwright → Allure

Then add approvals, recovery, export, and CI.

This sequencing keeps the POC focused on your original goal: showing convincing, inspectable evidence of what AutoGen agents actually did, rather than simply displaying agent conversations.

The most important architectural decision is the shared run\_id. It connects the agent messages, tool execution, traces, API test results, browser recordings, and final report into one auditable user journey.