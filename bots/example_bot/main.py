#!/usr/bin/env python3
"""Шаблон Telegram-бота GeekHub.

Создан через: python3 main.py new <имя> --kind bot
- Секреты только в .env рядом: BOT_TOKEN, MY_ID (см. .env.example)
- Без BOT_TOKEN запускается демо-режим и сразу завершается (ничего не ждёт)
- Логика бота пишется между обработчиками ниже; ядро GeekHub этот код не импортирует
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_env():
    """Мини-загрузчик .env рядом с ботом (python-dotenv не обязателен)."""
    env_file = HERE / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def demo():
    print("Демо-режим бота (нет BOT_TOKEN в .env).")
    print("Команды бота: /start — приветствие, /help — подсказка, любой текст — эхо.")


def main():
    load_env()
    token = (os.getenv("BOT_TOKEN") or "").strip()
    if not token:
        demo()
        return
    try:
        import telebot
        from telebot import types
    except ImportError:
        print("Нет pyTelegramBotAPI. Установи зависимости: pip install -r requirements.txt")
        return

    def my_id():
        try:
            return int(os.getenv("MY_ID") or 0)
        except ValueError:
            return 0

    bot = telebot.TeleBot(token)

    @bot.message_handler(commands=["start"])
    def start(message):
        if my_id() and message.chat.id != my_id():
            return
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.row("💬 Эхо", "ℹ️ Помощь")
        bot.send_message(message.chat.id, "Привет! Я пример бота GeekHub (bots/example_bot).", reply_markup=kb)

    @bot.message_handler(commands=["help"])
    def help_cmd(message):
        bot.reply_to(message, "Напиши любой текст — я его повторю. Кнопка «💬 Эхо» — то же самое.")

    @bot.message_handler(func=lambda m: (m.text or "") == "💬 Эхо")
    def echo_btn(message):
        bot.reply_to(message, "💬 Эхо включено: пиши текст.")

    @bot.message_handler(func=lambda m: (m.text or "") == "ℹ️ Помощь")
    def help_btn(message):
        help_cmd(message)

    @bot.message_handler(content_types=["text"])
    def echo(message):
        bot.reply_to(message, message.text)

    print("Бот запущен...")
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    main()
