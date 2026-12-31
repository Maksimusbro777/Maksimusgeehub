import logging
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger("GeekHub.WebSearch")
HEADERS = {"User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

def _ddg_html(query: str, max_results: int):
    r = requests.post("https://html.duckduckgo.com/html/", data={"q": query}, headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for a in soup.select("a.result__a")[:max_results]:
        href = a.get("href", "")
        title = a.get_text(strip=True)
        if href and title:
            out.append({"title": title, "href": href, "body": ""})
    return out

def _bing(query: str, max_results: int):
    r = requests.get("https://www.bing.com/search", params={"q": query, "setlang": "ru"}, headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for li in soup.select("li.b_algo")[:max_results]:
        a = li.find("a", href=True)
        if not a:
            continue
        href = a["href"]
        title = a.get_text(strip=True)
        snippet = li.find("p")
        body = snippet.get_text(strip=True) if snippet else ""
        if href and title:
            out.append({"title": title, "href": href, "body": body})
    return out

def _searx_json(query: str, max_results: int):
    instances = ["https://searx.tiekoetter.com", "https://searxng.site", "https://priv.au"]
    for base in instances:
        try:
            r = requests.get(f"{base}/search", params={"q": query, "format": "json"}, headers=HEADERS, timeout=10)
            if "json" not in (r.headers.get("content-type") or "").lower():
                continue
            data = r.json().get("results", [])
            if data:
                return [{"title": x.get("title", ""), "href": x.get("url", ""), "body": x.get("content", "")} for x in data[:max_results]]
        except Exception as e:
            logger.warning(f"SearX {base} failed: {e}")
    return []

def web_search(query: str, max_results: int = 5) -> str:
    sources = [
        ("DuckDuckGo", _ddg_html),
        ("Bing", _bing),
        ("SearXNG", _searx_json),
    ]
    for name, fn in sources:
        try:
            results = fn(query, max_results)
            if results:
                lines = [f"Источник: {name}"]
                for r in results:
                    title = (r.get("title") or "").strip()
                    href = (r.get("href") or "").strip()
                    body = (r.get("body") or "").strip()
                    lines.append(f"- {title}\n  {href}" + (f"\n  {body}" if body else ""))
                return "\n".join(lines)
        except Exception as e:
            logger.warning(f"{name} failed: {e}")
            continue

    import urllib.parse
    enc = urllib.parse.quote_plus(query)
    return (
        "Поиск не дал результатов. Попробуй вручную: "
        f"https://yandex.ru/search/?text={enc} или https://www.google.com/search?q={enc}"
    )
