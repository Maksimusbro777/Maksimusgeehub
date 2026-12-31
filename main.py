#!/usr/bin/env python3
"""GeekHub — точка входа. Вся логика в geekhub.py, модули — в core/registry.

Старый корневой бот сохранён как main_legacy.py (выключен в modules.json).
Запуск: python3 main.py [list|check|run|new]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geekhub import main

if __name__ == "__main__":
    raise SystemExit(main())
