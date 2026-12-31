"""Конфиг LangBot: читает .env рядом с файлом (без python-dotenv)."""
import os
from pathlib import Path

BASE = Path(__file__).resolve().parent


def _load_env() -> None:
    env_path = BASE / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        os.environ.setdefault(key, val)


_load_env()

BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN", "")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "").rstrip("/")

# Озвучка (кнопка 🔊 в боте): включена по умолчанию, движок — gTTS.
# Edge TTS на этом телефоне роняет proot (SIGABRT, пустой mp3) — поэтому
# не по умолчанию; на ПК можно поставить TTS_ENGINE=edge в .env.
TTS_ENABLED = os.getenv("TTS_ENABLED", "true").strip().lower() not in ("0", "false", "no", "off", "")
TTS_ENGINE = os.getenv("TTS_ENGINE", "gtts").strip().lower()

ASSETS_DIR = BASE / "assets"
DB_PATH = BASE / "langbot.db"
TTS_DIR = BASE / "tts_temp"
TTS_DIR.mkdir(parents=True, exist_ok=True)
