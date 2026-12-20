from pydantic import BaseModel, Field

class Todo(BaseModel):
    id: int
    title: str
    completed: bool

class AskRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)

class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0

class AskResponse(BaseModel):
    answer: str
    todos: list[Todo]
    tool_called: bool
    usage: Usage
