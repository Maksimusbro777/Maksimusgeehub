import requests
import config

def ask(text, history=None):
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}", "Content-Type": "application/json"}
        
        messages = [{"role": "system", "content": "Ты — полезный ассистент."}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": text})
        
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": messages
        }
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if r.status_code != 200: 
            return None, f"Groq HTTP {r.status_code}"
        return r.json()["choices"][0]["message"]["content"], None
    except Exception as e: 
        return None, str(e)
