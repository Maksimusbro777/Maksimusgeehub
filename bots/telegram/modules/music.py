import requests
import urllib.parse

def search_spotify_link(query):
    """Ищет трек через открытый поиск (имитация, т.к. Spotify API требует ключей)"""
    # Используем iTunes Search API (бесплатный, без ключей) для получения трека
    try:
        url = f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=music&limit=1"
        r = requests.get(url, timeout=10)
        data = r.json()
        if data['resultCount'] > 0:
            track = data['results'][0]
            return {
                "name": track['trackName'],
                "artist": track['artistName'],
                "url": track['trackViewUrl']
            }
        return None
    except Exception as e:
        print(f"Ошибка iTunes: {e}")
        return None

def get_all_platform_links(query):
    """Получает ссылки на все платформы через Odesli (Songlink)"""
    track = search_spotify_link(query)
    if not track:
        return "❌ Трек не найден. Попробуй написать точнее: «Исполнитель - Название»."

    try:
        # Запрос к Odesli API
        api_url = f"https://api.song.link/v1-alpha.1/links?url={urllib.parse.quote(track['url'])}"
        r = requests.get(api_url, timeout=15)
        
        if r.status_code != 200:
            return f"🔍 Трек найден: **{track['artist']} — {track['name']}**\n\nНо Odesli не смог получить ссылки на другие платформы."
            
        data = r.json()
        links = data.get('linksByPlatform', {})
        
        result = f"🎵 **{track['artist']} — {track['name']}**\n\n"
        
        # Список платформ, которые нам интересны
        platforms = {
            "spotify": "🟢 Spotify",
            "yandex": "🟡 Яндекс.Музыка",
            "soundcloud": "🟠 SoundCloud",
            "vk": "🔵 ВК Музыка",
            "appleMusic": "🍎 Apple Music",
            "youtube": "🔴 YouTube Music"
        }
        
        for key, name in platforms.items():
            if key in links:
                link = links[key].get('url')
                if link:
                    result += f"• [{name}]({link})\n"
        
        # Если ни одна не нашлась
        if len(result) < 50:
            result += "Ссылки не найдены, но трек существует."
            
        return result
        
    except Exception as e:
        return f"⚠️ Ошибка получения ссылок: {e}"
