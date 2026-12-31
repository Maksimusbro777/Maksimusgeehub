"""Пример библиотеки функций GeekHub: helpers.

Использование из бота/программы:
    from functions.helpers import greet, slugify, today_str

Функции не знают про Telegram, не запускают ботов и легко тестируются по отдельности.
"""
import datetime
import re


def greet(name: str = "") -> str:
    """Приветствие по имени (пустое имя -> «друг»)."""
    name = (name or "").strip() or "друг"
    return f"Привет, {name}! Сегодня {today_str()}."


def today_str() -> str:
    """Сегодняшняя дата строкой YYYY-MM-DD."""
    return datetime.date.today().isoformat()


def slugify(text: str) -> str:
    """Строка в интернет-адрес: «Мой Бот!» -> 'мой-бот' (латиница/цифры остаются как есть)."""
    text = (text or "").strip().lower()
    text = re.sub(r"[^a-z0-9а-яё-]+", "-", text)
    return re.sub(r"-{2,}", "-", text).strip("-")
