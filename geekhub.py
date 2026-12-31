#!/usr/bin/env python3
"""Основа GeekHub: единый запуск, проверка и создание модулей.

Правила (чтобы код легко было менять и ничего не ломалось):
- Ядро (core/) НЕ импортирует код модулей, только читает реестр.
- Модуль = отдельная папка с manifest.json + точка входа (entry).
- Старый код не трогаем: legacy-модули выключены в modules.json.
- Секреты — только в локальном .env, в коде их нет.

Команды:
    python3 main.py                 список модулей
    python3 main.py list            список модулей
    python3 main.py check           проверка реестра и синтаксиса
    python3 main.py run             запуск основного модуля (status=main)
    python3 main.py run <имя> -- <аргументы модулю>
    python3 main.py new <имя> [--kind bot|program|function] [--title "..."]
        bot      -> templates/bot/      в bots/<имя>/
        program  -> templates/program/  в programs/<имя>/
        function -> templates/function/ в functions/<имя>/
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from core.registry import enabled_modules, get as registry_get, load_registry, main_module

ROOT = Path(__file__).resolve().parent
_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
KINDS = ("bot", "program", "function")
DEST_PARENT = {"bot": "bots", "program": "programs", "function": "functions"}


def format_list(root=ROOT):
    mods, errs = load_registry(Path(root))
    lines = [f"Модулей найдено: {len(mods)}"]
    for m in enabled_modules(mods):
        mark = "★ main" if m["status"] == "main" else m["status"]
        lines.append(f"  [ON ] {m['name']:24s} {mark:6s} entry={m['entry_path']}")
    for m in mods:
        if not m.get("enabled"):
            lines.append(f"  [OFF] {m['name']:24s} {m['status']:6s} entry={m['entry_path']}")
    for e in errs:
        lines.append(f"  [!] {e}")
    return "\n".join(lines)


def _syntax_error(path):
    """None, если файл компилируется; иначе текст ошибки. Код не выполняется."""
    try:
        source = Path(path).read_text(encoding="utf-8")
    except OSError as e:
        return f"{path}: {e}"
    try:
        compile(source, str(path), "exec")
    except SyntaxError as e:
        return f"{path}: строка {e.lineno}: {e.msg}"
    return None


def check(root=ROOT):
    """Проверка без запуска ботов: реестр цел, у включённых модулей есть
    точка входа, ядро и включённые модули компилируются. (ok, строки отчёта)"""
    root = Path(root)
    mods, errs = load_registry(root)
    lines, ok = [], True
    for e in errs:
        ok = False
        lines.append(f"[!] {e}")
    for m in enabled_modules(mods):
        err = _syntax_error(m["entry_path"])
        if err:
            ok = False
            lines.append(f"[!] {m['name']}: {err}")
        else:
            lines.append(f"[OK] {m['name']} (entry компилируется)")
    core_files = sorted((root / "core").glob("*.py"))
    for f in core_files + [root / "geekhub.py", root / "main.py"]:
        if not f.is_file():
            continue
        err = _syntax_error(f)
        if err:
            ok = False
            lines.append(f"[!] ядро: {err}")
    lines.append("Итого: всё в порядке" if ok else "Итого: есть ошибки, смотри [!] выше")
    return ok, lines


def create_module(root, name, kind="bot", title=""):
    """Новый модуль из templates/module/. Существующую папку не перезаписывает."""
    root = Path(root)
    if kind not in KINDS:
        raise ValueError(f"kind должен быть одним из {KINDS}, а не {kind!r}")
    if not _NAME_RE.match(name or ""):
        raise ValueError("имя: только латиница, цифры, '-' и '_', начинается не с цифры")
    # Шаблон по виду (templates/bot|program|function), общий — запасной вариант.
    template = root / "templates" / kind
    if not template.is_dir():
        template = root / "templates" / "module"
    if not template.is_dir():
        raise FileNotFoundError(f"нет шаблона: {template}")
    dest = root / DEST_PARENT[kind] / name
    if dest.exists():
        raise FileExistsError(f"папка уже есть: {dest}")
    shutil.copytree(template, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    manifest_path = dest / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update(name=name, title=title or name, kind=kind, status="extra", enabled=True)
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (dest / ".env.example").write_text("BOT_TOKEN=\nMY_ID=\n", encoding="utf-8")
    return dest


def run_module(root, name=None, args=()):
    """Запуск модуля подпроцессом в его папке (cwd), код модуля не импортируется."""
    root = Path(root)
    mods, _errs = load_registry(root)
    module = registry_get(mods, name) if name else main_module(mods)
    if module is None:
        print("Основной включённый модуль не найден. Доступны:")
        print(format_list(root))
        return 2
    if not module.get("ok"):
        print(f"Нельзя запустить {module['name']}: нет entry {module['entry_path']}")
        return 2
    cmd = [sys.executable, module["entry_path"], *args]
    print(f"Запуск {module['name']}: {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, cwd=module["root"]).returncode
    except OSError as e:
        print(f"Не удалось запустить интерпретатор {cmd[0]}: {e}")
        print(f"Вручную из папки модуля: python3 {module['entry_path']}")
        return 127


def build_parser():
    p = argparse.ArgumentParser(prog="geekhub", description="Основа GeekHub: список, проверка, запуск, новые модули.")
    sub = p.add_subparsers(dest="command")
    sub.add_parser("list", help="список модулей")
    sub.add_parser("check", help="проверить реестр и синтаксис (без запуска)")
    run_p = sub.add_parser("run", help="запустить модуль (по умолчанию — основной)")
    run_p.add_argument("name", nargs="?", help="имя модуля из реестра")
    run_p.add_argument("args", nargs=argparse.REMAINDER, help="аргументы модулю после --")
    new_p = sub.add_parser("new", help="создать новый модуль из шаблона")
    new_p.add_argument("name", help="имя папки, например my_bot")
    new_p.add_argument("--kind", choices=KINDS, default="bot")
    new_p.add_argument("--title", default="", help="человеческое название")
    return p


def main(argv=None, root=ROOT):
    args = build_parser().parse_args(argv)
    if args.command in (None, "list"):
        print(format_list(root))
        if args.command is None:
            print("\nЗапуск: python3 main.py run   Проверка: python3 main.py check")
        return 0
    if args.command == "check":
        ok, lines = check(root)
        print("\n".join(lines))
        return 0 if ok else 1
    if args.command == "run":
        rest = list(args.args or [])
        if rest and rest[0] == "--":
            rest = rest[1:]
        return run_module(root, args.name, rest)
    if args.command == "new":
        try:
            dest = create_module(root, args.name, kind=args.kind, title=args.title)
        except (ValueError, FileExistsError, FileNotFoundError) as e:
            print(f"Ошибка: {e}")
            return 2
        print(f"Модуль создан: {dest}")
        print("Дальше: положи ключи в его .env, проверь: python3 main.py check")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
