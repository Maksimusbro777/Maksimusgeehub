#!/usr/bin/env python3
"""Пример программы GeekHub: калькулятор.

Запуск:  python3 main.py run example_program -- add 2 3   -> 5
         python3 main.py run example_program -- mul 4 5   -> 20
Без аргументов печатает подсказку. Только стандартная библиотека.
"""
import argparse
import operator

OPS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul}


def calc(op, numbers):
    if op == "div":
        result = float(numbers[0])
        for n in numbers[1:]:
            result /= n
        return result
    result = float(numbers[0])
    for n in numbers[1:]:
        result = OPS[op](result, n)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Пример программы: калькулятор")
    parser.add_argument("op", nargs="?", choices=[*OPS, "div"], help="операция: add|sub|mul|div")
    parser.add_argument("numbers", nargs="*", type=float, help="числа, минимум одно")
    args = parser.parse_args(argv)
    if not args.op or not args.numbers:
        parser.print_help()
        print("\nПример: add 2 3 -> 5")
        return 0
    result = calc(args.op, args.numbers)
    print(int(result) if float(result).is_integer() else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
