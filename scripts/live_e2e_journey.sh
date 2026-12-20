#!/usr/bin/env bash
set -euo pipefail
cd /mnt/d/dev/autogen-demo
.venv/bin/streamlit run dashboard/streamlit_app.py --server.address 127.0.0.1 --server.port 18501 --server.headless true > /tmp/live-e2e-st.log 2>&1 &
ST_PID=$!
trap 'kill $ST_PID 2>/dev/null || true' EXIT
for i in $(seq 1 30); do curl -s -o /dev/null http://127.0.0.1:18501/_stcore/health && break; sleep 1; done
APP_URL=http://127.0.0.1:18501 npx e2e run tests/autogen-evidence-journey.e2e.ts
V=$(find .e2e/results -path '*autogen-evidence-journey*' -name video.webm -printf '%T@ %p\n' | sort -nr | head -1 | cut -d' ' -f2-)
echo "  journey clip: $V"
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 "$V" | sed 's/^/  /'
