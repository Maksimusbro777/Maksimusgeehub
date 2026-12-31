import os
import requests
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / "keys.env")

def get_vision_response(image_b64: str, prompt: str) -> tuple[str, str]:
    errors = []

    # 1) Gemini — актуальные модели с поддержкой изображений
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        for model in ["gemini-3-flash-preview", "gemini-3.1-pro-preview"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                res = requests.post(url, json={
                    "contents": [{
                        "parts": [
                            {"text": prompt},
                            {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}}
                        ]
                    }]
                }, timeout=40)
                if res.status_code == 200:
                    cand = res.json().get("candidates", [])
                    if cand:
                        parts = cand[0].get("content", {}).get("parts", [])
                        out = "".join(p.get("text", "") for p in parts).strip()
                        if out:
                            return out, f"Gemini Vision ({model})"
                else:
                    errors.append(f"Gemini {model}: HTTP {res.status_code} — {res.text[:120]}")
            except Exception as e:
                errors.append(f"Gemini {model}: {e}")

    # 2) OpenRouter — бесплатные vision-модели
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if key:
        for model in [
            "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
            "nvidia/nemotron-3.5-super-vl:free",
            "qwen/qwen2.5-vl-7b-instruct:free",
            "qwen/qwen2.5-vl-72b-instruct:free",
        ]:
            try:
                res = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}"},
                    json={
                        "model": model,
                        "messages": [{
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
                            ]
                        }]
                    },
                    timeout=40
                )
                if res.status_code == 200:
                    content = res.json()["choices"][0]["message"]["content"]
                    if content:
                        return content.strip(), f"OpenRouter Vision ({model})"
                else:
                    errors.append(f"OpenRouter {model}: HTTP {res.status_code} — {res.text[:120]}")
            except Exception as e:
                errors.append(f"OpenRouter {model}: {e}")

    return "⚠️ Не удалось распознать изображение. Детали: " + "; ".join(errors[:3]), "None"
