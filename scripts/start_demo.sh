#!/usr/bin/env bash
# Reproducible AutoGen Evidence POC demonstration.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "[1/6] Environment"
.venv/bin/python -c "import autogen_core,fastapi,streamlit; print('ok')"
echo "[2/6] Tests"
.venv/bin/python -m pytest -q
echo "[3/6] Start API"
.venv/bin/uvicorn src.api.main:app --host 127.0.0.1 --port 18000 > /tmp/evidence-api.log 2>&1 &
API_PID=$!
trap 'kill $API_PID 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if curl -s -o /dev/null http://127.0.0.1:18000/openapi.json; then break; fi
  sleep 1
done
if ! curl -s -o /dev/null http://127.0.0.1:18000/openapi.json; then
  echo "API failed to start:"; cat /tmp/evidence-api.log; exit 1
fi
echo "[4/6] Create run via API"
curl -s -X POST http://127.0.0.1:18000/runs -H 'Content-Type: application/json' \
  -d '{"task":"demonstrate AutoGen SDLC workflow","approved":true}'
echo
echo "[5/6] Playwright dashboard recording"
.venv/bin/streamlit run dashboard/streamlit_app.py --server.address 127.0.0.1 --server.port 18501 --server.headless true > /tmp/evidence-dashboard.log 2>&1 &
DASH_PID=$!
trap 'kill $API_PID $DASH_PID 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if curl -s -o /dev/null http://127.0.0.1:18501/_stcore/health; then break; fi
  sleep 1
done
DASHBOARD_URL=http://127.0.0.1:18501 npx playwright test --config playwright/playwright.config.ts
echo "[6/6] Evidence summary"
.venv/bin/python - <<'PY'
from pathlib import Path
from src.evidence.manifest import validate_manifest
runs=[p for p in Path('evidence/runs').iterdir() if p.is_dir()]
if runs:
    r=sorted(runs)[-1]
    print('latest run:',r.name,'manifest valid:',validate_manifest(r))
PY
echo "Demo complete."
