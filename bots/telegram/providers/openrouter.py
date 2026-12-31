import requests
import config


def ask(text: str, model: str = "meta-llama/llama-3.3-70b-instruct", history: list | None = None):
    messages = list(history) if history else []
    messages.append({"role": "user", "content": text})
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
                "HTTP-Referer": "https://t.me/MaksimusBot",
                "X-Title": "MaksimusAI",
            },
            json={
                "model": model,
                "messages": messages,
            },
            timeout=60,
        )

        if r.status_code == 401:
            return None, "Неверный ключ OpenRouter"
        if r.status_code == 402:
            return None, "Нет средств на балансе"
        if r.status_code == 429:
            return None, "Лимит OpenRouter исчерпан (подожди немного)"
        if r.status_code != 200:
            return None, f"OpenRouter HTTP {r.status_code}: {r.text}"

        return r.json()["choices"][0]["message"]["content"], None
    except Exception as e:
        return None, str(e)
