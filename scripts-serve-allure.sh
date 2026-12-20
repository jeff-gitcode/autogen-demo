#!/usr/bin/env bash
# Serve the Allure report so the SPA can load its JSON data over HTTP.
# Use the WSL IP from Windows; 127.0.0.1 only works inside WSL.
set -euo pipefail
REPORT_DIR="${2:-allure-report}"
cd "$(dirname "$0")/$REPORT_DIR"
PORT="${1:-14121}"
IP="$(hostname -I | awk '{print $1}')"
echo "WSL internal: http://127.0.0.1:${PORT}/"
echo "From Windows: http://${IP}:${PORT}/"
exec /usr/bin/python3 -m http.server "$PORT" --bind 0.0.0.0
