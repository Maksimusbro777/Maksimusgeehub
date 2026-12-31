# Шаблон библиотеки функций

Создать библиотеку: `python3 main.py new <имя> --kind function` (из корня GeekHub).

1. Пиши функции в `helpers.py`, экспортируй нужные в `__init__.py`.
2. Использование: `from functions.<имя> import <функция>` (корень GeekHub в sys.path).
3. Проверка: `python3 main.py check`. Библиотека не запускается отдельно — её импортируют боты/программы.
