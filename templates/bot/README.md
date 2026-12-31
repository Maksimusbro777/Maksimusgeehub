# Шаблон бота

Создать бота: `python3 main.py new <имя> --kind bot` (из корня GeekHub).

1. Положи ключи в `.env` рядом с `main.py` (формат — в `.env.example`).
2. Зависимости: `pip install -r requirements.txt`.
3. Проверка: `python3 main.py check`. Запуск: `python3 main.py run <имя>`.
4. Пиши обработчики в `main.py` между метками в коде. Чужие модули не трогай.
