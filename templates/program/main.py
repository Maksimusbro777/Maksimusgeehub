#!/usr/bin/env python3
"""Шаблон программы GeekHub.

Создана через: python3 main.py new <имя> --kind program
Пиши свою логику в main() ниже. Аргументы командной строки — через argparse,
данные ставь в файлы рядом с программой, секреты — только в .env.
"""
import argparse


def main(argv=None):
    parser = argparse.ArgumentParser(description="Моя новая программа GeekHub")
    parser.add_argument("name", nargs="?", default="мир", help="кого поприветствовать")
    args = parser.parse_args(argv)
    print(f"Привет, {args.name}! (шаблон программы — замени этот вывод своей логикой)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
