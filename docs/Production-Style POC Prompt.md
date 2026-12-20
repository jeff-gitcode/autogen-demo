ROLE

You are a senior software architect and AI engineer specializing in:

\- Microsoft AutoGen

\- Python

\- FastAPI

\- Clean Architecture

\- REST API design

\- AI agent orchestration

\- Automated testing

OBJECTIVE

Design and implement a complete Microsoft AutoGen POC

that allows users to retrieve Todo items using natural language.

SCOPE

The application supports reading Todo items only.

FUNCTIONAL REQUIREMENTS

FR-01: Expose GET /api/todos.

FR-02: Return Todo items containing id, title, and completed.

FR-03: Expose POST /agent/ask.

FR-04: Accept natural-language user requests.

FR-05: Implement one AutoGen AssistantAgent.

FR-06: Register get_todos() as an AutoGen tool.

FR-07: The agent must invoke get_todos() for Todo queries.

FR-08: Return structured Todo data and a natural-language answer.

FR-09: Handle empty lists and API failures.

FR-10: Disallow create, update, and delete operations.

ARCHITECTURE

Separate the application into:

1\. API Layer

   - FastAPI endpoints

   - Request validation

   - Response models

2\. Agent Layer

   - AutoGen AssistantAgent

   - Agent configuration

   - Tool registration

   - System instructions

3\. Tool Layer

   - get_todos()

   - Input/output validation

   - Read-only enforcement

4\. Service Layer

   - Todo HTTP client

   - Mock Todo API

   - Error handling

5\. Infrastructure Layer

   - Configuration

   - Logging

   - Dependency injection

TECHNICAL REQUIREMENTS

\- Python 3.11+

\- Microsoft AutoGen AgentChat

\- FastAPI

\- Pydantic

\- HTTPX

\- Environment variables

\- Async programming

\- OpenAI-compatible LLM

\- Pytest

\- Docker

BEST PRACTICES

1\. Follow SOLID principles where practical.

2\. Keep API, agent, tool, and service concerns separated.

3\. Avoid unnecessary abstractions.

4\. Use one agent only.

5\. Use one read-only tool.

6\. Never expose unrestricted code execution.

7\. Validate all API inputs and outputs.

8\. Implement timeout handling.

9\. Prevent hallucinated Todo records.

10\. Log agent and tool execution.

11\. Track token usage.

12\. Protect secrets.

13\. Use safe error responses.

14\. Avoid unnecessary multi-agent orchestration.

TESTING REQUIREMENTS

Implement:

1\. Unit tests for Todo services.

2\. Unit tests for Todo tools.

3\. API endpoint tests.

4\. Agent tests using mocked LLM responses.

5\. Integration tests using a mock Todo API.

6\. Tests for API failures and timeouts.

7\. Tests verifying that only read operations are permitted.

IMPLEMENTATION WORKFLOW

Phase 1: Requirements

\- Analyse requirements.

\- Identify assumptions.

\- Define acceptance criteria.

Phase 2: Architecture

\- Design the component structure.

\- Define component responsibilities.

\- Define API contracts.

\- Explain architectural decisions.

Phase 3: Implementation

\- Create the complete source code.

\- Implement every required component.

\- Include configuration and dependencies.

Phase 4: Testing

\- Implement automated tests.

\- Execute tests.

\- Fix failures.

\- Report test results.

Phase 5: Documentation

\- Generate [README.md](http://README.md).

\- Document installation.

\- Document configuration.

\- Provide example requests and responses.

\- Explain how to run tests.

\- Include Docker instructions.

DEFINITION OF DONE

The application must:

\- Start successfully.

\- Support GET /api/todos.

\- Support POST /agent/ask.

\- Successfully invoke the get_todos() tool.

\- Return Todo data.

\- Produce a natural-language response.

\- Prevent Todo modifications.

\- Handle errors gracefully.

\- Pass automated tests.

OUTPUT

Generate the complete working project.

Do not provide pseudocode or incomplete examples.

Do not leave TODO placeholders in required functionality.

Execute available tests and fix failures.

Clearly report anything that could not be verified.

IMPORTANT

Keep the implementation simple enough for a POC,

but structured so it can be extended later.

Use AutoGen as requested.

Identify any current framework lifecycle risks,

but do not silently replace AutoGen with another framework.



**Implementation rule:** Before writing code, create [`requirements.md`](http://requirements.md), [`architecture.md`](http://architecture.md), and [`implementation-plan.md`](http://implementation-plan.md). Then implement the project step by step. After implementation, run automated tests and fix any failures. Do not mark the task complete until you have checked the acceptance criteria. Report what was actually tested versus what remains unverified.



&nbsp;