"""API layer: FastAPI endpoints, validation, auth and safe error mapping."""

import logging
from collections.abc import AsyncIterator

from fastapi import Depends, FastAPI, Header, HTTPException

from .agent import AgentError, ask_todo_agent
from .models import AskRequest, AskResponse, Todo
from .settings import Settings, get_settings
from .todo_client import TodoClient, TodoServiceError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
app = FastAPI(title="Read-only Todo + AutoGen POC", version="0.1.0")

SAMPLE_TODOS = [
    Todo(id=1, title="Learn AutoGen", completed=False),
    Todo(id=2, title="Build Todo GET API", completed=True),
    Todo(id=3, title="Write tests", completed=False),
]


def require_key(
    x_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    if not x_api_key or x_api_key != settings.app_api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")


async def get_todo_client(settings: Settings = Depends(get_settings)) -> AsyncIterator[TodoClient]:
    client = TodoClient(settings.todo_api_url, settings.todo_api_key, settings.todo_timeout_seconds)
    try:
        yield client
    finally:
        await client.close()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


async def _list_todos() -> list[Todo]:
    """Read-only Todo source. Replace with a DB-backed GET or change TODO_API_URL."""
    return SAMPLE_TODOS


@app.get("/api/todos", response_model=list[Todo], dependencies=[Depends(require_key)])
@app.get("/internal/todos", response_model=list[Todo], dependencies=[Depends(require_key)])
async def list_todos() -> list[Todo]:
    return await _list_todos()


@app.post("/agent/ask", response_model=AskResponse, dependencies=[Depends(require_key)])
async def ask(
    request: AskRequest,
    client: TodoClient = Depends(get_todo_client),
    settings: Settings = Depends(get_settings),
) -> AskResponse:
    try:
        return await ask_todo_agent(request.message, client, settings)
    except TodoServiceError:
        raise HTTPException(502, "Todo service failed") from None
    except AgentError:
        raise HTTPException(502, "Agent failed; check server logs") from None
    except Exception:
        logging.exception("Unexpected agent error")
        raise HTTPException(502, "Agent failed; check server logs") from None
