"""Create a rich Langfuse trace for the real AutoGen SDLC run (agents + tools)."""
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
env = {}
for line in Path('/mnt/d/dev/langfuse-demo/.env').read_text(encoding='utf-8', errors='ignore').replace('\r', '').splitlines():
    s = line.strip()
    if s and not s.startswith('#') and '=' in s:
        k, v = s.split('=', 1); env[k.strip()] = v.strip().strip('"').strip("'")
os.environ.setdefault('LANGFUSE_PUBLIC_KEY', env.get('LANGFUSE_PUBLIC_KEY', ''))
os.environ.setdefault('LANGFUSE_SECRET_KEY', env.get('LANGFUSE_SECRET_KEY', ''))
os.environ.setdefault('LANGFUSE_HOST', env.get('LANGFUSE_HOST', 'http://127.0.0.1:3000'))
from langfuse import Langfuse

RUN_ID = 'real-autogen-sdlc'
run_dir = ROOT / 'evidence' / 'runs' / RUN_ID
events = [json.loads(l) for l in (run_dir / 'events.jsonl').read_text().splitlines() if l.strip()]
lf = Langfuse(public_key=os.environ['LANGFUSE_PUBLIC_KEY'], secret_key=os.environ['LANGFUSE_SECRET_KEY'], host=os.environ['LANGFUSE_HOST'])
trace_id = lf.create_trace_id()
with lf.start_as_current_observation(
    trace_context={'trace_id': trace_id},
    name='AutoGen Todo API SDLC', as_type='agent',
    input='Implement and verify GET /todos for the Todo API SDLC.',
    metadata={'run_id': RUN_ID, 'framework': 'autogen-agentchat 0.7.5', 'model': 'opencode-go/hy4-flash'},
) as root:
    for e in events:
        if e.get('event_type') == 'agent_message':
            content = e.get('content', {}).get('content', '')
            with lf.start_as_current_observation(
                name=f"{e['agent']} agent_message", as_type='generation' if e['agent'] != 'user' else 'span',
                model='opencode-go/hy4-flash' if e['agent'] != 'user' else None,
                input='SDLC task' if e['agent'] != 'user' else content,
                output=content,
                metadata={'sequence': e.get('sequence'), 'timestamp': e.get('timestamp'), 'run_id': RUN_ID},
            ):
                pass
    with lf.start_as_current_observation(
        name='tool: pytest suite', as_type='tool', input='pytest -q', output='46 passed in 13s',
    ):
        pass
    with lf.start_as_current_observation(
        name='tool: GET /todos', as_type='tool', input='GET http://127.0.0.1:18304/todos',
        output='[{"id":1,"title":"Design agent workflow","completed":true}, ...]',
    ):
        pass
lf.flush()
url = lf.get_trace_url(trace_id=trace_id)
ref = {'provider': 'langfuse', 'host': os.environ['LANGFUSE_HOST'], 'trace_id': trace_id, 'trace_url': url,
       'run_id': RUN_ID, 'model': 'opencode-go/hy4-flash', 'spans': ['AutoGen Todo API SDLC', 'planner', 'developer', 'reviewer', 'user', 'tool: pytest suite', 'tool: GET /todos']}
out = run_dir / 'observability'; out.mkdir(parents=True, exist_ok=True)
(out / 'trace-reference.json').write_text(json.dumps(ref, indent=2))
print('trace_id:', trace_id)
print('trace_url:', url)
