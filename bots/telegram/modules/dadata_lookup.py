import requests
import config

def check_phone(phone):
    """Проверяет номер телефона: оператор, регион"""
    api_key = getattr(config, "DADATA_API_KEY", None)
    if not api_key:
        return "❌ API-ключ Дадаты не настроен (добавь DADATA_API_KEY в keys.env)"
    try:
        url = "https://cleaner.dadata.ru/api/v1/clean/phone"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Token {api_key}"
        }
        r = requests.post(url, json=[phone], headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()[0]
            return (
                f"📱 **Телефон:** {data.get('phone', 'N/A')}\n"
                f"📡 **Оператор:** {data.get('provider', 'N/A')}\n"
                f"🌍 **Регион:** {data.get('region', 'N/A')}\n"
                f"🏙 **Город:** {data.get('city', 'N/A')}"
            )
        return f"❌ Ошибка Дадаты: HTTP {r.status_code}"
    except Exception as e:
        return f"⚠️ Ошибка: {e}"

def check_inn(inn):
    """Ищет компанию по ИНН"""
    api_key = getattr(config, "DADATA_API_KEY", None)
    if not api_key:
        return "❌ API-ключ Дадаты не настроен"
    try:
        url = "https://suggestions.dadata.ru/suggestions/api/4_1/rs/findById/party"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Token {api_key}"
        }
        r = requests.post(url, json={"query": inn}, headers=headers, timeout=10)
        if r.status_code == 200:
            suggestions = r.json().get("suggestions", [])
            if not suggestions:
                return "❌ Компания с таким ИНН не найдена."
            data = suggestions[0]['data']
            return (
                f"🏢 **Компания:** {data.get('name', {}).get('full_with_opf', 'N/A')}\n"
                f"🆔 **ИНН:** {data.get('inn', 'N/A')}\n"
                f"📊 **Статус:** {data.get('state', {}).get('status', 'N/A')}\n"
                f"📅 **Дата регистрации:** {data.get('state', {}).get('registration_date', 'N/A')}"
            )
        return f"❌ Ошибка Дадаты: HTTP {r.status_code}"
    except Exception as e:
        return f"⚠️ Ошибка: {e}"
