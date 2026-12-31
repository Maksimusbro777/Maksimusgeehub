import os
import json
import logging
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("GeekHub.AI")

BASE_DIR = Path(__file__).resolve().parent.parent
ROLES_FILE = BASE_DIR / "roles.json"

DEFAULT_ROLES = {
    "default": "Ты — универсальный ассистент GeekHub. Отвечай чётко и по делу.",
    "tech": "Ты — технический специалист. Давай конкретные решения и рабочий код.",
    "humanitarian": "Ты — ассистент для гуманитарных задач. Пиши структурированно.",
    "letters": "Ты — «Умный секретарь». Разбери письмо и предложи ответ.",
}

def _build_retry_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(total=3, connect=3, read=2, backoff_factor=0.8, status_forcelist=(429, 500, 502, 503, 504), allowed_methods=frozenset(["GET", "POST"]), raise_on_status=False)
    adapter = HTTPAdapter(max_retries=retry, pool_connections=10, pool_maxsize=10)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

HTTP = _build_retry_session()

def load_roles() -> dict:
    roles = dict(DEFAULT_ROLES)
    if ROLES_FILE.exists():
        try:
            data = json.loads(ROLES_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for k, v in data.items():
                    if isinstance(k, str) and isinstance(v, str) and v.strip():
                        roles[k] = v.strip()
        except Exception: pass
    return roles

def get_system_prompt(role: str = "default", custom_prompt: str | None = None) -> str:
    if custom_prompt and custom_prompt.strip(): return custom_prompt.strip()
    roles = load_roles()
    return roles.get(role, roles["default"])

def get_ai_response(text: str, role: str = "default", system_prompt: str | None = None, history: list = None) -> tuple[str, str]:
    prompt = get_system_prompt(role=role, custom_prompt=system_prompt)
    
    # Собираем сообщения с учетом истории
    messages = [{"role": "system", "content": prompt}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": text})

    # 1. OpenRouter
    try:
        key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if key:
            res = HTTP.post("https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": "openrouter/free", "messages": messages},
                timeout=(10, 25))
            if res.status_code == 200:
                content = res.json()["choices"][0]["message"]["content"]
                if content: return content.strip(), "OpenRouter"
    except Exception as e: logger.debug(f"OpenRouter: {e}")

    # 2. Groq
    try:
        key = os.getenv("GROQ_API_KEY", "").strip()
        if key:
            res = HTTP.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": "openai/gpt-oss-20b", "messages": messages},
                timeout=(10, 25))
            if res.status_code == 200:
                content = res.json()["choices"][0]["message"]["content"]
                if content: return content.strip(), "Groq"
    except Exception as e: logger.debug(f"Groq: {e}")

    # 3. Gemini (для него склеиваем историю в один текст, так как у него другой формат)
    try:
        key = os.getenv("GEMINI_API_KEY", "").strip()
        if key:
            # Формируем единый текст для Gemini, чтобы сохранить контекст
            full_prompt = prompt + "\n\n"
            if history:
                for h in history:
                    full_prompt += f"{'Пользователь' if h['role']=='user' else 'Бот'}: {h['content']}\n"
            full_prompt += f"Пользователь: {text}"

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
            res = HTTP.post(url, json={"contents": [{"parts": [{"text": full_prompt}]}]}, timeout=(10, 25))
            if res.status_code == 200:
                candidates = res.json().get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    out = "".join(p.get("text", "") for p in parts).strip()
                    if out: return out, "Gemini"
    except Exception as e: logger.debug(f"Gemini: {e}")

    return "⚠️ Все нейросети недоступны. Проверь ключи или VPN.", "None"
