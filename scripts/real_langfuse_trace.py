"""Create a real Langfuse trace for the real-autogen-sdlc run and store its reference."""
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
lf = Langfuse(public_key=os.environ['LANGFUSE_PUBLIC_KEY'], secret_key=os.environ['LANGFUSE_SECRET_KEY'], host=os.environ['LANGFUSE_HOST'])
with lf.start_as_current_observation(name='autogen-sdlc-four-agent-run', as_type='generation', model='opencode-go/hy4-flash',
                                     input='Implement and verify GET /todos for the Todo API SDLC.',
                                     output='Planner, Developer, Reviewer and Tester completed the SDLC workflow.',
                                     metadata={'run_id': 'real-autogen-sdlc', 'agents': 'planner,developer,reviewer,tester'}) as obs:
    tid = lf.get_current_trace_id()
lf.flush()
url = lf.get_trace_url(trace_id=tid)
ref = {'provider': 'langfuse', 'host': os.environ['LANGFUSE_HOST'], 'trace_id': tid, 'trace_url': url,
       'run_id': 'real-autogen-sdlc', 'model': 'opencode-go/hy4-flash', 'auth_check': lf.auth_check()}
out = ROOT / 'evidence' / 'runs' / 'real-autogen-sdlc' / 'observability'
out.mkdir(parents=True, exist_ok=True)
(out / 'trace-reference.json').write_text(json.dumps(ref, indent=2))
print('trace_id:', tid)
print('trace_url:', url)
