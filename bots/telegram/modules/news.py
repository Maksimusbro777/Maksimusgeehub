import re
import requests
import feedparser

HEADERS = {"User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

FEEDS_RU = {
    "ТАСС": "https://tass.ru/rss/v2.xml",
    "РИА Новости": "https://ria.ru/export/rss2/archive/index.xml",
    "РБК": "https://rssexport.rbc.ru/rbcnews/news/30/full.rss",
    "Коммерсантъ": "https://www.kommersant.ru/RSS/main.xml",
    "Известия": "https://iz.ru/xml/rss/all.xml",
    "Lenta.ru": "https://lenta.ru/rss",
    "Ведомости": "https://www.vedomosti.ru/rss/news",
    "RT на русском": "https://russian.rt.com/rss",
    "Meduza": "https://meduza.io/rss/all",
    "Новая газета Европа": "https://novayagazeta.eu/feed/rss",
    "The Moscow Times": "https://www.themoscowtimes.com/rss/news",
    "The Insider": "https://theins.ru/rss",
    "Важные истории": "https://storage.googleapis.com/istories-rss/index.xml",
    "Вёрстка": "https://verstka.media/feed",
    "Агентство": "https://agentstvo.media/rss/",
    "Проект": "https://www.proekt.media/rss/",
    "Медиазона": "https://zona.media/rss",

    "Новая газета": "https://novayagazeta.ru/feed/rss",
    "Новая газета Европа": "https://novayagazeta.eu/feed/rss",
    "Новая газета Балтия": "https://novayagazeta.ee/feed/rss",
}

FEEDS_WORLD = {
    "BBC World": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "BBC Russian": "https://feeds.bbci.co.uk/russian/rss.xml",
    "CNN World": "http://rss.cnn.com/rss/edition_world.rss",
    "Reuters (via Google News)": "https://news.google.com/rss/search?q=site:reuters.com&hl=en-US&gl=US&ceid=US:en",
    "AP News": "https://apnews.com/index.rss",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "The Guardian World": "https://www.theguardian.com/world/rss",
    "NYT World": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
    "Washington Post World": "https://feeds.washingtonpost.com/rss/world",
    "DW (English)": "https://rss.dw.com/rdf/rss-en-all",
    "DW (Русский)": "https://rss.dw.com/rdf/rss-ru-all",
    "France 24": "https://www.france24.com/en/rss",
    "Euronews": "https://www.euronews.com/rss?level=theme&name=news",
    "Politico EU": "https://www.politico.eu/feed/",
    "NPR World": "https://feeds.npr.org/1004/rss.xml",
    "CNBC World": "https://www.cnbc.com/id/100727362/device/rss/rss.html",
    "Sky News World": "https://feeds.skynews.com/feeds/rss/world.xml",

    # Мировые СМИ (дополнение)
    "BBC News (World)": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "The Guardian (World)": "https://www.theguardian.com/world/rss",
    "Al Jazeera English": "https://www.aljazeera.com/xml/rss/all.xml",
    "The New York Times (World)": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
    "The Washington Post (World)": "https://feeds.washingtonpost.com/rss/world",
    "The Wall Street Journal (World)": "https://feeds.content.dowjones.io/public/rss/RSSWorldNews",
    "The Economist (World)": "https://www.economist.com/the-world-this-week/rss.xml",
    "Reuters (via Google News)": "https://news.google.com/rss/search?q=site:reuters.com&hl=en-US&gl=US&ceid=US:en",

    # Bloomberg
    "Bloomberg Markets": "https://feeds.bloomberg.com/markets/news.rss",
    "Bloomberg Technology": "https://feeds.bloomberg.com/technology/news.rss",
    "Bloomberg Politics": "https://feeds.bloomberg.com/politics/news.rss",
    "Bloomberg Economics": "https://feeds.bloomberg.com/economics/news.rss",
}

def _fetch(url: str):
    r = requests.get(url, headers=HEADERS, timeout=12)
    r.raise_for_status()
    return feedparser.parse(r.content)

def _collect(feeds: dict, limit: int = 1) -> tuple[list[str], list[str]]:
    lines, failed = [], []
    for name, url in feeds.items():
        try:
            feed = _fetch(url)
            entries = feed.entries[:limit]
            if not entries:
                failed.append(name)
                continue
            for e in entries:
                title = re.sub(r"<[^>]+>", "", e.get("title", "")).strip()
                link = e.get("link", "")
                if not title:
                    continue
                title = title.replace("[", "(").replace("]", ")")
                lines.append(f"**{name}**: [{title}]({link})" if link else f"**{name}**: {title}")
        except Exception as ex:
            print(f"news error {name}: {ex}")
            failed.append(name)
    return lines, failed

def _format(title: str, lines: list[str], failed: list[str]) -> str:
    if not lines:
        return "⚠️ Не удалось загрузить новости. Проверь VPN/интернет."
    text = f"📰 **{title}:**\n\n" + "\n".join(lines)
    if failed:
        text += "\n\n_Не ответили: " + ", ".join(failed) + "_"
    return text

def get_news_ru(limit: int = 1) -> str:
    lines, failed = _collect(FEEDS_RU, limit)
    return _format("Россия и независимые", lines, failed)

def get_news_world(limit: int = 1) -> str:
    lines, failed = _collect(FEEDS_WORLD, limit)
    return _format("Мировые СМИ", lines, failed)

def get_news(limit: int = 1) -> str:
    lines1, failed1 = _collect(FEEDS_RU, limit)
    lines2, failed2 = _collect(FEEDS_WORLD, limit)
    return _format("Все источники", lines1 + lines2, failed1 + failed2)
