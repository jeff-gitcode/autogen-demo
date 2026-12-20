"""Tool layer: the single read-only AutoGen tool and its result capture."""

from dataclasses import dataclass

from .models import Todo
from .todo_client import TodoClient


@dataclass
class TodoTool:
    """Read-only get_todos() tool bound to a request-local TodoClient.

    The `observed` list captures exactly what the service returned so the API
    can return authoritative structured data instead of trusting the LLM.
    """

    client: TodoClient
    observed: list[Todo] | None = None

    async def get_todos(self) -> list[dict]:
        """Fetch the current read-only Todo list. Use for all Todo questions."""
        todos = await self.client.list_todos()
        self.observed = todos
        return [todo.model_dump() for todo in todos]
