"""FastAPI application for the evidence platform."""

from fastapi import FastAPI

from src.api.events import router as events_router
from src.api.service import router as runs_router
from src.todo_api.routes import router as todo_router
from src.gateway.opencode_v1 import router as gateway_router

app = FastAPI(title="AutoGen Evidence Platform", version="0.1.0")
app.include_router(todo_router)
app.include_router(runs_router)
app.include_router(events_router)
app.include_router(gateway_router)
