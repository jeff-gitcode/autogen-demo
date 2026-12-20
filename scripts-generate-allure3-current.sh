#!/usr/bin/env bash
# Generate an Allure 3 report from only the latest passing e2e journey result.
set -euo pipefail
cd "$(dirname "$0")"
ALLURE3=/home/jeffl/.local/allure3/node_modules/allure/cli.js
rm -rf allure-results-current allure-report3
mkdir -p allure-results-current
cp allure-results/*-result.json allure-results-current/ 2>/dev/null || true
# Keep only results whose name is the current passing journey clip
python3 - <<'PY'
import json,glob,os
for f in glob.glob('allure-results-current/*-result.json'):
    d=json.load(open(f))
    if not (d.get('status')=='passed' and 'records the live agent evidence dashboard' in d.get('name','')):
        os.remove(f)
PY
mv allure-results allure-results-all
mv allure-results-current allure-results
/usr/bin/node "$ALLURE3" generate --clean --output ./allure-report3 --name "AutoGen evidence journey — latest passing clip"
mv allure-results allure-results-current
mv allure-results-all allure-results
echo "Allure 3 report: $PWD/allure-report3/index.html"
