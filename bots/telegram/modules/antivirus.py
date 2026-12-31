import os
import hashlib
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / "keys.env")

VT_KEY = os.getenv("VT_API_KEY", "").strip()
VT_BASE = "https://www.virustotal.com/api/v3"
HEADERS = {"x-apikey": VT_KEY}

_last_call = 0.0

def _rate_limit():
    global _last_call
    now = time.time()
    if now - _last_call < 15:  # 4 запроса/мин
        time.sleep(15 - (now - _last_call))
    _last_call = time.time()

def _summarize(data: dict) -> str:
    stats = data.get("last_analysis_stats", {})
    malicious = stats.get("malicious", 0)
    suspicious = stats.get("suspicious", 0)
    undetected = stats.get("undetected", 0)
    harmless = stats.get("harmless", 0)
    total = malicious + suspicious + undetected + harmless
    name = data.get("meaningful_name") or data.get("name") or "файл"
    verdict = "✅ Чисто" if malicious == 0 and suspicious == 0 else "🚨 Подозрительно"
    return (
        f"{verdict}\n"
        f"Файл: {name}\n"
        f"Детектов: {malicious} вредоносных, {suspicious} подозрительных из {total}\n"
        f"Без детекта: {undetected}, чистых: {harmless}"
    )

def check_hash(sha256: str) -> tuple[str, bool]:
    _rate_limit()
    r = requests.get(f"{VT_BASE}/files/{sha256}", headers=HEADERS, timeout=20)
    if r.status_code == 200:
        return _summarize(r.json().get("data", {}).get("attributes", {})), True
    if r.status_code == 404:
        return "Файл не найден в базе VirusTotal.", False
    if r.status_code == 429:
        return "⚠️ Лимит VirusTotal (429). Попробуй позже.", True
    return f"⚠️ Ошибка VirusTotal: HTTP {r.status_code}", True

def upload_file(path: Path) -> str:
    _rate_limit()
    with open(path, "rb") as f:
        r = requests.post(
            f"{VT_BASE}/files",
            headers=HEADERS,
            files={"file": (path.name, f)},
            timeout=120
        )
    if r.status_code == 200:
        analysis_id = r.json().get("data", {}).get("id")
        return f"📤 Файл загружен. Analysis ID: {analysis_id}\nПроверь позже по хешу или подожди отчёт."
    if r.status_code == 429:
        return "⚠️ Лимит VirusTotal (429). Попробуй позже."
    return f"⚠️ Ошибка загрузки: HTTP {r.status_code} — {r.text[:150]}"

def scan_apk(path: Path) -> str:
    if not VT_KEY:
        return "⚠️ VT_API_KEY не задан в keys.env."
    sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    result, done = check_hash(sha256)
    if done:
        return result
    # если по хешу не нашли — загружаем
    return upload_file(path)
