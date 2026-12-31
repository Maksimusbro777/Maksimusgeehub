#!/usr/bin/env python3
"""Шаблон модуля GeekHub. Скопируй папку templates/module/ в bots/<имя>/ или programs/<имя>/,
переименуй в manifest.json поле name и поставь "enabled": true.

Модуль самодостаточен: свои зависимости (requirements.txt рядом), свои ключи — только в локальном .env.
Старые модули не трогаем и не импортируем.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_manifest():
    return json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))


def main():
    m = load_manifest()
    # TODO: твой код. Конфиг читай из .env рядом (не храни секреты в коде).
    print(f"Модуль {m['name']} ({m.get('title', '')}) запущен")


if __name__ == "__main__":
    main()
