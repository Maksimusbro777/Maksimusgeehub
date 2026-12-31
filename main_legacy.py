import telebot
from telebot import types
import config, os
from core import router
from modules import voice, news

bot = telebot.TeleBot(config.BOT_TOKEN)
user_mode = {}
user_voice = {}
user_model = {}

@bot.message_handler(commands=["start"])
def start(message):
    if message.chat.id != config.MY_ID: return
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("💬 Чат", "💻 Код", "📖 Объяснить код")
    kb.row("📰 Новости", "🤖 Создать файл", "🌍 Языки")
    kb.row("🌐 Поиск", "🎤 Озвучка", "⚙️ Настройки")
    user_mode[message.chat.id] = "chat"
    bot.send_message(message.chat.id, "GeekHub готов!", reply_markup=kb)

@bot.message_handler(commands=['model'])
def model_menu(message):
    if message.chat.id != config.MY_ID: return
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🇺🇸 GPT-4o (OpenAI)", callback_data="set_m_gpt"),
        types.InlineKeyboardButton("🇺🇸 Claude 3.5 (Anthropic)", callback_data="set_m_claude"),
        types.InlineKeyboardButton("🇺🇸 Llama 3.3 (Meta)", callback_data="set_m_llama"),
        types.InlineKeyboardButton("🐬 Dolphin (Без цензуры)", callback_data="set_m_dolphin")
    )
    bot.send_message(message.chat.id, "🌍 **Выбери нейросеть:**", reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith("set_m_"))
def set_model(call):
    if call.message.chat.id != config.MY_ID: return
    try: bot.answer_callback_query(call.id)
    except: pass
    user_model[call.message.chat.id] = call.data.replace("set_m_", "")
    bot.send_message(call.message.chat.id, f"✅ Выбрана модель.")

# --- ОБРАБОТКА ФОТО (VISION) ---
@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    if message.chat.id != config.MY_ID: return
    bot.reply_to(message, "📸 Анализирую картинку...")
    
    try:
        # Скачиваем картинку
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # Сохраняем временно
        img_path = "temp_photo.jpg"
        with open(img_path, 'wb') as new_file:
            new_file.write(downloaded_file)
        
        # Отправляем в Gemini Vision (он умеет смотреть картинки)
        import requests
        import base64
        with open(img_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={config.GEMINI_API_KEY}"
        payload = {"contents": [{"parts": [{"text": "Опиши, что на этой картинке. Если это код с ошибкой — найди ошибку."}, {"inline_data": {"mime_type": "image/jpeg", "data": encoded_string}}]}]}
        
        r = requests.post(url, json=payload, timeout=30)
        reply = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        
        bot.reply_to(message, f"🧠 **Анализ фото:**\n\n{reply}")
        os.remove(img_path)
        
    except Exception as e:
        bot.reply_to(message, f"⚠️ Ошибка при анализе фото: {e}")

@bot.message_handler(content_types=["text"])
def handle_text(message):
    if message.chat.id != config.MY_ID: return
    mode = user_mode.get(message.chat.id, "chat")

    if message.text == "📰 Новости":
        text = news.get_news()
        markup = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("❌ Удалить", callback_data="delete_news"))
        bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode="Markdown", disable_web_page_preview=True)
        return

    if mode == "voice":
        try:
            path, eng = voice.synthesize(message.text, gender=user_voice.get(message.chat.id, "male"))
            with open(path, 'rb') as a: bot.send_voice(message.chat.id, a, caption=f"🎙️ {eng}")
            voice.cleanup(path)
        except Exception as e: bot.reply_to(message, f"Ошибка: {e}")
        return

    bot.send_chat_action(message.chat.id, "typing")
    reply, model_name = router.route_request(message.chat.id, message.text, mode, user_model.get(message.chat.id, "llama"))
    
    markup = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔊 Озвучить", callback_data="make_tts"))
    bot.reply_to(message, f"{reply}\n\n_Модель: {model_name}_", reply_markup=markup, parse_mode="Markdown")

if __name__ == "__main__":
    print("🚀 GeekHub (Global AI + Vision) запущен!")
    bot.infinity_polling()
