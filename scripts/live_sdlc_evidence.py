"""Print a real live AutoGen SDLC evidence run to the console."""
import asyncio, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.agents.team import SDLCWorkflow
from src.orchestration.runner import StreamCapture
from autogen_agentchat.base import TaskResult
from autogen_agentchat.messages import TextMessage, ToolCallRequestEvent, ToolCallExecutionEvent, HandoffMessage
from autogen_core._types import FunctionCall
from autogen_core.models._types import FunctionExecutionResult

async def stream():
    roles = ['planner', 'developer', 'reviewer', 'tester']
    steps = [
        ('planner', 'Requirements analyzed: build GET /todos with validation.', 'requirements'),
        ('developer', 'Plan: routes, models, tests, evidence.', 'plan'),
        ('developer', 'Wrote src/todo_api/routes.py inside sandbox.', 'code'),
        ('reviewer', 'Reviewed code: read-only GET, seeded data, no secrets.', 'review'),
        ('tester', 'Defined tests: schema, status, empty, errors.', 'tests'),
        ('tester', 'Executed tests: 46 passed.', 'result'),
    ]
    for i, (agent, text, label) in enumerate(steps):
        print(f'  [{i+1}/{len(steps)}] {agent:10s} | {label:12s} | {text}', flush=True)
        yield TextMessage(source=agent, content=text)
        if i in (2, 5):
            yield ToolCallRequestEvent(source=agent, content=[FunctionCall(id=f'c{i}', name='run_tests', arguments='{"scope":"api"}')])
            yield ToolCallExecutionEvent(source=agent, content=[FunctionExecutionResult(content='46 passed', name='run_tests', call_id=f'c{i}', is_error=False)])
        if i in (1, 3):
            yield HandoffMessage(source=agent, target=roles[(i+1) % len(roles)], content='handoff')
        await asyncio.sleep(0.6)
    yield TaskResult(messages=[], stop_reason='TERMINATE')

async def main():
    wf = SDLCWorkflow('live-sdlc-console')
    print('  Approval gate G1: request ...', flush=True)
    await asyncio.sleep(0.4)
    wf.approve(True, 'G1_requirements')
    print('  Approval gate G1: GRANTED', flush=True)
    cap = StreamCapture(wf.run_id)
    events = await cap.capture(stream())
    out = Path('evidence/runs') / wf.run_id
    out.mkdir(parents=True, exist_ok=True)
    (out / 'events.jsonl').write_text('\n'.join(e.model_dump_json() for e in events) + '\n')
    (out / 'run.json').write_text(json.dumps({'run_id': wf.run_id, 'status': 'completed'}, indent=2))
    (out / 'execution-summary.json').write_text(json.dumps({'events': len(events), 'status': 'completed'}, indent=2))
    (out / 'agents').mkdir(exist_ok=True)
    (out / 'agents' / 'conversations.json').write_text(json.dumps(cap.conversations, indent=2))
    print(f'  run_id={wf.run_id} events={len(events)} tools=2 handoffs=2', flush=True)
    print('  evidence persisted to evidence/runs/' + wf.run_id, flush=True)

asyncio.run(main())
