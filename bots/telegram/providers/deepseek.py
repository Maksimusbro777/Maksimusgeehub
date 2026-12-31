import requests
import config

def ask(text):
    try:
        r = requests.post("https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {config.DEEPSEEK_API_KEY}"},
            json={"model": "deepseek-chat", "messages": [{"role": "user", "content": text}]}, timeout=30)
        if r.status_code != 200: return None, f"DeepSeek HTTP {r.status_code}"
        return r.json()["choices"][0]["message"]["content"], None
    except Exception as e: return None, str(e)
