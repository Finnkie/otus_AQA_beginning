#!/usr/bin/env bash
# Полный прогон (API + UI) и локальный отчёт Allure: ./run.sh

set -euo pipefail
cd "$(dirname "$0")"

rm -rf allure-results
.venv/bin/python -m pytest tests
allure serve allure-results
