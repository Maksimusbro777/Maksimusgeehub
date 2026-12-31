from datetime import datetime
import requests
from bs4 import BeautifulSoup

PRESET_QUERIES = {
    "yandex": "промокоды Яндекс Плюс подписка",
    "steam": "промокоды пополнение Steam скидки купоны",
    "epic": "Epic Games купоны раздачи промокоды",
    "epic games": "Epic Games купоны раздачи промокоды",
    "vkusno": "промокоды Вкусно и точка акции меню",
    "rostics": "промокоды Rostic's купоны",
    "bk": "промокоды Бургер Кинг купоны",
    "yobidoyobi": "промокоды Ёбидоёби скидки",
    "pyaterochka": "промокоды Пятёрочка доставка",
    "magnit": "промокоды Магнит доставка",
    "dixy": "промокоды Дикси доставка",
    "auchan": "промокоды Ашан доставка",
    "chizhik": "промокоды Чижик акции",
    "kb": "промокоды Красное и Белое скидки",
}


def fetch_promo_snippets(service: str, limit: int = 5) -> str:
    clean = service.strip()
    key = clean.lower()
    base_query = PRESET_QUERIES.get(key, f"промокоды {clean} скидки акции")
    now = datetime.now()
    query = f"{base_query} {now.month:02d}.{now.year} рабочие"

    url = "https://html.duckduckgo.com/html/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36"
    }

    try:
        r = requests.post(url, data={"q": query}, headers=headers, timeout=7)
        soup = BeautifulSoup(r.text, "html.parser")
        items = []
        for res in soup.select(".result")[:limit]:
            title_el = res.select_one(".result__title")
            snippet_el = res.select_one(".result__snippet")
            title = title_el.get_text(" ", strip=True) if title_el else ""
            body = snippet_el.get_text(" ", strip=True) if snippet_el else ""
            if title or body:
                items.append(f"- {title}: {body}")

        if not items:
            return f"Свежих промокодов для «{clean}» не нашлось."
        return "\n".join(items)[:2500]
    except Exception as e:
        return f"Ошибка поиска промокодов: {e}"
