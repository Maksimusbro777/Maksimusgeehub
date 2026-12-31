import os, requests

def check_gemini():
    k = os.getenv("GEMINI_API_KEY", "")
    if not k: return "GEMINI: нет ключа"
    r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={k}", timeout=10)
    r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    return f"GEMINI ({len(names)}): " + ", ".join(names[:5])

def check_groq():
    k = os.getenv("GROQ_API_KEY", "")
    if not k: return "GROQ: нет ключа"
    r = requests.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {k}"}, timeout=10)
    r.raise_for_status()
    ids = [m["id"] for m in r.json().get("data", [])]
    return f"GROQ ({len(ids)}): " + ", ".join(ids[:5])

for fn in (check_gemini, check_groq):
    try:
        print(fn())
    except Exception as e:
        print(f"{fn.__name__} ошибка: {e}")
