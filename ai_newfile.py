import telebot
from telebot import types
import requests
import edge_tts
import asyncio
import uuid
import os

# =====================================================================
# 1. НАСТРОЙКИ (ВСТАВЬ СЮДА ВСЕ СВОИ КЛЮЧИ!)
# =====================================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MY_ID = int(os.getenv("MY_ID", "0"))

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Создаем папку для временных аудиофайлов
TTS_TMP_DIR = "tts_temp"
os.makedirs(TTS_TMP_DIR, exist_ok=True)

# =====================================================================
# 2. ОЗВУЧКА (EDGE TTS)
# =====================================================================
async def _synth_edge(text, voice, rate, path):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(path)

def synthesize(text: str, voice: str = "ru-RU-DmitryNeural", rate: str = "+0%") -> str:
    """Возвращает путь к mp3-файлу с озвучкой."""
    path = os.path.join(TTS_TMP_DIR, f"tts_{uuid.uuid4().hex}.mp3")
    asyncio.run(_synth_edge(text, voice, rate, path))
    return path

def cleanup(path: str):
    """Удаляет временный файл после отправки."""
    try:
        os.remove(path)
    except OSError:
        pass

# =====================================================================
# 3. МОЗГИ (ФУНКЦИИ ДЛЯ ИИ)
# =====================================================================
def ask_deepseek(text):
    try:
        r = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
            json={"model": "deepseek-chat", "messages": [{"role": "user", "content": text}]},
            timeout=30
        )
        # Проверка на ошибки API
        if r.status_code != 200:
            return f"⚠️ Ошибка DeepSeek (HTTP {r.status_code}): {r.text}"
        
        data = r.json()
        if "choices" not in data:
            return f"⚠️ Ошибка DeepSeek: нет поля 'choices'. Ответ: {data}"
            
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ Ошибка DeepSeek: {e}"

def ask_groq(text):
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            json={"model": "llama-3.1-8b-instant", "messages": [{"role": "user", "content": text}]},
            timeout=30
        )
        
        # Если сервер вернул ошибку (не 200), показываем её
        if r.status_code != 200:
            return f"⚠️ Ошибка Groq (HTTP {r.status_code}): {r.text}"
            
def ask_deepseek(text):
    try:
        r = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {config.DEEPSEEK_API_KEY}"},
            json={"model": "deepseek-chat", "messages": [{"role": "user", "content": text}]},
            timeout=30
        )
        if r.status_code != 200:
            return f"⚠️ Ошибка DeepSeek (HTTP {r.status_code}): {r.text}"
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ Ошибка DeepSeek: {e}"


def ask_groq(text):
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            json={"model": "llama-3.1-8b-instant", "messages": [{"role": "user", "content": text}]},
            timeout=30
        )
        if r.status_code != 200:
            return f"⚠️ Ошибка Groq (HTTP {r.status_code}): {r.text}"
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ Ошибка Groq (проверь VPN): {e}"


def ask_gemini(text):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={config.GEMINI_API_KEY}"
        payload = {"contents": [{"parts": [{"text": text}]}]}
        r = requests.post(url, json=payload, timeout=30)
        
        if r.status_code != 200:
            return f"⚠️ Ошибка Gemini (HTTP {r.status_code}): {r.text}"
            
        data = r.json()
        if "candidates" not in data:
            return f"⚠️ Gemini вернул ответ без поля 'candidates'. Ответ: {data}"
            
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"⚠️ Ошибка Gemini (проверь VPN): {e}"
# =====================================================================
# 4. ЛОГИКА БОТА
# =====================================================================
bot = telebot.TeleBot(BOT_TOKEN)
user_ai = {} # Запоминаем выбор

@bot.message_handler(commands=["start"])
def start(message):
    if message.chat.id != MY_ID:
        bot.send_message(message.chat.id, "⛔ Доступ запрещён.")
        return
        
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🧠 DeepSeek", "🐋 Groq")
    kb.row("✨ Gemini")
    
    bot.send_message(
        message.chat.id, 
        "MaksimusAI готов! Выбери ИИ:", 
        reply_markup=kb
    )

@bot.message_handler(func=lambda msg: msg.text in ["🧠 DeepSeek", "🐋 Groq", "✨ Gemini"])
def change_ai(message):
    if message.chat.id != MY_ID: return
    
    if "DeepSeek" in message.text:
        user_ai[message.chat.id] = "deepseek"
        bot.reply_to(message, "Выбран DeepSeek (работает без VPN).")
    elif "Groq" in message.text:
        user_ai[message.chat.id] = "groq"
        bot.reply_to(message, "Выбран Groq (убедись, что VPN включен).")
    elif "Gemini" in message.text:
        user_ai[message.chat.id] = "gemini"
        bot.reply_to(message, "Выбран Gemini (убедись, что VPN включен).")

@bot.message_handler(content_types=["text"])
def handle_text(message):
    if message.chat.id != MY_ID: return
    if message.text in ["🧠 DeepSeek", "🐋 Groq", "✨ Gemini"]: return

    bot.send_chat_action(message.chat.id, "typing")
    ai_choice = user_ai.get(message.chat.id, "groq")
    
    if ai_choice == "deepseek":
        reply = ask_deepseek(message.text)
    elif ai_choice == "groq":
        reply = ask_groq(message.text)
    else:
        reply = ask_gemini(message.text)
        
    # 1. Отправляем текстовый ответ
    bot.reply_to(message, reply[:4000])

    # 2. Отправляем голосовое сообщение (Озвучка)
    if len(reply) > 0 and "⚠️ Ошибка" not in reply:
        try:
            bot.send_chat_action(meassage.chat.id, "record_voice")
            # Берем первые 500 символов, чтобы озвучка не длилась вечность
            text_to_speak = reply[:500] 
            audio_path = synthesize(text_to_speak)
            
            with open(audio_path, 'rb') as audio:
                bot.send_voice(message.chat.id, audio)
                
            cleanup(audio_path)
        except Exception as e:
            bot.reply_to(message, f"⚠️ Ошибка озвучки: {e}")

# =====================================================================
# 5. ЗАПУСК
# =====================================================================
print("🚀 MaksimusAI (с Gemini и Озвучкой) запущен!")
bot.infinity_polling()