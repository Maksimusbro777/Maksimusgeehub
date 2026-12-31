#!/bin/sh
# Запуск основы GeekHub:  sh run.sh [list|check|run|new ...]
exec python3 "$(dirname "$0")/main.py" "$@"
