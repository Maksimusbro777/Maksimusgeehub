import feedparser
import re

def get_alerts():
    sources = {
        # --- МОСКВА (Круглый год) ---
        "Москва (ЧП)": "https://rsshub.app/telegram/channel/chp_moscow",
        "Москва (Оперативно)": "https://rsshub.app/telegram/channel/moscowach",
        
        # --- ЮГ РОССИИ (Краснодарский край, Сочи) ---
        "Краснодар (Новости)": "https://rsshub.app/telegram/channel/krasnodar_news",
        "Сочи (ЧП)": "https://rsshub.app/telegram/channel/chp_sochi",
        "Кубань (Экстренно)": "https://rsshub.app/telegram/channel/chp_kuban",
        
        # --- ОБЩЕЕ ---
        "МЧС (Россия)": "https://rsshub.app/telegram/channel/mchs_official"
    }
    
    results = []
    
    for name, url in sources.items():
        try:
            feed = feedparser.parse(url)
            if feed.entries:
                # Берем 1 самую свежую запись из каждого источника, чтобы не спамить
                entry = feed.entries[0]
                clean_text = re.sub('<[^<]+?>', '', entry.get('summary', 'Нет текста'))
                text = f"🚨 **{name}**\n{entry.title}\n\n{clean_text[:200]}...\n[Источник]({entry.link})"
                results.append(text)
        except Exception as e:
            print(f"Ошибка в {name}: {e}")
            continue
            
    if not results:
        return "⚠️ Нет свежих данных. Проверь VPN или попробуй позже."
        
    return "\n\n──────────────\n\n".join(results)
