"""AI-провайдеры с автопередом: OpenRouter(:free) -> Groq -> Gemini -> DeepSeek -> Pollinations.

ask(text, system, prefer) -> (reply_text, provider_display, model_display) | (None, None, None)
Ключи подставляются из config (.env). Битый ключ = провайдер просто пропускается.
"""
import requests
import config

TIMEOUT = 45


def _openrouter(text, system):
    if not config.OPENROUTER_API_KEY:
        return None
    models = [  # сначала бесплатные модели OpenRouter
        "meta-llama/llama-3.3-70b-instruct:free",
        "deepseek/deepseek-chat-v3-0324:free",
        "google/gemini-2.0-flash-exp:free",
    ]
    msgs = ([{"role": "system", "content": system}] if system else []) + [
        {"role": "user", "content": text}
    ]
    for model in models:
        try:
            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://t.me/SenseiCode_bot",
                    "X-Title": "LangBot",
                },
                json={"model": model, "messages": msgs},
                timeout=TIMEOUT,
            )
            if r.status_code == 200:
                return (
                    r.json()["choices"][0]["message"]["content"],
                    "OpenRouter",
                    model.split("/")[-1],
                )
        except Exception as e:
            print(f"[openrouter:{model}] {e}")
    return None


def _groq(text, system):
    if not config.GROQ_API_KEY:
        return None
    msgs = ([{"role": "system", "content": system}] if system else []) + [
        {"role": "user", "content": text}
    ]
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {config.GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={"model": "llama-3.3-70b-versatile", "messages": msgs},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return (
                r.json()["choices"][0]["message"]["content"],
                "Groq",
                "llama-3.3-70b-versatile",
            )
        print(f"[groq] HTTP {r.status_code}")
    except Exception as e:
        print(f"[groq] {e}")
    return None


def _gemini(text, system):
    if not config.GEMINI_API_KEY:
        return None
    prompt = f"{system}\n\n{text}" if system else text
    for model in ("gemini-2.0-flash", "gemini-1.5-flash"):
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": config.GEMINI_API_KEY,
                         "Content-Type": "application/json"},
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=TIMEOUT,
            )
            if r.status_code == 200:
                parts = r.json()["candidates"][0]["content"]["parts"]
                reply = "".join(p.get("text", "") for p in parts).strip()
                if reply:
                    return reply, "Google Gemini", model
            print(f"[gemini:{model}] HTTP {r.status_code}")
        except Exception as e:
            print(f"[gemini:{model}] {e}")
    return None


def _deepseek(text, system):
    if not config.DEEPSEEK_API_KEY:
        return None
    msgs = ([{"role": "system", "content": system}] if system else []) + [
        {"role": "user", "content": text}
    ]
    try:
        r = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Authorization": f"Bearer {config.DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json={"model": "deepseek-chat", "messages": msgs},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return (
                r.json()["choices"][0]["message"]["content"],
                "DeepSeek",
                "deepseek-chat",
            )
        print(f"[deepseek] HTTP {r.status_code}")
    except Exception as e:
        print(f"[deepseek] {e}")
    return None


def _pollinations(text, system):
    """Бесплатный фолбэк без ключа: gen.pollinations.ai/text/{prompt} -> text.pollinations.ai/{prompt}."""
    import urllib.parse

    prompt = f"{system}\n\n{text}" if system else text
    prompt = prompt[:1500]
    urls = [
        "https://gen.pollinations.ai/text/" + urllib.parse.quote(prompt, safe=""),
        "https://text.pollinations.ai/" + urllib.parse.quote(prompt, safe=""),
    ]
    for url in urls:
        try:
            r = requests.get(url, params={"model": "openai"},
                             headers={"User-Agent": "Mozilla/5.0 (LangBot)"},
                             timeout=TIMEOUT, allow_redirects=False)
            body = (r.text or "").strip()
            # Реальный ответ — обычный текст; HTML-страницу (доку/редирект) отбраковываем
            if r.status_code == 200 and body and not body.startswith("<"):
                return body[:3500], "Pollinations (free)", "openai"
            print(f"[pollinations] HTTP {r.status_code} len={len(body)}")
        except Exception as e:
            print(f"[pollinations] {e}")
    return None


CHAIN = [_openrouter, _groq, _gemini, _deepseek, _pollinations]
BY_NAME = {
    "openrouter": _openrouter,
    "groq": _groq,
    "gemini": _gemini,
    "deepseek": _deepseek,
    "pollinations": _pollinations,
}


def ask(text, system=None, prefer=None):
    """Сначала выбранный пользователем провайдер, потом вся цепочка."""
    order = []
    if prefer and prefer in BY_NAME:
        order.append(BY_NAME[prefer])
    order.extend(p for p in CHAIN if p not in order)
    for fn in order:
        res = fn(text, system)
        if res and res[0]:
            return res
    return None, None, None


def footer(provider, model):
    if provider:
        return f"\n\n🤖 {model} · {provider}"
    return "\n\n🤖 офлайн-режим · AI недоступен"
