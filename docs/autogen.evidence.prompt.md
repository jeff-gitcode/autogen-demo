Jeff, since you're using **Claude Code**, I recommend a **master implementation prompt** that instructs Claude to plan, implement, test, and verify the entire AutoGen Evidence POC, not just generate documentation.

The prompt below is designed to cover your full requirements, including agent visualization without AutoGen Studio, Langfuse tracing, Streamlit dashboards, Playwright recordings, and Allure evidence reports.

## 🚀 Master Claude Code Prompt

Copy and paste this directly into Claude Code:



\# ROLE

Act as a Principal Software Architect, Senior Python Engineer,

AI Agent Engineer, DevOps Engineer, and QA Automation Lead.

Your responsibility is to design, implement, test, and document

a complete, production-quality demonstration POC.

Project:

Microsoft AutoGen Evidence & Visualization Platform

IMPORTANT:

This is an executable implementation task, not a documentation-only task.

Do not stop after generating a plan.

Implement the project incrementally and verify each stage.

Use official documentation to verify current APIs and compatibility.

\# 1. OBJECTIVE

Build a complete end-to-end platform that demonstrates Microsoft

AutoGen multi-agent execution WITHOUT AutoGen Studio.

The platform must provide:

1\. Multi-agent orchestration

2\. Live agent execution visualization

3\. Agent-to-agent conversation evidence

4\. Tool execution evidence

5\. LLM observability through Langfuse

6\. Distributed tracing through OpenTelemetry

7\. Automated API verification

8\. Automated browser video recording

9\. Allure test reporting

10\. Exportable execution evidence

11\. End-to-end workflow automation

The platform must demonstrate what actually happened,

not merely what an AI agent claims happened.

\# 2. TECHNOLOGY STACK

Backend:

\- Python

\- FastAPI

\- Microsoft AutoGen AgentChat

\- Pydantic

\- SQLite

Visualization:

\- Streamlit

Observability:

\- OpenTelemetry

\- Langfuse

Testing:

\- Pytest

\- HTTPX

\- Playwright

\- Allure Report

Infrastructure:

\- Docker

\- Docker Compose

\- GitHub Actions

Use environment variables for configuration.

Pin compatible dependency versions.

Do not require AutoGen Studio.

\# 3. BUSINESS SCENARIO

Implement a demonstration using a Todo REST API.

Required endpoint:

GET /todos

Expected behavior:

\- HTTP 200 on success

\- Valid JSON response

\- Correct response schema

\- Proper handling of empty collections

\- Appropriate error handling

Use deterministic seed data.

\# 4. AUTOGEN AGENT TEAM

Implement four agents.

AGENT 1: PLANNER

Responsibilities:

\- Analyze requirements

\- Define implementation tasks

\- Identify dependencies

\- Produce an implementation plan

AGENT 2: DEVELOPER

Responsibilities:

\- Implement approved changes

\- Generate source code

\- Follow project conventions

\- Address review findings

AGENT 3: REVIEWER

Responsibilities:

\- Review code quality

\- Identify security concerns

\- Check architecture compliance

\- Request corrections where necessary

AGENT 4: TESTER

Responsibilities:

\- Define test cases

\- Execute tests using approved tools

\- Capture actual test results

\- Report failures

AGENT WORKFLOW:

User request

    |

Planner

    |

Human approval

    |

Developer

    |

Reviewer

    |

Tester

    |

Evidence collection

    |

Final report

Implement:

\- Explicit agent responsibilities

\- Agent handoffs

\- Termination conditions

\- Execution timeouts

\- Retry limits

\- Human approval gates

\- Failure escalation

Never assume an agent's response proves an operation succeeded.

\# 5. STRUCTURED EVENT COLLECTION

Implement a reusable event collection framework.

Each execution must generate a unique run_id.

Capture:

\- Run lifecycle events

\- Agent lifecycle events

\- Agent messages

\- Agent handoffs

\- Tool calls

\- Tool results

\- LLM requests and responses where permitted

\- Errors

\- Test executions

\- Approval decisions

\- Final outcomes

Required event schema:

{

  "event_id": "string",

  "run_id": "string",

  "timestamp": "ISO-8601",

  "sequence": 1,

  "agent": "string",

  "event_type": "string",

  "status": "string",

  "trace_id": "string or null",

  "content": {},

  "metadata": {}

}

Persist structured events to JSONL.

Use SQLite for indexed execution metadata.

Ensure:

\- Events cannot be silently lost

\- Event ordering is preserved

\- Failures are recorded

\- Secrets are redacted

\- Concurrent executions do not corrupt data

\# 6. LANGFUSE INTEGRATION

Implement Langfuse observability.

Requirements:

\- Configure OpenTelemetry

\- Instrument supported AutoGen operations

\- Capture LLM execution traces

\- Capture tool execution spans

\- Record available latency and token usage

\- Capture exceptions

\- Correlate traces using run_id

\- Expose trace links in the dashboard

Verify that traces actually appear in Langfuse.

Do not fabricate missing telemetry.

Keep application execution evidence operational

if Langfuse is unavailable.

\# 7. STREAMLIT EVIDENCE DASHBOARD

Build a professional, responsive dashboard.

Required pages:

PAGE 1: EXECUTION OVERVIEW

Display:

\- Run ID

\- Current status

\- Start time

\- Duration

\- Number of agent messages

\- Number of tool calls

\- Test results

\- Trace availability

PAGE 2: AGENT CONVERSATIONS

Display:

\- Agent names

\- Messages exchanged

\- Message timestamps

\- Agent handoffs

\- Tool invocation details

PAGE 3: EXECUTION TIMELINE

Display:

\- Chronological events

\- Agent execution status

\- Tool execution status

\- Errors

\- Approval decisions

PAGE 4: LLM OBSERVABILITY

Display:

\- Langfuse trace links

\- LLM execution metrics

\- Available token usage

\- Model information

\- Recorded failures

PAGE 5: TEST EVIDENCE

Display:

\- API test results

\- Integration test results

\- Browser test results

\- Screenshots

\- Allure report links

PAGE 6: VIDEO EVIDENCE

Display:

\- Available recordings

\- Recording metadata

\- Video playback

\- Evidence downloads

Implement both:

A. Historical execution replay

B. Live execution updates

Use a backend event stream for live updates.

\# 8. FASTAPI EXECUTION SERVICE

Implement these endpoints:

POST /runs

GET /runs

GET /runs/{run_id}

GET /runs/{run_id}/events

GET /runs/{run_id}/stream

GET /runs/{run_id}/tests

GET /runs/{run_id}/evidence

POST /runs/{run_id}/cancel

GET /runs/{run_id}/export

Requirements:

\- Request validation

\- Structured error responses

\- Correct HTTP status codes

\- Execution state management

\- Run isolation

\- API documentation

\- Integration tests

Do not couple long-running agent execution

to the lifetime of an HTTP request.

\# 9. AUTOMATED TESTING

Implement:

UNIT TESTS

\- Event schemas

\- Serialization

\- State transitions

\- Retry policies

\- Evidence manifest validation

INTEGRATION TESTS

\- Agent orchestration

\- Event persistence

\- API integration

\- Telemetry correlation

API TESTS

\- GET /todos

\- Valid response schema

\- Empty results

\- Error scenarios

E2E TESTS

\- Dashboard loading

\- Execution selection

\- Agent conversation visibility

\- Timeline navigation

\- Evidence accessibility

\- Report navigation

FAILURE TESTS

\- LLM unavailable

\- Tool execution failure

\- API test failure

\- Langfuse unavailable

\- Recording failure

\- Invalid evidence manifest

Use deterministic mocks for unit tests.

Keep real LLM integration tests separate.

\# 10. PLAYWRIGHT VIDEO AUTOMATION

Implement automated browser recordings.

Required journey:

1\. Open Streamlit dashboard

2\. Start or select an execution

3\. Observe agent interactions

4\. Inspect execution timeline

5\. Inspect tool execution evidence

6\. View Langfuse trace information

7\. Review API test results

8\. Open evidence summary

Capture:

\- Browser video

\- Screenshots

\- Playwright traces

\- Test results

Use stable locators.

Avoid fixed sleep statements wherever possible.

Store videos under their associated run_id.

Default output:

WebM

Provide optional MP4 conversion using FFmpeg.

\# 11. ALLURE REPORTING

Integrate Allure with Playwright.

Generate reports containing:

\- Test status

\- Test execution steps

\- Screenshots

\- Video references

\- Failure evidence

\- Run correlation metadata

Provide commands for:

\- Running tests

\- Generating reports

\- Opening reports

Verify generated reports contain real results.

\# 12. EVIDENCE PACKAGE

Every run must produce:

evidence/runs/{run_id}/

Required files:

run.json

events.jsonl

execution-summary.json

manifest.json

Expected folders:

agents/

observability/

tests/

screenshots/

videos/

artifacts/

Implement an evidence manifest.

Validate:

\- Required files exist

\- Referenced files are accessible

\- File hashes are correct

\- Evidence belongs to the correct run

\- Sensitive content is excluded

Support exporting the evidence as a ZIP archive.

\# 13. HUMAN APPROVAL AND SAFETY

Require approval before:

\- Executing generated code

\- Modifying files outside the approved workspace

\- Performing external actions

\- Publishing evidence externally

Implement:

\- Sandboxed execution

\- Workspace restrictions

\- Tool allowlists

\- Command validation

\- Execution timeouts

\- Resource limits

\- Secret redaction

Do not execute arbitrary generated commands

on the host operating system.

\# 14. PROJECT STRUCTURE

Use a modular structure:

src/

  agents/

  orchestration/

  observability/

  evidence/

  api/

  todo_api/

dashboard/

  pages/

  components/

tests/

  unit/

  integration/

  api/

  e2e/

playwright/

  tests/

scripts/

evidence/

  runs/

docs/

Include:

\- [README.md](http://README.md)

\- .env.example

\- Dockerfile

\- docker-compose.yml

\- pyproject.toml

\- Playwright configuration

\- GitHub Actions workflow

\# 15. IMPLEMENTATION PHASES

PHASE 1:

Requirements and architecture

PHASE 2:

Project scaffolding

PHASE 3:

AutoGen agents and orchestration

PHASE 4:

Structured evidence collection

PHASE 5:

FastAPI execution backend

PHASE 6:

Streamlit dashboard

PHASE 7:

OpenTelemetry and Langfuse

PHASE 8:

Todo API and automated verification

PHASE 9:

Playwright recording

PHASE 10:

Allure integration

PHASE 11:

Evidence packaging

PHASE 12:

Failure handling and security

PHASE 13:

Docker Compose integration

PHASE 14:

End-to-end verification

PHASE 15:

Documentation and demo preparation

\# 16. QUALITY GATES

At every phase:

1\. Implement the required functionality.

2\. Run relevant tests.

3\. Verify actual results.

4\. Fix implementation errors.

5\. Record verification evidence.

6\. Update implementation status.

Do not mark a task complete without evidence.

Do not claim 100% test coverage unless measured.

Do not fabricate:

\- Screenshots

\- Videos

\- Test results

\- LLM traces

\- Execution logs

Clearly distinguish mocked tests from live execution.

\# 17. REUSABILITY

Design the evidence collection platform independently

of the agent orchestration framework.

Create interfaces that allow replacing AutoGen

with Microsoft Agent Framework in the future.

Avoid tight coupling between:

\- AutoGen

\- Evidence collection

\- Langfuse

\- Streamlit

\- Testing

\- Reporting

\# 18. DEMONSTRATION

Create a repeatable demo command:

./scripts/start\_[demo.sh](http://demo.sh)

The demonstration should:

1\. Validate the environment.

2\. Start required services.

3\. Run the AutoGen workflow.

4\. Capture execution evidence.

5\. Execute API tests.

6\. Record browser interactions.

7\. Generate Allure results.

8\. Validate the evidence manifest.

9\. Produce an execution summary.

Fail clearly if a required operation cannot complete.

\# 19. DOCUMENTATION

Generate:

[README.md](http://README.md)

docs/[architecture.md](http://architecture.md)

docs/[implementation-plan.md](http://implementation-plan.md)

docs/[agent-workflow.md](http://agent-workflow.md)

docs/[observability.md](http://observability.md)

docs/[testing.md](http://testing.md)

docs/[evidence-management.md](http://evidence-management.md)

docs/[demo-guide.md](http://demo-guide.md)

docs/[troubleshooting.md](http://troubleshooting.md)

Include:

\- Setup instructions

\- Required environment variables

\- Commands

\- Architecture decisions

\- Test procedures

\- Demo instructions

\- Known limitations

\# 20. EXECUTION INSTRUCTIONS

Start by inspecting the existing repository.

Reuse working components where appropriate.

Do not overwrite existing work unnecessarily.

Create an implementation backlog with:

\- Task ID

\- Description

\- Dependencies

\- Acceptance criteria

\- Verification method

\- Status

Then implement tasks in dependency order.

Use a persistent progress document so work can

resume across Claude Code sessions.

Proceed autonomously through safe local development

and testing activities.

Stop at defined human approval gates.

If credentials or external services are unavailable:

\- Implement the integration.

\- Use clearly identified mocks for local testing.

\- Record what could not be verified.

\- Never claim that live integration succeeded.

\# FINAL ACCEPTANCE CRITERIA

The complete project must demonstrate:

[ ] Working AutoGen team

[ ] Real agent execution

[ ] Structured event logging

[ ] Execution replay

[ ] Live visualization

[ ] Langfuse integration

[ ] Functional Todo API

[ ] Automated API tests

[ ] Playwright browser recording

[ ] Allure report

[ ] Evidence manifest

[ ] Exportable evidence package

[ ] Human approval controls

[ ] Failure handling

[ ] Docker-based local setup

[ ] Complete documentation

FINAL DELIVERABLE

Provide:

1\. Complete implementation

2\. Verified test results

3\. Actual generated evidence

4\. Demo execution instructions

5\. Known limitations

6\. Final quality checklist

Start implementation now.



---

## How to use it in Claude Code

From your Ubuntu WSL2 terminal:



mkdir autogen-evidence-poc

cd autogen-evidence-poc

claude



Paste the master prompt.

### Recommended approach

Use the following checkpoints:


| Checkpoint | Goal                          |
| ---------- | ----------------------------- |
| 1          | Architecture and task backlog |
| 2          | AutoGen orchestration working |
| 3          | Evidence collection working   |
| 4          | Streamlit dashboard working   |
| 5          | Langfuse integration verified |
| 6          | Playwright and Allure working |
| 7          | Complete end-to-end demo      |


### Additional prompt for final verification

After implementation, use:



Perform a comprehensive implementation audit.

Compare the actual project against every requirement

in the original master prompt.

For each requirement, report:

1\. Implementation status

2\. Relevant source files

3\. Test coverage

4\. Actual test results

5\. Supporting evidence

6\. Missing functionality

7\. Recommended corrections

Execute available automated tests.

Verify:

\- Agent execution

\- Evidence persistence

\- Visualization

\- Langfuse tracing

\- Todo API functionality

\- Playwright recordings

\- Allure reports

\- Evidence integrity

Do not assume functionality works because source

files exist.

Do not fabricate successful test results.

Fix identified implementation problems that can be

resolved safely within the approved workspace.

Produce a final implementation coverage matrix.

Clearly identify anything that remains unverified.



### My recommendation

Use the **master prompt for implementation** and the **audit prompt for final verification**.

I've structured them to separate architecture, implementation, testing, evidence collection, and acceptance criteria. This helps Claude Code build an actual working POC rather than producing a collection of disconnected components.