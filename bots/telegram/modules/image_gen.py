import os
import time
import uuid
from urllib.parse import quote
import requests

IMG_TMP_DIR = "tts_temp"


def _download_from_url(url: str, out_path: str, timeout: int = 45):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 "
            "Chrome/120.0.0.0 Mobile Safari/537.36"
        )
    }
    r = requests.get(url, headers=headers, timeout=timeout)
    if r.status_code != 200 or not r.content:
        return None, r.status_code

    with open(out_path, "wb") as f:
        f.write(r.content)

    if os.path.getsize(out_path) < 512:
        try:
            os.remove(out_path)
        except Exception:
            pass
        return None, 502

    return out_path, None


def generate_image(prompt: str):
    clean = (prompt or "").strip()
    if not clean:
        return None, "Пустой запрос для генерации."

    os.makedirs(IMG_TMP_DIR, exist_ok=True)
    out_path = os.path.join(IMG_TMP_DIR, f"img_{uuid.uuid4().hex}.jpg")

    urls = [
        f"https://image.pollinations.ai/prompt/{quote(clean)}?nologo=true",
        f"https://pollinations.ai/p/{quote(clean)}?nologo=true",
    ]

    last_code = None
    try:
        for idx, url in enumerate(urls):
            for attempt in range(2):
                if attempt > 0 or idx > 0:
                    time.sleep(2)
                path, err_code = _download_from_url(url, out_path)
                if path:
                    return path, None
                last_code = err_code
                if err_code not in (502, 503, 504):
                    break

        if last_code == 503:
            return None, "Сервис генерации перегружен (HTTP 503). Попробуй ещё раз чуть позже."
        return None, f"Сервис генерации вернул статус {last_code}"
    except Exception as e:
        if os.path.exists(out_path):
            try:
                os.remove(out_path)
            except Exception:
                pass
        return None, str(e)
