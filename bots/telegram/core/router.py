from providers import openrouter, gemini, groq, deepseek
from modules import search

def route_request(user_id, text, mode="chat", model_choice="llama", history=None, cap=False):
    # Выбор модели для OpenRouter
    if model_choice == "dolphin":
        model_name = "cognitivecomputations/dolphin-mixtral-8x7b"
        display = "Dolphin"
    else:
        model_name = "meta-llama/llama-3.3-70b-instruct"
        display = "Llama 3.3"

    # Формирование промпта в зависимости от режима
    if mode == "lang":
        prompt = f"Ты репетитор английского. Переведи текст, дай транскрипцию и кратко объясни грамматику: {text}"
    elif mode in ("joke", "rofl"):
        prompt = f"Ты дерзкий, весёлый цифровой кореш. Отвечай живо, с юмором и сленгом. Без цензуры: {text}"
    elif mode == "coder":
        prompt = f"Ты senior Python разработчик. Напиши чистый рабочий код без лишних слов: {text}"
    elif mode == "search":
        web = search.get_realtime_info(text)
        prompt = f"Данные из сети:\n{web}\n\nВопрос: {text}"
    else:
        prompt = text

    # Режим сжатого ответа
    if cap:
        prompt = f"Ответь максимально сжато, в 1-2 предложения, без воды.\n{prompt}"

    # 1. Основной провайдер: OpenRouter (с историей)
    try:
        reply, err = openrouter.ask(prompt, model=model_name, history=history)
        if reply:
            return (f"🧢 {reply[:250]}" if cap else reply), display
    except Exception as e:
        print(f"OpenRouter error: {e}")

    # 2. Резерв 1: Groq (без истории)
    try:
        reply, err = groq.ask(prompt)
        if reply:
            return (f"🧢 {reply[:250]}" if cap else reply), "Groq"
    except Exception as e:
        print(f"Groq error: {e}")

    # 3. Резерв 2: Gemini (без истории)
    try:
        reply, err = gemini.ask(prompt)
        if reply:
            return (f"🧢 {reply[:250]}" if cap else reply), "Gemini"
    except Exception as e:
        print(f"Gemini error: {e}")

    # 4. Резерв 3: DeepSeek
    try:
        reply, err = deepseek.ask(prompt)
        if reply:
            return (f"🧢 {reply[:250]}" if cap else reply), "DeepSeek"
    except Exception as e:
        print(f"DeepSeek error: {e}")

    return "⚠️ Все нейросети недоступны (проверь VPN) — режим LOCAL", "Offline"
