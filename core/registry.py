"""Реестр модулей GeekHub — ядро НЕ импортирует код модулей, только читает данные.

Принципы:
- Новый модуль = новая папка с manifest.json. Старый код при этом НЕ меняется.
- Битый/невалидный модуль попадает в errors, остальные продолжают работать.
- «Основные» (status=main) идут первыми; отключить модуль = enabled=false в его manifest.json.
- Схема manifest.json v1 стабильна: name,title,kind,entry,status,enabled,description.

Использование:
    from core.registry import load_registry, enabled_modules
    modules, errors = load_registry(Path('.'))
    for m in enabled_modules(modules): print(m['name'], m['entry_path'])
CLI: python3 -m core.registry [путь_к_GeekHub]
"""
import json
import re
import sys
from pathlib import Path

MANIFEST_NAMES = ("manifest.json", "module.json")
_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_STATUSES = ("main", "extra", "legacy")

DEFAULTS = {
    "title": "",
    "kind": "program",      # bot | program
    "entry": "main.py",
    "status": "extra",      # main | extra | legacy
    "enabled": True,
    "description": "",
}


def _normalize(raw, root, source):
    """Приводит запись к полному виду. Возвращает (module, error_or_None)."""
    if not isinstance(raw, dict):
        return None, f"{source}: запись не объект"
    name = str(raw.get("name") or "").strip()
    if not _NAME_RE.match(name):
        return None, f"{source}: неверное/пустое name={raw.get('name')!r}"
    m = dict(DEFAULTS)
    m.update({k: raw[k] for k in DEFAULTS if k in raw})
    m["name"] = name
    m["path"] = str(raw.get("path") or ".")
    m["repo_path"] = str(raw.get("repo_path") or m["path"])
    if "webapp" in raw:
        m["webapp"] = str(raw["webapp"])
    m["enabled"] = bool(m["enabled"])
    if m["status"] not in _STATUSES:
        m["status"] = "extra"
    base = (root / m["path"]).resolve() if m["path"] != "." else root.resolve()
    m["root"] = str(base)
    m["entry_path"] = str(base / str(m["entry"]))
    m["source"] = source
    # Проверка входа: нет файла — модуль помечается невалидным, но не ломает остальных
    m["ok"] = (base / str(m["entry"])).exists()
    err = None if m["ok"] else f"{source}: нет entry {m['root']}/{m['entry']}"
    return m, err


def _scan_manifests(root):
    """Папки bots/*, programs/*, functions/*, templates/* и корень: ищем manifest.json."""
    found = []
    candidates = []
    for parent in ("bots", "programs", "functions", "templates"):
        d = root / parent
        if d.is_dir():
            candidates.extend(sorted(p for p in d.iterdir() if p.is_dir()))
    candidates.extend(sorted(p for p in root.iterdir() if p.is_dir()))
    seen = set()
    for folder in candidates:
        if folder.resolve() in seen:
            continue
        seen.add(folder.resolve())
        for mf_name in MANIFEST_NAMES:
            mf = folder / mf_name
            if mf.is_file():
                found.append(mf)
                break
    return found


def load_registry(root):
    """root — корень GeekHub. Возвращает (modules, errors). Дубли по name/path отбрасываются."""
    root = Path(root).resolve()
    modules, errors, seen_names, seen_paths = [], [], set(), set()

    def add(raw, source, rel_base):
        m, err = _normalize(raw, rel_base, source)
        if err and m is None:
            errors.append(err)
            return
        if m["name"] in seen_names or m["root"] in seen_paths:
            return  # дубль (реестр modules.json имеет приоритет над сканом)
        seen_names.add(m["name"])
        seen_paths.add(m["root"])
        modules.append(m)
        if err:
            errors.append(err)

    # 1) Ручной реестр modules.json
    reg = root / "modules.json"
    if reg.is_file():
        try:
            data = json.loads(reg.read_text(encoding="utf-8"))
            for raw in data.get("modules", []):
                add(raw, "modules.json", root)
        except Exception as e:
            errors.append(f"modules.json: {e}")

    # 2) Автоскан папок с manifest.json (новые модули подхватываются сами)
    for mf in _scan_manifests(root):
        if mf.name == "manifest.json" and mf.parent == root:
            continue
        try:
            raw = json.loads(mf.read_text(encoding="utf-8"))
            raw.setdefault("path", str(mf.parent.relative_to(root)) if mf.parent != root else ".")
            add(raw, str(mf.relative_to(root)), root)
        except Exception as e:
            errors.append(f"{mf.relative_to(root)}: {e} (модуль пропущен, остальные целы)")

    return modules, errors


def enabled_modules(modules):
    """Включённые и валидные: сначала main, потом extra. Legacy — только если enabled вручную."""
    on = [m for m in modules if m.get("enabled") and m.get("ok", True)]
    rank = {"main": 0, "extra": 1, "legacy": 2}
    return sorted(on, key=lambda m: (rank.get(m["status"], 1), m["name"]))


def main_module(modules):
    for m in enabled_modules(modules):
        if m["status"] == "main":
            return m
    return None


def get(modules, name):
    for m in modules:
        if m["name"] == name:
            return m
    return None


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    mods, errs = load_registry(root)
    print(f"Модулей найдено: {len(mods)}")
    for m in enabled_modules(mods):
        mark = "★ main" if m["status"] == "main" else m["status"]
        print(f"  [ON ] {m['name']:24s} {mark:6s} entry={m['entry_path']}")
    for m in mods:
        if not m.get("enabled"):
            print(f"  [OFF] {m['name']:24s} {m['status']:6s} entry={m['entry_path']}")
    for e in errs:
        print(f"  [!] {e}")
