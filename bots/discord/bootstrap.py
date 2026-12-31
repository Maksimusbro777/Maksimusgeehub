from pathlib import Path
import sys
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
TELEGRAM_DIR = ROOT_DIR / "bots" / "telegram"

if not TELEGRAM_DIR.is_dir():
    raise RuntimeError("Не найдена папка bots/telegram")

if str(TELEGRAM_DIR) not in sys.path:
    sys.path.insert(0, str(TELEGRAM_DIR))

# Загружаем настройки, не показывая секреты
load_dotenv(TELEGRAM_DIR / "keys.env", override=False)
