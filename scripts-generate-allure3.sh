#!/usr/bin/env bash
# Generate an Allure 3 report from ./allure-results into ./allure-report3.
set -euo pipefail
cd "$(dirname "$0")"
ALLURE3=/home/jeffl/.local/allure3/node_modules/allure/cli.js
/usr/bin/node "$ALLURE3" generate --clean --output ./allure-report3 --name "AutoGen Todo user journey — Allure 3"
echo "Allure 3 report: $PWD/allure-report3/index.html"
