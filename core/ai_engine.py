import os
import requests

SYSTEM_PROMPT = "Ты — полезный ассистент GeekHub. Отвечай кратко и по делу."

def get_ai_response(text: str) -> tuple[str, str]:
    # 1. OpenRouter
    try:
        key = os.getenv("OPENROUTER_API_KEY", "")
        if key:
            res = requests.post("https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": "openrouter/free", 
                      "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": text}]}, timeout=20)
            if res.status_code == 200: 
                return res.json()["choices"][0]["message"]["content"], "OpenRouter"
    except Exception: pass

    # 2. Groq
    try:
        key = os.getenv("GROQ_API_KEY", "")
        if key:
            res = requests.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": "openai/gpt-oss-20b", 
                      "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": text}]}, timeout=20)
            if res.status_code == 200: 
                return res.json()["choices"][0]["message"]["content"], "Groq"
    except Exception: pass

    # 3. Gemini
    try:
        key = os.getenv("GEMINI_API_KEY", "")
        if key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
            res = requests.post(url, json={"contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{text}"}]}]}, timeout=20)
            if res.status_code == 200:
                candidates = res.json().get("candidates", [])
                if candidates:
                    return "".join(p.get("text", "") for p in candidates[0]["content"]["parts"]).strip(), "Gemini"
    except Exception: pass

    return "⚠️ Все нейросети недоступны. Проверь ключи или VPN.", "None"
