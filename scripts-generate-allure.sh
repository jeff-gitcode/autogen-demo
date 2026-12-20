#!/usr/bin/env bash
# Regenerate allure-report from allure-results. Modify paths for your environment.
set -euo pipefail
cd "$(dirname "$0")"
ALLURE_LIB=/home/jeffl/.local/npm-global/lib/node_modules/allure-commandline/dist/lib
JAVA="/mnt/c/Program Files/Java/jdk-21/bin/java.exe"
WIN_LIB="$(wslpath -w "$ALLURE_LIB")"
CP="${WIN_LIB}\\*;${WIN_LIB}\\config"
"$JAVA" -classpath "$CP" io.qameta.allure.CommandLine generate "$(wslpath -w "$PWD/allure-results")" --clean -o "$(wslpath -w "$PWD/allure-report")"
echo "Allure report: $PWD/allure-report/index.html"
