"""Шаблон библиотеки функций GeekHub.

Создана через: python3 main.py new <имя> --kind function
Использование из бота/программы (sys.path уже содержит корень GeekHub):
    from functions.<имя> import hello
Добавляй свои функции сюда; каждую функцию — отдельно, с коротким докстрингом.
Функции библиотеки не должны знать про Telegram и не должны запускать ботов.
"""
import datetime


def hello(name: str = "") -> str:
    """Приветствие по имени (пустое имя -> «друг»)."""
    name = (name or "").strip() or "друг"
    return f"Привет, {name}!"


def today_str() -> str:
    """Сегодняшняя дата строкой YYYY-MM-DD."""
    return datetime.date.today().isoformat()
