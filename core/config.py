"""Центральные настройки GeekHub.

Секреты берутся только из окружения или корневого .env (см. .env.example),
в коде их нет. Импорт этого модуля сам подгружает корневой .env
(уже выставленные переменные окружения не перезаписываются).

Использование:
    from core import config
    config.BOT_TOKEN, config.MY_ID
    config.settings()   # свежий словарь на текущий момент
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(env_path=None):
    """Подгрузить .env (по умолчанию корневой). True, если файл был."""
    path = Path(env_path) if env_path else ROOT / ".env"
    if not path.is_file():
        return False
    try:
        from dotenv import load_dotenv

        load_dotenv(path, override=False)
        return True
    except Exception:
        # Запасной разбор KEY=VALUE — python-dotenv не обязателен для ядра.
        try:
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key:
                    os.environ.setdefault(key, value)
            return True
        except Exception:
            return False


def _int_env(name, default=0):
    try:
        return int(os.getenv(name) or default)
    except (TypeError, ValueError):
        return default


def settings():
    """Текущие настройки из окружения (без кэша на момент импорта)."""
    return {
        "BOT_TOKEN": os.getenv("BOT_TOKEN")
        or os.getenv("TELEGRAM_BOT_TOKEN")
        or os.getenv("TG_TOKEN")
        or "",
        "MY_ID": _int_env("MY_ID"),
        "LOG_LEVEL": os.getenv("GEEKHUB_LOG_LEVEL", "INFO") or "INFO",
        "OPENROUTER_API_KEY": os.getenv("OPENROUTER_API_KEY", ""),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY", ""),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
        "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY", ""),
    }


# Подгружаем корневой .env при импорте, затем снимок для удобства.
load_env()
_snapshot = settings()
BOT_TOKEN = _snapshot["BOT_TOKEN"]
MY_ID = _snapshot["MY_ID"]
LOG_LEVEL = _snapshot["LOG_LEVEL"]
