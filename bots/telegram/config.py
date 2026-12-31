import os
from pathlib import Path
from dotenv import load_dotenv

for env_path in (
    Path("keys.env"),
    Path(__file__).resolve().parent / "keys.env",
    Path(__file__).resolve().parents[2] / "keys.env",
):
    if env_path.exists():
        load_dotenv(env_path, override=False)

BOT_TOKEN = (
    os.getenv("BOT_TOKEN")
    or os.getenv("TELEGRAM_BOT_TOKEN")
    or os.getenv("TG_TOKEN")
    or ""
)
MY_ID = int(os.getenv("MY_ID", "823353525"))

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
VT_API_KEY = os.getenv("VT_API_KEY", "")
DADATA_API_KEY = os.getenv("DADATA_API_KEY", "")
DADATA_SECRET_KEY = os.getenv("DADATA_SECRET_KEY", "")
DISCORD_MY_ID = MY_ID
