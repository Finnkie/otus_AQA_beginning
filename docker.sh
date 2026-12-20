#!/usr/bin/env bash
# Автотесты в Docker на любом ПК: ./docker.sh
set -euo pipefail
cd "$(dirname "$0")"

docker build -t otus-autotests .

rm -rf allure-results && mkdir -p allure-results
docker run --rm -v "$(pwd)/allure-results:/app/allure-results" otus-autotests

allure serve allure-results
