import requests
def get_weather(city):
    try:
        r = requests.get(f"https://wttr.in/{city}?format=3", timeout=10)
        return r.text if r.status_code == 200 else "Город не найден."
    except: return "Ошибка сети."

def get_currency():
    try:
        r = requests.get("https://www.cbr-xml-daily.ru/daily_json.js", timeout=10).json()
        return f"💵 Доллар: {r['Valute']['USD']['Value']:.2f}₽\n💶 Евро: {r['Valute']['EUR']['Value']:.2f}₽"
    except: return "Ошибка получения курса."
