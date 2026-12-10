#!/bin/sh
# Запуск: ./run.sh [test|spec|errors|copy|popcnt|vectors|all]
cd "$(dirname "$0")" || exit 1
exec python3 tasks.py "${1:-all}"
