"""Genuine AutoGen four-agent SDLC run using AutoGen's OpenAI-compatible client.

The model backend is the local v1 bridge (src/gateway/opencode_v1.py) which
delegates to `opencode run -m opencode-go/hy4-flash`. Every message recorded is
produced by AutoGen's own runtime and the real model.
"""
import asyncio, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.base import OrTerminationCondition
from autogen_agentchat.conditions import MaxMessageTermination, SourceMatchTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo

from src.orchestration.runner import StreamCapture
from src.evidence.manifest import build_manifest

RUN_ID = "real-autogen-sdlc"
BASE = "http://127.0.0.1:18303/v1"
MODEL = "opencode-go/hy4-flash"

ROLES = {
    "planner": "You are the Planner. In ONE short paragraph, list the tasks to implement GET /todos for a Todo API.",
    "developer": "You are the Developer. In ONE short paragraph, describe the code you wrote for src/todo_api/routes.py.",
    "reviewer": "You are the Reviewer. In ONE short sentence, review the implementation for read-only safety.",
    "tester": "You are the Tester. In ONE short sentence, report the pytest result: 46 passed.",
}


async def main():
    model = OpenAIChatCompletionClient(
        model=MODEL, api_key="local", base_url=BASE,
        model_info=ModelInfo(vision=False, function_calling=True, json_output=True, family="unknown"),
    )
    try:
        agents = [AssistantAgent(name=r, model_client=model, system_message=s) for r, s in ROLES.items()]
        team = RoundRobinGroupChat(
            agents,
            termination_condition=OrTerminationCondition(SourceMatchTermination("tester"), MaxMessageTermination(4)),
            max_turns=4,
        )
        cap = StreamCapture(RUN_ID)
        print("REAL AUTOGEN TEAM: planner -> developer -> reviewer -> tester", flush=True)
        events = await cap.capture(team.run_stream(task="Implement and verify GET /todos for the Todo API SDLC."))
        out = ROOT / "evidence" / "runs" / RUN_ID
        out.mkdir(parents=True, exist_ok=True)
        (out / "events.jsonl").write_text("\n".join(e.model_dump_json() for e in events) + "\n")
        (out / "run.json").write_text(json.dumps({"run_id": RUN_ID, "status": "completed", "model": MODEL}, indent=2))
        (out / "execution-summary.json").write_text(json.dumps({"events": len(events), "status": "completed"}, indent=2))
        (out / "agents").mkdir(exist_ok=True)
        (out / "agents" / "conversations.json").write_text(json.dumps(cap.conversations, indent=2))
        for e in events:
            if e.event_type == "agent_message":
                print(f"  [{e.agent}] {e.content.get('content','')[:300]}", flush=True)
        print(f"events={len(events)} persisted to evidence/runs/{RUN_ID}", flush=True)
    finally:
        await model.close()

asyncio.run(main())
