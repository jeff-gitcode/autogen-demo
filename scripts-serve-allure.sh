#!/usr/bin/env bash
# Serve the generated Allure report over HTTP so the SPA can load its JSON data.
set -euo pipefail
cd "$(dirname "$0")/allure-report"
PORT="${1:-14120}"
echo "Allure report: http://127.0.0.1:${PORT}/"
exec /usr/bin/python3 -m http.server "$PORT" --bind 127.0.0.1
