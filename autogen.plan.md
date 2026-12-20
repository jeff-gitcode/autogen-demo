Best Practices: Microsoft AutoGen + Todo API POC

Jeff, for a small POC using Microsoft AutoGen to retrieve a Todo list, I recommend starting with one AI agent, one read-only tool, and a simple REST API.

The goal is to demonstrate how an AI agent can interact with an existing API without introducing unnecessary multi-agent complexity.

Important: Microsoft AutoGen is now in maintenance mode. Microsoft recommends Microsoft Agent Framework for new projects. However, AutoGen is still suitable for learning and experimentation.

1\. Recommended Architecture

For this POC, I suggest:

Python + FastAPI: Expose API endpoints.
Microsoft AutoGen: Implement the AI agent.
OpenAI or Azure OpenAI: Provide the LLM.
Todo API: Return Todo data.
One read-only tool: Allow the agent to retrieve Todos.
Request flow
User requests: "Show me my Todo list."
FastAPI receives the request.
AutoGen agent interprets the request.
Agent invokes get\_todos().
The tool retrieves the Todo list.
Agent returns the result.

Design principle: The agent should never access the database directly. It should interact with the existing API through a well-defined tool.

2. Suggested Project Structure
todo-autogen-poc/
│
├── app/
│   ├── main.py
│   ├── agents/
│   │   └── todo\_agent.py
│   ├── tools/
│   │   └── todo\_tools.py
│   └── services/
│       └── todo\_service.py
│
├── requirements.txt
└── .env


This separates:

API responsibilities
Agent configuration
Tool definitions
Business logic
3. Implementation
Step 1: Install Dependencies
pip install fastapi uvicorn httpx \\
    autogen-agentchat "autogen-ext\[openai\]" \\
    python-dotenv


Microsoft's AutoGen AgentChat documentation supports creating agents with Python function tools.

Step 2: Todo Service

app/services/todo\_service.py

For simplicity, use mock data initially.

async def fetch\_todos() -&gt; listreturn \[
        {
            "id": 1,
            "title": "Learn AutoGen",
            "completed": False
        },
        {
            "id": 2,
            "title": "Build Todo API",
            "completed": True
        }
    \]


Later, replace this implementation with an HTTP request to your actual Todo API.

Step 3: Define the Agent Tool

app/tools/todo\_tools.py

from app.services.todo\_service import fetch\_todos

async def get\_todos() -&gt; list"""Retrieve the current list of Todo items."""
    return await fetch\_todos()


Best practice: Keep tools small, typed, and focused on a single business operation.

Step 4: Create AutoGen Agent

app/agents/todo\_agent.py

from autogen\_agentchat.agents import AssistantAgent
from autogen\_ext.models.openai import (
    OpenAIChatCompletionClient
)

from app.tools.todo\_tools import get\_todos


def create\_todo\_agent(model\_client):
    return AssistantAgent(
        name="todo\_agent",
        model\_client=model\_client,
        tools=\[get\_todos\],
        system\_message="""
        You are a Todo assistant.

        Responsibilities:
        - Retrieve Todo items using get\_todos.
        - Present results clearly.
        - Never invent Todo items.
        - Do not create, update, or delete Todos.
        """,
        reflect\_on\_tool\_use=True
    )


AssistantAgent supports function tools and tool-result reflection.

Step 5: Expose FastAPI Endpoint

app/main.py

import os

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load\_dotenv

from autogen\_ext.models.openai import (
    OpenAIChatCompletionClient
)

from app.agents.todo\_agent import create\_todo\_agent

load\_dotenv()

app = FastAPI()


class ChatRequest(BaseModel):
    message: str


@app.post("/agent/ask")
async def ask\_agent(request: ChatRequest):

    model\_client = OpenAIChatCompletionClient(
        model=os.getenv("OPENAI\_MODEL", "gpt-4o")
    )

    try:
        agent = create\_todo\_agent(model\_client)

        result = await agent.run(
            task=request.message
        )

        return {
            "response": result.messages\[-1\].to\_text()
        }

    finally:
        await model\_client.close()


Configure your API key using the OPENAI\_API\_KEY environment variable.

Step 6: Run
uvicorn app.main:app --reload


Test:

curl -X POST http://localhost:8000/agent/ask \\
  -H "Content-Type: application/json" \\
  -d '{"message":"Show me all my Todos"}'


Example response:

{
  "response": "Here are your Todos:\\n1. Learn AutoGen - Pending\\n2. Build Todo API - Completed"
}


This is an illustrative response. The exact formatting depends on the model.

4. Best Practices for Your POC
Area	Recommendation
Agents	Start with one AssistantAgent
Tools	One get\_todos() tool
Database	Access through service/API layer
Security	Read-only permissions
Tool execution	No arbitrary code execution
Agent state	Create a fresh agent per request
Configuration	Environment variables
Error handling	Handle API errors explicitly
Testing	Mock Todo service and model
Observability	Log tool calls, errors, and latency
Important architectural recommendation

If your API only needs to return Todo data through:

GET /api/todos


You do not need an AI agent.

Use a normal REST API for deterministic operations.

AutoGen becomes useful when you want natural-language interaction, such as:

"Show my incomplete Todos."
"Which tasks have I finished?"
"Summarise my Todo list."

For your current scope, only expose get\_todos() to the agent.

5. POC Acceptance Criteria

Your POC should demonstrate:

FastAPI receives a natural-language request.
AutoGen selects the appropriate tool.
get\_todos() executes successfully.
Todo data is returned to the agent.
The agent produces a readable response.
No Todo data can be modified.
Tool calls and failures are observable.
My Recommendation

For an AutoGen learning POC:

Start with:

FastAPI + AutoGen AssistantAgent + Function Tool + Mock Todo Service

Do not introduce:

Multi-agent orchestration
GroupChat
MCP server
RAG or vector database
Message queues

These are unnecessary for a read-only Todo-list POC.

For a new production-oriented project, I would choose Microsoft Agent Framework instead, since it is the successor to AutoGen and supports both Python and .NET.



**No, Jeff. Not 100% yet.** The previous example covers the basic AutoGen concept, but it isn't a complete, production-quality POC.

### What's already covered

✅ Basic architecture  
✅ Single AutoGen agent  
✅ Read-only Todo tool  
✅ FastAPI endpoint  
✅ Mock Todo data  
✅ Basic natural-language interaction

### What's missing or needs improvement


| Area                          | Status          |
| ----------------------------- | --------------- |
| Working, validated code       | ⚠️ Needs fixing |
| Real Todo API integration     | ❌               |
| API authentication            | ❌               |
| Dependency injection          | ❌               |
| Error handling and timeouts   | ❌               |
| Structured JSON responses     | ❌               |
| Unit and integration tests    | ❌               |
| Logging and observability     | ❌               |
| LLM cost and token tracking   | ❌               |
| Tool execution limits         | ❌               |
| Docker setup                  | ❌               |
| README and setup instructions | ❌               |


**Important:** The original `fetch_todos()` and `get_todos()` examples also contain Python syntax errors, so they need correcting.

### My recommendation

For a well-designed POC, I suggest five layers:

1. **API Layer:** FastAPI endpoints
2. **Agent Layer:** AutoGen AssistantAgent
3. **Tool Layer:** Read-only Todo tools
4. **Service Layer:** HTTP client for the Todo API
5. **Testing Layer:** Unit and integration tests

### Definition of Done

The POC should:

- Run locally with documented commands.
- Retrieve Todo data through a real or mock API.
- Support natural-language requests.
- Prevent Todo modifications.
- Handle failures gracefully.
- Include automated tests.
- Produce predictable, structured results.
- Record tool execution and LLM usage.

**Bottom line:** The previous answer is a starting point, not a fully implemented POC. I'd keep the single-agent architecture but complete the missing engineering practices before calling it finished.



show me the full implemented POC



Jeff, I've put together a complete Microsoft AutoGen Todo API POC with source code, tests, configuration, Dockerfile, and setup instructions.

📦 Download the Project

\[Download Todo AutoGen POC (ZIP).zip\](https://api.asm.skype.com/v1/objects/0-cus-d19-2ab335e06175c5f432e69ba39669ecd6/views/original/Download Todo AutoGen POC (ZIP).zip)

1\. Architecture

The POC follows this flow:

User sends a natural-language request.
FastAPI passes it to the AutoGen agent.
The agent invokes the read-only get\_todos() tool.
The tool calls GET /internal/todos.
The agent returns a natural-language answer and structured Todo data.
2. What's Implemented
Component	Implementation
REST API	FastAPI
AI Agent	AutoGen AssistantAgent
LLM	OpenAI
Tool calling	get\_todos()
Todo service	HTTP client with mock data
Authentication	API-key-based demo authentication
Validation	Pydantic
Error handling	API errors and timeouts
Observability	Logging and token usage
Testing	Pytest
Deployment	Dockerfile
3. Run the POC

Extract the ZIP and open the project directory.

Install dependencies:

python -m venv .venv
source .venv/bin/activate

pip install -e ".\[test\]"


Configure:

cp .env.example .env


Update .env with your OpenAI API key.

Start the API:

uvicorn app.main:app --reload


Open Swagger:

http://localhost:8000/docs

4. Test the Todo API
curl http://localhost:8000/internal/todos \\
  -H "X-API-Key: local-demo-secret"

5. Test the AutoGen Agent
curl -X POST http://localhost:8000/agent/ask \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: local-demo-secret" \\
  -d '{"message":"Show me my incomplete Todos"}'

6. Run Automated Tests
pytest -q


Validation status: Python syntax checks and both Todo HTTP-client tests passed. The full test suite and live OpenAI integration have not been executed, so I wouldn't claim the POC is fully verified yet.

Important Recommendation

Microsoft's AutoGen repository has been archived and is no longer maintained. Microsoft recommends Agent Framework for new projects.

This implementation intentionally uses AutoGen, as requested, and is intended for learning and experimentation rather than production deployment.

The README contains the full project structure, configuration, API examples, Docker limitations, and testing instructions.

