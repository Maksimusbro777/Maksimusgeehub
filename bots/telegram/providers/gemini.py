import os
import requests
import config


def _get_api_key() -> str:
    return getattr(config, "GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")


def get_latest_gemini_model() -> str:
    api_key = _get_api_key()
    if not api_key:
        return "gemini-2.0-flash"
    try:
        r = requests.get(
            "https://generativelanguage.googleapis.com/v1beta/models",
            params={"key": api_key},
            timeout=15,
        )
        r.raise_for_status()
        models = [m.get("name", "") for m in r.json().get("models", [])]
        flash_models = sorted(
            [m.split("/")[-1] for m in models if "flash" in m.lower()],
            reverse=True,
        )
        if flash_models:
            return flash_models[0]
    except Exception:
        pass
    return "gemini-2.0-flash"


def ask(text: str, model: str | None = None) -> str:
    api_key = _get_api_key()
    if not api_key:
        return "Ошибка: не задан GEMINI_API_KEY."

    target_model = model or get_latest_gemini_model()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent"

    try:
        r = requests.post(
            url,
            params={"key": api_key},
            json={
                "contents": [
                    {"parts": [{"text": text}]}
                ]
            },
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
        candidates = data.get("candidates", [])
        if not candidates:
            return "Пустой ответ от Gemini."
        parts = candidates[0].get("content", {}).get("parts", [])
        reply = "".join(p.get("text", "") for p in parts).strip()
        return reply or "Ответ без текста."
    except Exception as e:
        return f"Ошибка запроса к Gemini: {e}"
