#!/usr/bin/env bash
# Generate an Allure 3 report from only the latest passing e2e journey result,
# including all referenced attachments.
set -euo pipefail
cd "$(dirname "$0")"
ALLURE3=/home/jeffl/.local/allure3/node_modules/allure/cli.js
rm -rf allure-results-current allure-report3
mkdir -p allure-results-current
python3 - <<'PY'
import json,glob,shutil,os
src='allure-results'; dst='allure-results-current'
for f in glob.glob(src+'/*-result.json'):
    d=json.load(open(f))
    if d.get('status')=='passed' and 'records the live agent evidence dashboard' in d.get('name',''):
        shutil.copy2(f, dst)
        for a in d.get('attachments',[]):
            s=a.get('source','')
            p=os.path.join(src,s)
            if os.path.exists(p): shutil.copy2(p, os.path.join(dst,s))
            else: print('WARN missing attachment',s)
PY
mv allure-results allure-results-all
mv allure-results-current allure-results
/usr/bin/node "$ALLURE3" generate --clean --output ./allure-report3 --name "AutoGen evidence journey — latest passing clip"
mv allure-results allure-results-current
mv allure-results-all allure-results
echo "Allure 3 report: $PWD/allure-report3/index.html"
