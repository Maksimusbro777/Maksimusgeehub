import json
import os
import threading
import time
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent
CACHE_FILE = BASE_DIR / "models_cache.json"
REGISTRY_FILE = BASE_DIR / "models_registry.json"

# По умолчанию раз в день (86400 сек). Для редких проверок можно поставить 172800 (2 дня),
# для короткого теста — 60 (1 минута).
DEFAULT_INTERVAL_SECONDS = 86400

DEFAULT_REGISTRY = {
    "openrouter": {
        "role": "main",
        "enabled": True,
        "mode": "auto",
        "model": "meta-llama/llama-3.3-70b-instruct",
        "fallback": "meta-llama/llama-3.3-70b-instruct",
    },
    "groq": {
        "role": "secondary",
        "enabled": True,
        "mode": "auto",
        "model": "llama-3.3-70b-versatile",
        "fallback": "llama-3.3-70b-versatile",
    },
    "gemini": {
        "role": "secondary",
        "enabled": True,
        "mode": "auto",
        "model": "gemini-2.0-flash",
        "fallback": "gemini-2.0-flash",
    },
    "deepseek": {
        "role": "secondary",
        "enabled": True,
        "mode": "auto",
        "model": "deepseek-chat",
        "fallback": "deepseek-chat",
    },
}


def load_registry() -> dict:
    if not REGISTRY_FILE.exists():
        save_registry(DEFAULT_REGISTRY)
        return json.loads(json.dumps(DEFAULT_REGISTRY))
    try:
        data = json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))
        for k, v in DEFAULT_REGISTRY.items():
            if k not in data:
                data[k] = dict(v)
            else:
                for sub_k, sub_v in v.items():
                    data[k].setdefault(sub_k, sub_v)
        return data
    except Exception:
        return json.loads(json.dumps(DEFAULT_REGISTRY))


def save_registry(data: dict) -> None:
    REGISTRY_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_cache() -> dict:
    if not CACHE_FILE.exists():
        return {"updated_at": 0, "discovered": {}}
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"updated_at": 0, "discovered": {}}


def save_cache(discovered: dict) -> None:
    CACHE_FILE.write_text(
        json.dumps(
            {"updated_at": time.time(), "discovered": discovered},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def needs_refresh(interval_seconds: int = DEFAULT_INTERVAL_SECONDS) -> bool:
    cache = load_cache()
    return (time.time() - float(cache.get("updated_at", 0))) > interval_seconds


def _fetch_gemini_models() -> list[str]:
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        return []
    r = requests.get(
        "https://generativelanguage.googleapis.com/v1beta/models",
        params={"key": key},
        timeout=12,
    )
    r.raise_for_status()
    out = []
    for m in r.json().get("models", []):
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" in methods:
            out.append(m.get("name", "").split("/")[-1])
    return sorted(set(filter(None, out)), reverse=True)


def _fetch_groq_models() -> list[str]:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        return []
    r = requests.get(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {key}"},
        timeout=12,
    )
    r.raise_for_status()
    ids = [m.get("id", "") for m in r.json().get("data", [])]
    return sorted(set(filter(None, ids)))


def _fetch_openrouter_models() -> list[str]:
    r = requests.get("https://openrouter.ai/api/v1/models", timeout=15)
    r.raise_for_status()
    ids = [m.get("id", "") for m in r.json().get("data", [])]
    return sorted(set(filter(None, ids)))


def _pick_best_model(
    provider: str, available: list[str], current: str, fallback: str
) -> str:
    if not available:
        return current or fallback
    if current in available:
        return current
    if provider == "gemini":
        flash = [m for m in available if "flash" in m.lower()]
        return flash[0] if flash else available[0]
    if provider == "groq":
        llama33 = [m for m in available if "3.3" in m.lower()]
        return llama33[0] if llama33 else available[0]
    if provider == "openrouter":
        llama = [m for m in available if "llama-3.3" in m.lower()]
        return llama[0] if llama else available[0]
    return fallback


def refresh_models(
    force: bool = False, interval_seconds: int = DEFAULT_INTERVAL_SECONDS
) -> dict:
    if not force and not needs_refresh(interval_seconds):
        return load_registry()

    registry = load_registry()
    cache = load_cache()
    discovered = dict(cache.get("discovered", {}))

    fetchers = {
        "gemini": _fetch_gemini_models,
        "groq": _fetch_groq_models,
        "openrouter": _fetch_openrouter_models,
    }

    for provider, cfg in registry.items():
        if not cfg.get("enabled", True):
            continue
        if cfg.get("mode", "auto") != "auto":
            continue
        fetcher = fetchers.get(provider)
        if not fetcher:
            continue
        try:
            models = fetcher()
            if models:
                discovered[provider] = models
                cfg["model"] = _pick_best_model(
                    provider,
                    models,
                    cfg.get("model", ""),
                    cfg.get("fallback", cfg.get("model", "")),
                )
        except Exception:
            cfg["model"] = cfg.get("model") or cfg.get("fallback")

    save_cache(discovered)
    save_registry(registry)
    return registry


def start_background_refresh(
    interval_seconds: int = DEFAULT_INTERVAL_SECONDS,
) -> threading.Thread:
    def _worker():
        while True:
            try:
                refresh_models(force=False, interval_seconds=interval_seconds)
            except Exception:
                pass
            time.sleep(interval_seconds)

    t = threading.Thread(target=_worker, daemon=True, name="model-updater")
    t.start()
    return t
