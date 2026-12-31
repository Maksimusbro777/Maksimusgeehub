import requests
import config


def ask_ai(prompt: str, system: str = "Ты полезный и весёлый ассистент.", history: list | None = None) -> tuple[str, str]:
    messages = [{"role": "system", "content": system}]
    if history:
        messages.extend(history[-10:])
    messages.append({"role": "user", "content": prompt})

    providers = [
        ("Groq", "https://api.groq.com/openai/v1/chat/completions", getattr(config, "GROQ_API_KEY", ""), "llama-3.3-70b-versatile"),
        ("OpenRouter", "https://openrouter.ai/api/v1/chat/completions", getattr(config, "OPENROUTER_API_KEY", ""), "google/gemini-2.0-flash-001"),
        ("DeepSeek", "https://api.deepseek.com/chat/completions", getattr(config, "DEEPSEEK_API_KEY", ""), "deepseek-chat"),
    ]

    errors = []

    for name, url, key, model in providers:
        if not key:
            continue
        try:
            r = requests.post(
                url,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": model, "messages": messages, "temperature": 0.8},
                timeout=20,
            )
            if r.status_code == 200:
                text = r.json()["choices"][0]["message"]["content"].strip()
                return text, f"{name}:{model}"
            errors.append(f"{name} HTTP {r.status_code}")
        except Exception as e:
            errors.append(f"{name}: {e}")

    return f"⚠️ Все ИИ упали: {' | '.join(errors) or 'нет рабочих ключей'}", "None"
