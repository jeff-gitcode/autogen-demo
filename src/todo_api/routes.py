"""Deterministic Todo API for the evidence platform."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/todos", tags=["todos"])


class Todo(BaseModel):
    id: int
    title: str
    completed: bool


SEED_TODOS = [
    Todo(id=1, title="Design agent workflow", completed=True),
    Todo(id=2, title="Implement evidence collection", completed=False),
    Todo(id=3, title="Verify dashboard and reports", completed=False),
]


@router.get("", response_model=list[Todo])
async def get_todos() -> list[Todo]:
    """Return the deterministic seed list. Read-only."""
    return SEED_TODOS
