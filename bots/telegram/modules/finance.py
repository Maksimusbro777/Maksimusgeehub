import requests

def get_currency():
    try:
        r = requests.get("https://www.cbr-xml-daily.ru/daily_json.js", timeout=15)
        data = r.json()
        usd = data["Valute"]["USD"]["Value"]
        eur = data["Valute"]["EUR"]["Value"]
        cny = data["Valute"]["CNY"]["Value"]
        return (
            f"Курсы ЦБ РФ:\n"
            f"USD: {usd:.2f} RUB\n"
            f"EUR: {eur:.2f} RUB\n"
            f"CNY: {cny:.2f} RUB"
        )
    except Exception as e:
        return f"Ошибка валют: {e}"

def get_crypto():
    try:
        r = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={"ids": "bitcoin,ethereum,toncoin", "vs_currencies": "usd,rub"},
            timeout=15,
        )
        d = r.json()
        return (
            f"Крипта:\n"
            f"BTC: ${d['bitcoin']['usd']} / {d['bitcoin']['rub']} RUB\n"
            f"ETH: ${d['ethereum']['usd']} / {d['ethereum']['rub']} RUB\n"
            f"TON: ${d['toncoin']['usd']} / {d['toncoin']['rub']} RUB"
        )
    except Exception as e:
        return f"Ошибка крипты: {e}"
