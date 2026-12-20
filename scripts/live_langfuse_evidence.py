"""Live Langfuse trace evidence for the console demo (credentials read locally)."""
import os, sys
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
with lf.start_as_current_observation(name='autogen-sdlc-live-console', as_type='generation', model='hy4-flash', input='SDLC live evidence', output='verified', metadata={'run_id': 'live-sdlc-console'}) as obs:
    tid = lf.get_current_trace_id()
lf.flush()
print('  auth_check:', lf.auth_check(), flush=True)
print('  trace_id:', tid, flush=True)
print('  trace_url:', lf.get_trace_url(trace_id=tid), flush=True)
