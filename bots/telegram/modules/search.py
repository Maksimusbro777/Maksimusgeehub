from concurrent.futures import ThreadPoolExecutor
import re
import requests
from bs4 import BeautifulSoup


def _search_ddg(query: str, limit: int = 3) -> list[str]:
    out = []
    try:
        url = "https://html.duckduckgo.com/html/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36"
        }
        r = requests.post(url, data={"q": query}, headers=headers, timeout=6)
        soup = BeautifulSoup(r.text, "html.parser")
        for res in soup.select(".result")[:limit]:
            title_el = res.select_one(".result__title")
            snippet_el = res.select_one(".result__snippet")
            title = title_el.get_text(" ", strip=True) if title_el else ""
            body = snippet_el.get_text(" ", strip=True) if snippet_el else ""
            if title or body:
                out.append(f"[DDG] {title}: {body}")
    except Exception:
        pass
    return out


def _search_wiki(query: str, limit: int = 2) -> list[str]:
    out = []
    try:
        url = "https://ru.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "utf8": 1,
            "srlimit": limit,
        }
        headers = {"User-Agent": "GeekHubBot/1.0"}
        r = requests.get(url, params=params, headers=headers, timeout=5).json()
        for item in r.get("query", {}).get("search", []):
            title = item.get("title", "")
            snippet = re.sub(r"<[^>]+>", "", item.get("snippet", ""))
            out.append(f"[Wiki] {title}: {snippet}")
    except Exception:
        pass
    return out


def get_realtime_info(query: str) -> str:
    sources = [_search_ddg, _search_wiki]
    results = []

    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        futures = [pool.submit(fn, query) for fn in sources]
        for f in futures:
            results.extend(f.result())

    if not results:
        return "По всем источникам ничего не найдено."

    return "\n".join(results)[:2500]
