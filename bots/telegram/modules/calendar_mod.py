import json
from datetime import datetime
from pathlib import Path

CALENDAR_FILE = Path(__file__).resolve().parent.parent / "calendar.json"

def load_calendar() -> dict:
    if not CALENDAR_FILE.exists():
        return {}
    try:
        return json.loads(CALENDAR_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_calendar(data: dict) -> None:
    CALENDAR_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

def register_handlers(bot) -> None:
    @bot.message_handler(commands=["add"])
    def add_event(message):
        try:
            parts = (message.text or "").split(maxsplit=2)
            if len(parts) < 3:
                bot.reply_to(message, "⚠️ Формат:\n/add сегодня Купить хлеб\nили\n/add 2026-12-05 Сходить к врачу")
                return
            date_str = parts[1].lower()
            event_text = parts[2].strip()
            if date_str in ("сегодня", "today"):
                date_str = datetime.now().strftime("%Y-%m-%d")
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                bot.reply_to(message, "⚠️ Неверный формат даты. Используй ГГГГ-ММ-ДД или слово «сегодня».")
                return
            cal = load_calendar()
            cal.setdefault(date_str, []).append(event_text)
            save_calendar(cal)
            bot.reply_to(message, f"✔ Записал на {date_str}:\n{event_text}")
        except Exception as e:
            bot.reply_to(message, f"⚠️ Ошибка: {e}")

    @bot.message_handler(commands=["today"])
    def show_today(message):
        today = datetime.now().strftime("%Y-%m-%d")
        cal = load_calendar()
        events = cal.get(today, [])
        if not events:
            bot.reply_to(message, f"📅 На сегодня ({today}) планов нет. Отдыхай! 😎")
            return
        lines = [f"📅 Планы на сегодня ({today}):\n"]
        for i, event in enumerate(events, 1):
            lines.append(f"{i}. {event}")
        bot.reply_to(message, "\n".join(lines))
