import requests
from modules import search

# Бесплатный список популярных одноразовых почт
TEMP_MAIL_DOMAINS = [
    "mailinator.com", "yopmail.com", "10minutemail.com", 
    "guerrillamail.com", "tempmail.com", "dropmail.me",
    "crazymailing.com", "sharklasers.com", "getnada.com",
    "temp-mail.org", "dispostable.com", "fakeinbox.com"
]

def check_email(email):
    """Проверяет, является ли почта одноразовой"""
    try:
        domain = email.split("@")[-1].lower()
        if domain in TEMP_MAIL_DOMAINS:
            return f"⚠️ **Внимание!** Домен `{domain}` — это сервис одноразовой почты. Скорее всего, аккаунт создан для спама или обхода регистрации."
        else:
            return f"✅ Домен `{domain}` выглядит как обычная (не временная) почта."
    except:
        return "Ошибка: неверный формат почты."

def check_leaks_free(email):
    """Бесплатная проверка утечек через поиск в интернете (DuckDuckGo)"""
    try:
        # Формируем поисковый запрос, чтобы найти упоминания в слитых базах
        query = f'"{email}" (leak OR database OR dump OR pastebin OR hacked)'
        web_results = search.get_realtime_info(query)
        
        if "Ничего не найдено" in web_results or not web_results:
            return "✅ **Утечек не найдено.** (Поиск по открытым базам и форумам не дал результатов)."
        else:
            return f"🚨 **Внимание! Найдены возможные упоминания в сети:**\n\n{web_results[:500]}...\n\n⚠️ *Проверь ссылки вручную. Если это слитая база — смени пароли.*"
    except Exception as e:
        return f"Ошибка поиска: {e}"
