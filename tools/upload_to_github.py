#!/usr/bin/env python3
"""Заливка этого проекта в GitHub одним коммитом через GitHub API (Git Data API).

Запуск (в Termux или Linux/Alpine, из папки GeekHub):
    GITHUB_TOKEN=<твой PAT> python3 tools/upload_to_github.py --go
Без --go — только список файлов, которые будут загружены (сухой прогон).
Токен можно также ввести вручную (getpass), он нигде не сохраняется и не печатается.

Что НЕ загружается (как в .gitignore): .env и keys.env*, *.db, *.log, *.mp3,
__pycache__, tts_temp/, data/, calendar.json/phrases.json/feeds.json,
файлы с backup/bak/save в имени, а также текст с признаками токенов/ключей.
"""
import base64
import getpass
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER, REPO, BRANCH = "Maksimusbro777", "Maksimusgeehub", "main"
API = "https://api.github.com"

EXCLUDE_DIRS = {".git", "__pycache__", "tts_temp", "data", "_local_backups"}
EXCLUDE_SUFFIXES = {".pyc", ".mp3", ".log", ".db", ".save"}
EXCLUDE_NAMES = {"phrases.json", "calendar.json", "feeds.json"}
TEXT_SUFFIXES = {".py", ".md", ".json", ".txt", ".sh", ".html", ".css", ".js",
                 ".example", ".gitignore", ".env.example", ""}
SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b"),
    re.compile(r"(?i)(BOT_TOKEN|API_KEY|SECRET)\s*=\s*['\"][^'\"]{8,}['\"]"),
]


def is_secret_text(text):
    return any(p.search(text) for p in SECRET_PATTERNS)


def collect_files():
    files, skipped = [], []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.resolve() == Path(__file__).resolve():
            continue
        rel = path.relative_to(ROOT)
        if any(p in EXCLUDE_DIRS for p in rel.parts):
            skipped.append((str(rel), "dir"))
            continue
        name, low = path.name, path.name.lower()
        if path.suffix in EXCLUDE_SUFFIXES or name in EXCLUDE_NAMES:
            skipped.append((str(rel), "suffix/name"))
            continue
        if name == ".env" or low.startswith("keys.env"):
            skipped.append((str(rel), "secret-file"))
            continue
        if "backup" in low or name.endswith(".bak") or ".bak_" in name or low.startswith("main_before_"):
            skipped.append((str(rel), "backup"))
            continue
        if "_backup_" in str(rel):
            skipped.append((str(rel), "backup-dir"))
            continue
        if path.suffix in TEXT_SUFFIXES and path.stat().st_size < 300_000:
            try:
                text = path.read_text(encoding="utf-8", errors="strict")
            except (UnicodeDecodeError, OSError):
                text = None
            if text is not None and is_secret_text(text):
                skipped.append((str(rel), "SECRET-IN-TEXT"))
                continue
        files.append(rel)
    return files, skipped


def api(method, path, token, payload=None):
    """Запрос к GitHub API. DNS встроенного musl-Python на Android может не работать,
    поэтому транспорт — curl, если он есть; иначе urllib."""
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "Authorization": f"Bearer {token}"}
    curl = Path("/system/bin/curl")
    if curl.is_file():
        args = [str(curl), "-sS", "-X", method, API + path, "-w", "\n%{http_code}"]
        for k, v in headers.items():
            args += ["-H", f"{k}: {v}"]
        tmp = None
        try:
            if body is not None:
                tmp = tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False)
                tmp.write(body)
                tmp.close()
                args += ["--data-binary", "@" + tmp.name]
            proc = subprocess.run(args, capture_output=True, text=True, timeout=120)
        finally:
            if tmp is not None:
                Path(tmp.name).unlink(missing_ok=True)
        if proc.returncode != 0:
            raise RuntimeError(f"curl {method} {path}: {proc.stderr.strip()[:300]}")
        text, _, code = proc.stdout.rpartition("\n")
    else:
        req = urllib.request.Request(API + path, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code} {method} {path}: {e.read().decode('utf-8', 'replace')[:500]}")
    if not code.startswith("2"):
        raise RuntimeError(f"HTTP {code} {method} {path}: {text[:500]}")
    return json.loads(text) if text.strip() else {}


def main():
    go = "--go" in sys.argv
    delete_prefixes = [sys.argv[i + 1] for i, a in enumerate(sys.argv)
                       if a == "--delete-prefix" and i + 1 < len(sys.argv)]
    files, skipped = collect_files()
    total = sum((ROOT / f).stat().st_size for f in files)
    print(f"К загрузке: {len(files)} файлов, {total/1024:.0f} КБ")
    by_reason = {}
    for _p, r in skipped:
        by_reason[r] = by_reason.get(r, 0) + 1
    print("Пропущено по причинам:", by_reason)
    secrets = [p for p, r in skipped if r in ("secret-file", "SECRET-IN-TEXT")]
    print("Секреты (не загружаются):", secrets if secrets else "нет")
    if not go:
        print("\n--- файлы к загрузке ---")
        for f in files:
            print(f.as_posix())
        return 0

    token = (os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN") or "").strip()
    if not token:
        token = getpass.getpass("Введи GitHub PAT (ввод не виден): ").strip()
    if not token:
        print("Токен не задан. Пример: GITHUB_TOKEN=... python3 tools/upload_to_github.py --go")
        return 2

    # Если ветка уже есть — продолжаем с новым коммитом поверх неё, иначе создаём первую.
    parent_sha, base_tree = None, None
    try:
        ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}", token)
        parent_sha = ref["object"]["sha"]
        commit0 = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{parent_sha}", token)
        base_tree = commit0["tree"]["sha"]
    except RuntimeError:
        parent_sha, base_tree = None, None

    tree = []
    for i, rel in enumerate(files, 1):
        blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs", token,
                   {"content": base64.b64encode((ROOT / rel).read_bytes()).decode("ascii"),
                    "encoding": "base64"})
        tree.append({"path": rel.as_posix(), "mode": "100644", "type": "blob", "sha": blob["sha"]})
        if i % 50 == 0:
            print(f"... blobs {i}/{len(files)}")
    if delete_prefixes and base_tree:
        existing = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{base_tree}?recursive=1", token)
        new_paths = {f.as_posix() for f in files}
        deleted = [e["path"] for e in existing.get("tree", [])
                   if e.get("type") == "blob" and e["path"] not in new_paths
                   and any(e["path"].startswith(p) for p in delete_prefixes)]
        for pth in deleted:
            tree.append({"path": pth, "mode": "100644", "type": "blob", "sha": None})
        print(f"Удаление из репозитория (префиксы {delete_prefixes}): {len(deleted)} файлов")
    payload = {"tree": tree, "message": "GeekHub: все проекты — ядро, lang_bot, боты, программы, функции, шаблоны, тесты"}
    if base_tree:
        payload["base_tree"] = base_tree
    tree_obj = api("POST", f"/repos/{OWNER}/{REPO}/git/trees", token, payload)
    commit_payload = {"message": payload["message"], "tree": tree_obj["sha"]}
    if parent_sha:
        commit_payload["parents"] = [parent_sha]
    commit = api("POST", f"/repos/{OWNER}/{REPO}/git/commits", token, commit_payload)
    if parent_sha:
        api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}", token, {"sha": commit["sha"]})
    else:
        api("POST", f"/repos/{OWNER}/{REPO}/git/refs", token,
            {"ref": f"refs/heads/{BRANCH}", "sha": commit["sha"]})
    print("Готово. Коммит:", commit["sha"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
