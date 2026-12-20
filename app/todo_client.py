import httpx
from pydantic import TypeAdapter
from .models import Todo

class TodoServiceError(Exception):
    pass

class TodoClient:
    def __init__(self, base_url: str, api_key: str, timeout: float,
                 transport: httpx.AsyncBaseTransport | None = None):
        self._client = httpx.AsyncClient(
            base_url=base_url, timeout=timeout,
            headers={"X-API-Key": api_key}, transport=transport,
        )

    async def list_todos(self) -> list[Todo]:
        try:
            response = await self._client.get("/internal/todos")
            response.raise_for_status()
            return TypeAdapter(list[Todo]).validate_python(response.json())
        except (httpx.HTTPError, ValueError) as exc:
            raise TodoServiceError("Todo service unavailable or invalid response") from exc

    async def close(self) -> None:
        await self._client.aclose()
