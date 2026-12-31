from modules import search
from core import router

def check_app_update(app_name):
    try:
        query = f"{app_name} последняя версия скачать 2026"
        web_data = search.get_realtime_info(query)
        
        prompt = f"""Ты помощник по поиску обновлений. 
Вот данные из интернета по запросу "{app_name}":
{web_data}

Твоя задача:
1. Найди самую последнюю версию этого приложения (номер версии и дату).
2. Найди прямую ссылку на скачивание (например, с GitHub или 4PDA).
3. Выведи ответ кратко: Версия, Дата, Ссылка.
4. Если данных о новой версии нет, напиши "Не удалось найти информацию о новой версии".
"""
        reply, model = router.route_request("admin", prompt, mode="chat")
        return reply
    except Exception as e:
        return f"Ошибка при проверке обновлений: {e}"
