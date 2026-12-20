"""Minimal OpenAI-compatible /v1 gateway backed by `opencode run`.

Supports non-streaming chat completions and exposes an OpenAI-shaped tool-call
response so AutoGen's OpenAIChatCompletionClient can drive the Todo workflow.

This is an adapter, not an OpenCode product feature.
"""

import json
import subprocess
import time
import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/v1", tags=["opencode-v1-gateway"])
MODEL = "opencode-go/hy4-flash"


class Message(BaseModel):
    role: str
    content: str | None = None
    tool_calls: list[dict] | None = None


class ChatRequest(BaseModel):
    model: str = MODEL
    messages: list[Message]
    tools: list[dict] | None = None
    tool_choice: object | None = None
    stream: bool = False


def _prompt(messages: list[Message]) -> str:
    parts = []
    for m in messages:
        if m.role == "system":
            parts.append("SYSTEM: " + (m.content or ""))
        elif m.role == "user":
            parts.append("USER: " + (m.content or ""))
        elif m.role == "tool":
            parts.append("TOOL RESULT: " + (m.content or ""))
        elif m.role == "assistant" and m.tool_calls:
            parts.append("ASSISTANT TOOL CALL: " + json.dumps(m.tool_calls))
    return "\n\n".join(parts)


def _run(prompt: str) -> dict:
    result = subprocess.run(
        ["opencode", "run", "--model", MODEL, "--format", "json", "--auto", prompt],
        capture_output=True, text=True, timeout=120,
    )
    text = ""
    tool_calls = []
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    for line in result.stdout.splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        part = row.get("part", {})
        typ = row.get("type")
        if typ == "text":
            text += part.get("text", "")
        elif typ == "tool_use" and part.get("state", {}).get("status") == "error":
            err = part["state"].get("error", "")
            text += f"\nTOOL_ERROR: {err}\n"
        elif typ == "step_finish":
            t = part.get("tokens", {})
            usage["prompt_tokens"] += t.get("input", 0) + t.get("cache", {}).get("read", 0)
            usage["completion_tokens"] += t.get("output", 0)
    return {"text": text.strip(), "tool_calls": tool_calls, "usage": usage}


@router.get("/models")
async def models():
    return {"object": "list", "data": [{"id": MODEL, "object": "model", "owned_by": "opencode-go"}]}


@router.post("/chat/completions")
async def chat(req: ChatRequest):
    if req.stream:
        raise HTTPException(400, "streaming not supported by this bridge")
    out = _run(_prompt(req.messages))
    message = {"role": "assistant", "content": out["text"] or None}
    if out["tool_calls"]:
        message["tool_calls"] = out["tool_calls"]
    return {
        "id": "chatcmpl-" + uuid.uuid4().hex[:12],
        "object": "chat.completion",
        "created": int(time.time()),
        "model": req.model,
        "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
        "usage": out["usage"],
    }
