import concurrent.futures
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / "keys.env")

USER_PROMPT = "Напиши функцию на Python, которая считает факториал числа."

def ask_openrouter() -> str:
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key:
        return "❌ Архитектор: не задан OPENROUTER_API_KEY"
    try:
        res = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": "openrouter/free",  # Универсальный роутер, сам выберет доступную бесплатную модель
                "messages": [
                    {"role": "system", "content": "Ты архитектор. Опиши алгоритм словами."},
                    {"role": "user", "content": USER_PROMPT},
                ],
            },
            timeout=20,
        )
        if res.status_code == 200:
            content = res.json()["choices"][0]["message"]["content"]
            return "🤖 Архитектор (OpenRouter):\n" + content
        return f"❌ Архитектор {res.status_code}: {res.text[:100]}"
    except Exception as e:
        return f"❌ Архитектор (Сеть): {e}"

def ask_groq() -> str:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        return "❌ Кодер: не задан GROQ_API_KEY"
    try:
        res = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": "openai/gpt-oss-20b",  # Актуальная модель Groq
                "messages": [
                    {"role": "system", "content": "Ты программист. Напиши код на Python."},
                    {"role": "user", "content": USER_PROMPT},
                ],
            },
            timeout=20,
        )
        if res.status_code == 200:
            content = res.json()["choices"][0]["message"]["content"]
            return "🤖 Кодер (Groq):\n" + content
        return f"❌ Кодер {res.status_code}: {res.text[:100]}"
    except Exception as e:
        return f"❌ Кодер (Сеть): {e}"

def ask_gemini() -> str:
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        return "❌ Тестировщик: не задан GEMINI_API_KEY"
    try:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-3.8-flash:generateContent?key={key}"  # Актуальная модель Gemini
        )
        res = requests.post(
            url,
            json={
                "contents": [
                    {"parts": [{"text": "Ты тестировщик. Напиши 3 тест-кейса.\n\n" + USER_PROMPT}]}
                ]
            },
            timeout=20,
        )
        if res.status_code == 200:
            candidates = res.json().get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                text = "".join(p.get("text", "") for p in parts).strip()
                if text:
                    return "🤖 Тестировщик (Gemini):\n" + text
        return f"❌ Тестировщик {res.status_code}: {res.text[:100]}"
    except Exception as e:
        return f"❌ Тестировщик (Сеть): {e}"

def run_team() -> None:
    print(f"Отправляем задачу: {USER_PROMPT}\nЖдем ответы...\n")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(ask_openrouter),
            executor.submit(ask_groq),
            executor.submit(ask_gemini),
        ]
        for future in concurrent.futures.as_completed(futures):
            print(future.result())
            print("-" * 40)

if __name__ == "__main__":
    run_team()
