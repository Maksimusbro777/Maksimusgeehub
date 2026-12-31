"""Новости из многих RSS-источников (РФ, мир, технологии) — только stdlib."""
import re
import xml.etree.ElementTree as ET

import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

FEEDS = {
    "ru": {
        "ТАСС": "https://tass.ru/rss/v2.xml",
        "РИА Новости": "https://ria.ru/export/rss2/archive/index.xml",
        "РБК": "https://rssexport.rbc.ru/rbcnews/news/30/full.rss",
        "Коммерсантъ": "https://www.kommersant.ru/RSS/main.xml",
        "Lenta.ru": "https://lenta.ru/rss",
        "Meduza": "https://meduza.io/rss/all",
        "Новая газета Европа": "https://novayagazeta.eu/feed/rss",
        "Важные истории": "https://storage.googleapis.com/istories-rss/index.xml",
        "Проект": "https://www.proekt.media/rss/",
        "Медиазона": "https://zona.media/rss",
    },
    "world": {
        "BBC World": "https://feeds.bbci.co.uk/news/world/rss.xml",
        "BBC Russian": "https://feeds.bbci.co.uk/russian/rss.xml",
        "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
        "The Guardian": "https://www.theguardian.com/world/rss",
        "DW": "https://rss.dw.com/rdf/rss-en-all",
        "France 24": "https://www.france24.com/en/rss",
        "Euronews": "https://www.euronews.com/rss?level=theme&name=news",
    },
    "tech": {
        "Hacker News": "https://news.ycombinator.com/rss",
        "The Verge": "https://www.theverge.com/rss/index.xml",
        "Ars Technica": "https://feeds.arstechnica.com/arstechnica/technology-lab",
        "BBC Technology": "https://feeds.bbci.co.uk/news/technology/rss.xml",
        "Google News IT": "https://news.google.com/rss/search?q=technology&hl=en-US&gl=US&ceid=US:en",
    },
}

ATOM = "{http://www.w3.org/2005/Atom}"


def _clean(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def _fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=12)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    items = []
    # RSS: channel/item ; Atom: entry
    for item in root.iter("item"):
        title = _clean(item.findtext("title"))
        link = _clean(item.findtext("link"))
        if title:
            items.append((title, link))
    if not items:
        for entry in root.iter(f"{ATOM}entry"):
            title = _clean(entry.findtext(f"{ATOM}title"))
            link = ""
            for l in entry.iter(f"{ATOM}link"):
                if l.get("href"):
                    link = l.get("href")
                    break
            if title:
                items.append((title, link))
    return items[:3]


def get_news(category="ru", per_source=1):
    feeds = FEEDS.get(category, FEEDS["ru"])
    lines, ok, failed = [], 0, []
    for name, url in feeds.items():
        try:
            entries = _fetch(url)
            if not entries:
                failed.append(name)
                continue
            ok += 1
            for title, link in entries[:per_source]:
                import html as _html

                t = _html.escape(title)
                if link:
                    lines.append(f'• <a href="{_html.escape(link, quote=True)}">{t}</a>')
                else:
                    lines.append(f"• {t}")
        except Exception as e:
            print(f"[news:{name}] {e}")
            failed.append(name)
    if not lines:
        return "⚠️ Новости сейчас недоступны (нужен интернет/VPN). Попробуй ещё раз."
    text = "📰 <b>Новости</b> · источников: " + str(ok) + "\n\n" + "\n".join(lines)
    if failed:
        text += "\n\n<i>Не ответили: " + ", ".join(failed[:6]) + "</i>"
    return text


CATEGORIES = {"ru": "🇷🇺 Россия и независимые", "world": "🌍 Мир", "tech": "💻 Технологии"}
