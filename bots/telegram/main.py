import os
import time
import logging
import json
import asyncio
import py_compile
import tempfile
import datetime
import urllib.parse
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import feedparser
import edge_tts
import telebot
from telebot import types
from telebot import apihelper

import config
from core.ai_engine import get_ai_response, load_roles
from core.vision import get_vision_response

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("GeekHub")
log_file = BASE_DIR / "geekhub.log"
fh = logging.FileHandler(log_file, encoding="utf-8")
fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
logger.addHandler(fh)

BOT_TOKEN = (config.BOT_TOKEN or "").strip()
if not BOT_TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN")

apihelper.CONNECT_TIMEOUT = 15
apihelper.READ_TIMEOUT = 60
bot = telebot.TeleBot(BOT_TOKEN)

def is_owner(chat_id: int) -> bool:
    return chat_id == config.MY_ID

user_state = {}
ai_enabled = {}
user_role = {}
chat_history = {}
MAX_HISTORY = 10

TTS_CACHE = {}

def reply_safe(message, text):
    markup = None
    if len(text) > 40:
        key = f"{message.chat.id}_{message.message_id}"
        TTS_CACHE[key] = text
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔊 Озвучить", callback_data=f"tts_{key}"))
    try:
        bot.reply_to(message, text, parse_mode="Markdown", reply_markup=markup)
    except Exception:
        bot.reply_to(message, text, reply_markup=markup)

def load_phrases():
    file_path = BASE_DIR / "phrases.json"
    if not file_path.exists():
        return {}
    try:
        return json.loads(file_path.read_text(encoding="utf-8"))
    except Exception:
        return {}

PHRASES = load_phrases()

CALENDAR_FILE = BASE_DIR / "calendar.json"

def load_calendar():
    if not CALENDAR_FILE.exists():
        return {}
    try:
        return json.loads(CALENDAR_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_calendar(data):
    CALENDAR_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

# ==========================================
# КОМАНДЫ
# ==========================================
@bot.message_handler(commands=["start"])
def start(message):
    if not is_owner(message.chat.id):
        return
    user_state[message.chat.id] = "chat"
    chat_history[message.chat.id] = []
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("💬 Чат", "📰 Новости")
    kb.row("🏋️ Тренировка", "🎭 Персона")
    kb.row("💵 Валюты", "🎨 Нарисуй")
    kb.row("🗣 Озвучка", "🦜 Линка")
    kb.row("💻 Код", "🧪 Тест")
    kb.row("🔍 Поиск", "🎓 Уроки")
    kb.row("📅 Календарь", "🎟 Промокоды")
    kb.row("✉️ Письма", "✍️ Написать письмо")
    kb.row("🐛 Баг-Хантер")
    kb.row("🔌 ИИ ВКЛ/ВЫКЛ")
    bot.send_message(
        message.chat.id,
        "🚀 **GeekHub готов!**\n🧠 Память диалога включена (сброс: `/clear`).",
        reply_markup=kb,
        parse_mode="Markdown",
    )

@bot.message_handler(commands=["clear"])
def clear_memory(message):
    if not is_owner(message.chat.id):
        return
    chat_history[message.chat.id] = []
    reply_safe(message, "🧹 **История диалога очищена!** Бот все забыл.")

@bot.message_handler(commands=["reload"])
def reload_configs(message):
    if not is_owner(message.chat.id):
        return
    global PHRASES
    PHRASES = load_phrases()
    reply_safe(message, "♻️ Конфиги фраз обновлены.")

@bot.message_handler(commands=["today"])
def show_today(message):
    if not is_owner(message.chat.id):
        return
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    events = load_calendar().get(today, [])
    if not events:
        return reply_safe(message, f"📅 На {today} планов нет.")
    reply_safe(
        message,
        f"📅 **Планы на {today}:**\n" + "\n".join([f"{i}. {e}" for i, e in enumerate(events, 1)]),
    )

# ==========================================
# КНОПКИ
# ==========================================
@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🐛 Баг-Хантер")
def handle_bug_hunter_btn(message):
    user_state[message.chat.id] = "waiting_for_bug"
    reply_safe(message, "🐛 **Баг-Хантер.**\nПришли код и ошибку.")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "💬 Чат")
def handle_chat(message):
    user_state[message.chat.id] = "chat"
    reply_safe(message, "💬 Режим **Чат** (с памятью). Пиши!")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🎓 Уроки")
def handle_lessons(message):
    user_state[message.chat.id] = "waiting_for_lessons"
    reply_safe(message, "🎓 Тема урока?")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "💻 Код")
def handle_code(message):
    user_state[message.chat.id] = "waiting_for_code"
    reply_safe(message, "💻 Отправь код на ревью.")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🧪 Тест")
def handle_test(message):
    user_state[message.chat.id] = "waiting_for_test"
    reply_safe(message, "🧪 Отправь код на проверку.")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "✉️ Письма")
def handle_email(message):
    user_state[message.chat.id] = "waiting_for_email"
    reply_safe(message, "✉️ Отправь текст письма.")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "✍️ Написать письмо")
def handle_write(message):
    user_state[message.chat.id] = "waiting_for_new_email"
    reply_safe(message, "✍️ Опиши, кому и зачем нужно написать письмо.")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🎭 Персона")
def handle_persona(message):
    user_state[message.chat.id] = "waiting_for_persona"
    reply_safe(message, "🎭 Кем мне стать?")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "📅 Календарь")
def handle_calendar(message):
    user_state[message.chat.id] = "waiting_for_calendar_add"
    reply_safe(message, "📅 Формат: `сегодня Купить хлеб`")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🗣 Озвучка")
def handle_voice(message):
    user_state[message.chat.id] = "waiting_for_voice"
    reply_safe(message, "🗣 Напиши текст.")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🎨 Нарисуй")
def handle_draw(message):
    user_state[message.chat.id] = "waiting_for_draw"
    reply_safe(message, "🎨 Что нарисовать?")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🔍 Поиск")
def handle_search(message):
    user_state[message.chat.id] = "waiting_for_search"
    reply_safe(message, "🔍 Что найти?")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🎟 Промокоды")
def handle_promo(message):
    user_state[message.chat.id] = "waiting_for_promo"
    reply_safe(message, "🎟 Для какого магазина?")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "💵 Валюты")
def handle_curr(message):
    try:
        res = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10).json()
        reply_safe(message, f"💵 **Курсы:**\n🇺🇸 1 USD = {res['rates']['RUB']:.2f} ₽")
    except Exception:
        reply_safe(message, "⚠️ Ошибка валют")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🏋️ Тренировка")
def handle_workout(message):
    bot.send_chat_action(message.chat.id, "typing")
    reply, _ = get_ai_response(
        "Составь тренировку на 10 мин (пресс, эспандер). Пиши дерзко!",
        system_prompt="Ты строгий сержант-тренер.",
    )
    reply_safe(message, f"📜 **КВЕСТ:**\n{reply}")

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🦜 Линка")
def handle_linka(message):
    if not PHRASES:
        return reply_safe(message, "⚠️ phrases.json пуст!")
    markup = types.InlineKeyboardMarkup(row_width=2)
    for key, data in PHRASES.items():
        markup.add(types.InlineKeyboardButton(text=data.get("title", key), callback_data=f"cat_{key}"))
    bot.send_message(message.chat.id, "Выбери категорию:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("cat_") or call.data.startswith("say_") or call.data == "back_to_cats")

def send_tts_voice(chat_id, text):
    import uuid, asyncio, os
    out_mp3 = BASE_DIR / f"tts_linka_{chat_id}_{uuid.uuid4().hex[:6]}.mp3"
    clean = (text or "").replace("*", "").replace("_", "").replace("`", "").strip()
    if not clean:
        return
    try:
        import edge_tts
        async def _gen():
            comm = edge_tts.Communicate(clean, "ru-RU-DmitryNeural")
            await asyncio.wait_for(comm.save(str(out_mp3)), timeout=15)
        asyncio.run(_gen())
        with open(out_mp3, "rb") as a:
            bot.send_voice(chat_id, a)
        os.remove(out_mp3)
        return
    except Exception as e:
        print(f"[TTS] edge_tts failed: {e}")
    try:
        from gtts import gTTS
        tts = gTTS(text=clean, lang="ru")
        tts.save(str(out_mp3))
        with open(out_mp3, "rb") as a:
            bot.send_voice(chat_id, a)
        os.remove(out_mp3)
    except Exception as e2:
        print(f"[TTS] gTTS failed: {e2}")
        try:
            bot.send_message(chat_id, "⚠️ Не удалось озвучить фразу.")
        except Exception:
            pass


def handle_linka_cb(call):
    if not call.message or not is_owner(call.message.chat.id):
        return
    if call.data.startswith("cat_"):
        cat = PHRASES.get(call.data.replace("cat_", ""), {})
        markup = types.InlineKeyboardMarkup(row_width=1)
        for p in cat.get("phrases", []):
            markup.add(types.InlineKeyboardButton(text=p, callback_data=f"say_{p}"))
        markup.add(types.InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_cats"))
        bot.edit_message_text(
            f"Фразы: {cat.get('title', 'Категория')}",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
        )
    elif call.data == "back_to_cats":
        markup = types.InlineKeyboardMarkup(row_width=2)
        for k, d in PHRASES.items():
            markup.add(types.InlineKeyboardButton(text=d.get("title", k), callback_data=f"cat_{k}"))
        bot.edit_message_text(
            "Выбери категорию:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup,
        )
    elif call.data.startswith("say_"):
        phrase_text = call.data[len("say_"):]
        bot.send_message(call.message.chat.id, phrase_text)
        try:
            bot.answer_callback_query(call.id)
        except Exception:
            pass
        send_tts_voice(call.message.chat.id, phrase_text)
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "📰 Новости")
def handle_news(message):
    bot.send_chat_action(message.chat.id, "typing")
    from modules.news import get_news_ru
    reply_safe(message, get_news_ru())

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🌍 Мир")
def handle_news_world(message):
    bot.send_chat_action(message.chat.id, "typing")
    from modules.news import get_news_world
    reply_safe(message, get_news_world())

@bot.message_handler(commands=["newsall"])
def handle_news_all(message):
    if not is_owner(message.chat.id):
        return
    bot.send_chat_action(message.chat.id, "typing")
    from modules.news import get_news
    reply_safe(message, get_news())


@bot.message_handler(commands=["ai"])
def toggle_ai(message):
    if not is_owner(message.chat.id):
        return
    cur = ai_enabled.get(message.chat.id, True)
    ai_enabled[message.chat.id] = not cur
    reply_safe(message, "🔌 ИИ " + ("выключен — бот молчит на обычные тексты" if cur else "включён — можешь спрашивать"))


@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🔌 ИИ ВКЛ/ВЫКЛ")
def handle_ai_btn(message):
    toggle_ai(message)

def update_memory(chat_id: int, user_msg: str, bot_msg: str):
    hist = chat_history.get(chat_id, [])
    hist.append({"role": "user", "content": user_msg})
    hist.append({"role": "assistant", "content": bot_msg})
    chat_history[chat_id] = hist[-MAX_HISTORY:]

@bot.message_handler(content_types=["text"])
def handle_text(message):
    if not is_owner(message.chat.id) or message.text.startswith("/"):
        return
    if not ai_enabled.get(message.chat.id, True):
        return
    chat_id = message.chat.id
    state = user_state.get(chat_id, "chat")

    if state == "waiting_for_bug":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        reply, _ = get_ai_response(
            f"Найди баг и объясни причину.\n\nКод/Ошибка:\n{message.text}",
            role="tech",
        )
        reply_safe(message, f"🐛 **Отчет:**\n\n{reply}")
        return

    if state == "waiting_for_lessons":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        reply, _ = get_ai_response(
            f"Объясни тему: {message.text}. Дай понятный пример.",
            role="humanitarian",
        )
        reply_safe(message, f"🎓 **Урок: {message.text}**\n\n{reply}")
        return

    if state == "waiting_for_email":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        prompt = (
            "Ты — личный секретарь. Пользователь прислал текст входящего письма.\n"
            "Сделай две вещи:\n"
            "1) Кратко разбери письмо: кто пишет, суть, что от тебя хотят, есть ли риски.\n"
            "2) Напиши ГОТОВЫЙ ОТВЕТ от лица пользователя (полное письмо: тема, приветствие, основной текст, подпись). "
            "Ответ должен быть вежливым, по делу и готовым к копированию.\n"
            "Не придумывай личные данные и факты, если их нет — используй понятные заполнители в [квадратных скобках].\n\n"
            f"Текст входящего письма:\n{message.text}"
        )
        reply, model = get_ai_response(prompt, role="letters")
        reply_safe(message, f"✉️ **Разбор и ответ:**\n\n{reply}\n\n_Модель: {model}_")
        return

    if state == "waiting_for_new_email":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        prompt = (
            "Ты профессиональный помощник по написанию писем. "
            "Создай новое письмо с нуля по описанию пользователя. "
            "Добавь подходящую тему, приветствие, основной текст и подпись. "
            "Не придумывай личные данные, факты и события. "
            "Если информации не хватает, используй понятные заполнители в квадратных скобках. "
            "Пиши на языке пользователя. Само письмо должно быть готово к копированию.\n\n"
            f"Описание пользователя:\n{message.text}"
        )
        reply, _ = get_ai_response(prompt, role="letters")
        reply_safe(message, f"✍️ **Новое письмо:**\n\n{reply}")
        return

    if state == "waiting_for_code":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        reply, _ = get_ai_response(
            f"Проведи ревью кода, укажи баги и улучшения:\n\n{message.text}",
            role="tech",
        )
        reply_safe(message, f"💻 **Ревью:**\n\n{reply}")
        return

    if state == "waiting_for_test":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as temp:
            temp.write(message.text)
            temp_path = temp.name
        try:
            py_compile.compile(temp_path, doraise=True)
            result = "✅ Синтаксис идеален!"
        except py_compile.PyCompileError as e:
            result = f"❌ Ошибка:\n{e.msg}"
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        reply_safe(message, result)
        return

    if state == "waiting_for_voice":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "record_voice")
        out_mp3 = BASE_DIR / f"tts_{chat_id}.mp3"
        try:
            async def tts(t):
                await edge_tts.Communicate(t, "ru-RU-DmitryNeural").save(str(out_mp3))
            asyncio.run(tts(message.text))
            with open(out_mp3, "rb") as a:
                bot.send_voice(chat_id, a)
            os.remove(out_mp3)
        except Exception:
            try:
                from gtts import gTTS
                tts = gTTS(text=message.text, lang="ru")
                tts.save(str(out_mp3))
                with open(out_mp3, "rb") as a:
                    bot.send_voice(chat_id, a)
                os.remove(out_mp3)
            except Exception:
                reply_safe(message, "⚠️ Не удалось озвучить.")
        return

    if state == "waiting_for_draw":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "upload_photo")
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(message.text)}?width=1024&height=1024&nologo=true"
        try:
            bot.send_photo(chat_id, url)
        except Exception:
            reply_safe(message, "⚠️ Ошибка картинки")
        return

    if state == "waiting_for_persona":
        user_state[chat_id] = f"playing_{message.text}"
        reply_safe(message, f"🎭 Отлично! Я теперь **{message.text}**. Спрашивай!")
        return

    if str(state).startswith("playing_"):
        persona = str(state).replace("playing_", "")
        bot.send_chat_action(chat_id, "typing")
        hist = chat_history.get(chat_id, [])
        reply, _ = get_ai_response(f"Представь, что ты {persona}. Ответь: {message.text}", history=hist)
        update_memory(chat_id, message.text, reply)
        reply_safe(message, f"{reply}")
        return

    if state == "waiting_for_calendar_add":
        user_state[chat_id] = "chat"
        parts = message.text.split(maxsplit=1)
        if len(parts) == 2:
            d = datetime.datetime.now().strftime("%Y-%m-%d") if parts[0].lower() == "сегодня" else parts[0]
            cal = load_calendar()
            cal.setdefault(d, []).append(parts[1])
            save_calendar(cal)
            reply_safe(message, f"✅ Записано на {d}!")
        else:
            reply_safe(message, "⚠️ Формат: `сегодня Купить хлеб`")
        return

    if state == "waiting_for_promo":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        q = message.text.strip()
        try:
            from modules.web_search import web_search
            found = web_search(f"промокод {q}", max_results=5)
        except Exception as e:
            found = f"Поиск не сработал: {e}"

        if "Источник:" in found:
            prompt = (
                f"Кратко (1-2 предложения) прокомментируй эти результаты поиска промокодов для '{q}'. "
                "Не придумывай коды. Не отказывайся. Просто короткий комментарий.\n"
                f"Результаты:\n{found}"
            )
            try:
                comment, _ = get_ai_response(prompt, role="default")
            except Exception:
                comment = ""
            reply_safe(message, f"🎟 **Промокоды для {q}:**\n\n{found}\n\n💡 {comment}")
        else:
            reply_safe(message, f"🎟 **Промокоды для {q}:**\n\n{found}")
        return

    if state == "waiting_for_search":
        user_state[chat_id] = "chat"
        bot.send_chat_action(chat_id, "typing")
        q = message.text.strip()
        try:
            from modules.web_search import web_search
            found = web_search(q, max_results=5)
        except Exception as e:
            found = f"Поиск не сработал: {e}"
        prompt = (
            f"Пользователь ищет: {q}.\n"
            f"Результаты веб-поиска:\n{found}\n\n"
            "Сделай краткую выжимку по результатам и дай ссылки. "
            "Не выдумывай факты, которых нет в результатах."
        )
        reply, _ = get_ai_response(prompt, role="default")
        reply_safe(message, f"🔍 **Поиск: {q}**\n\n{reply}")
        return

    # Обычный чат (с памятью)
    bot.send_chat_action(chat_id, "typing")
    hist = chat_history.get(chat_id, [])
    reply, model = get_ai_response(message.text, role="default", history=hist)
    update_memory(chat_id, message.text, reply)
    reply_safe(message, f"{reply}\n\n_Модель: {model}_")

# ==========================================
# КНОПКА ОЗВУЧКИ
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data.startswith("tts_"))
def handle_tts_button(call):
    key = call.data[4:]
    text = TTS_CACHE.get(key)
    if not text:
        bot.answer_callback_query(call.id, "Текст уже недоступен")
        return

    bot.answer_callback_query(call.id, "Озвучиваю...")
    chat_id = call.message.chat.id
    bot.send_chat_action(chat_id, "record_voice")
    out_mp3 = BASE_DIR / f"tts_{chat_id}.mp3"

    try:
        async def tts(t):
            await edge_tts.Communicate(t, "ru-RU-DmitryNeural").save(str(out_mp3))
        asyncio.run(tts(text))
        with open(out_mp3, "rb") as a:
            bot.send_voice(chat_id, a)
        os.remove(out_mp3)
    except Exception:
        try:
            from gtts import gTTS
            tts = gTTS(text=text, lang="ru")
            tts.save(str(out_mp3))
            with open(out_mp3, "rb") as a:
                bot.send_voice(chat_id, a)
            os.remove(out_mp3)
        except Exception as e:
            bot.send_message(chat_id, f"⚠️ Ошибка озвучки: {e}")

import base64

@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    if not is_owner(message.chat.id):
        return
    bot.send_chat_action(message.chat.id, "typing")
    try:
        file_id = message.photo[-1].file_id
        file_info = bot.get_file(file_id)
        downloaded = bot.download_file(file_info.file_path)
        b64 = base64.b64encode(downloaded).decode()
        state = user_state.get(message.chat.id, "chat")
        if state == "waiting_for_bug":
            prompt = "Это скриншот с ошибкой или кодом. Найди ошибку, объясни причину и предложи исправление."
            user_state[message.chat.id] = "chat"
        else:
            prompt = "Опиши, что на изображении. Если это скриншот с ошибкой или кодом — определи ошибку и предложи исправление."
        reply, model = get_vision_response(b64, prompt)
        reply_safe(message, f"🖼 {reply}\n\n_Модель: {model}_")
    except Exception as e:
        reply_safe(message, f"⚠️ Ошибка обработки фото: {e}")



@bot.message_handler(commands=["screenshot"])
def take_screenshot(message):
    if not is_owner(message.chat.id):
        return
    bot.send_chat_action(message.chat.id, "upload_photo")
    path = BASE_DIR / f"screenshot_{message.chat.id}.png"
    rc = os.system(f"screencap -p '{path}'")
    if rc == 0 and path.exists():
        with open(path, "rb") as f:
            bot.send_photo(message.chat.id, f, caption="📸 Скриншот экрана")
        os.remove(path)
    else:
        reply_safe(message, "⚠️ Не удалось сделать скриншот. Установи termux-api: pkg install termux-api")

@bot.message_handler(commands=["log"])
def send_log(message):
    if not is_owner(message.chat.id):
        return
    log_file = BASE_DIR / "geekhub.log"
    if not log_file.exists():
        reply_safe(message, "⚠️ Лог-файл не найден.")
        return
    lines = log_file.read_text(encoding="utf-8", errors="ignore").splitlines()[-50:]
    text = "\n".join(lines) or "Лог пуст."
    try:
        bot.reply_to(message, f"📜 Последние строки лога:\n{text[-4000:]}")
    except Exception:
        bot.reply_to(message, text[-4000:])



@bot.message_handler(commands=["apk"])
def apk_hint(message):
    if not is_owner(message.chat.id):
        return
    reply_safe(message, "📦 Отправь APK-файл как документ (не фото). Я проверю его через VirusTotal.")

@bot.message_handler(content_types=["document"])
def handle_apk_document(message):
    if not is_owner(message.chat.id):
        return
    doc = message.document
    name = (doc.file_name or "").lower()
    if not name.endswith(".apk"):
        # если это изображение — пусть обработает vision-модуль
        mime = (doc.mime_type or "").lower()
        if mime.startswith("image/"):
            return  # его обработает другой хендлер
        reply_safe(message, "📎 Я проверяю только APK-файлы (.apk).")
        return

    bot.send_chat_action(message.chat.id, "upload_document")
    tmp = BASE_DIR / f"check_{message.chat.id}.apk"
    try:
        file_info = bot.get_file(doc.file_id)
        downloaded = bot.download_file(file_info.file_path)
        tmp.write_bytes(downloaded)
        from modules.antivirus import scan_apk
        result = scan_apk(tmp)
        reply_safe(message, f"🛡 {result}")
    except Exception as e:
        reply_safe(message, f"⚠️ Ошибка проверки: {e}")
    finally:
        if tmp.exists():
            tmp.unlink()



# ==========================================
# КОМАНДЫ-АЛИАСЫ ДЛЯ ВСЕХ ФУНКЦИЙ
# ==========================================
_COMMAND_MAP = {
    "news": "📰 Новости",
    "curr": "💵 Валюты",
    "draw": "🎨 Нарисуй",
    "voice": "🗣 Озвучка",
    "code": "💻 Код",
    "test": "🧪 Тест",
    "bug": "🐛 Баг-Хантер",
    "lessons": "🎓 Уроки",
    "persona": "🎭 Персона",
    "email": "✉️ Письма",
    "write": "✍️ Написать письмо",
    "chat": "💬 Чат",
    "workout": "🏋️ Тренировка",
    "linka": "🦜 Линка",
    "calendar": "📅 Календарь",
    "promo": "🎟 Промокоды",
    "search": "🔍 Поиск",
}

async def _noop(*args, **kwargs):
    return None

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text.startswith("/") and m.text[1:].split()[0] in _COMMAND_MAP)
def handle_aliases(message):
    cmd = message.text[1:].split()[0]
    label = _COMMAND_MAP[cmd]
    message.text = label
    # вызываем нужный обработчик из ACTIONS, если он есть
    fn = globals().get("ACTIONS", {}).get(cmd)
    if fn:
        fn(message)
    else:
        # если ACTIONS нет — ищем функцию по имени
        fname = {
            "news": "handle_news", "curr": "handle_curr", "draw": "handle_draw",
            "voice": "handle_voice", "code": "handle_code", "test": "handle_test",
            "bug": "handle_bug_hunter_btn", "lessons": "handle_lessons",
            "persona": "handle_persona", "email": "handle_email",
            "write": "handle_write", "chat": "handle_chat",
            "workout": "handle_workout", "linka": "handle_linka",
            "calendar": "handle_calendar", "promo": "handle_promo", "search": "handle_search",
        }.get(cmd)
        f = globals().get(fname)
        if f:
            f(message)
        else:
            reply_safe(message, f"⚠️ Команда /{cmd} не привязана")

@bot.message_handler(commands=["help"])
def help_cmd(message):
    if not is_owner(message.chat.id):
        return
    lines = ["🛠 **Команды GeekHub:**\n"]
    for cmd, label in _COMMAND_MAP.items():
        lines.append(f"/{cmd} — {label}")
    lines.append("\n/start — меню\n/clear — очистить память\n/reload — перезагрузить роли\n/today — планы на сегодня\n/write — написать письмо\n/ai — вкл/выкл ИИ\n/team — команда ИИ\n/menu — inline-меню")
    reply_safe(message, "\n".join(lines))



@bot.message_handler(commands=["multiwrite"])
def multiwrite_cmd(message):
    if not is_owner(message.chat.id):
        return
    raw = message.text.replace("/multiwrite", "", 1).strip()
    if not raw:
        reply_safe(
            message,
            "✍️ Напиши список задач для писем. Каждый пункт — с новой строки или через пустую строку.\n"
            "Пример:\n/multiwrite\n1) Discord: апелляция по блокировке\n2) Колледж: запрос стоимости и аккредитации\n3) Twitch: восстановление 2FA"
        )
        return

    from modules.letters_multi import split_items, make_letter
    items = split_items(raw)
    total = len(items)
    bot.send_chat_action(message.chat.id, "typing")
    reply_safe(message, f"✍️ Генерирую {total} писем...")

    results = []
    for i, item in enumerate(items, 1):
        try:
            letter = make_letter(item, i, total)
        except Exception as e:
            letter = f"⚠️ Ошибка генерации: {e}"
        results.append((item, letter))

    # сохраняем в файл
    try:
        import datetime
        out_dir = BASE_DIR / "letters_out"
        out_dir.mkdir(exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out_file = out_dir / f"letters_{stamp}.txt"
        with out_file.open("w", encoding="utf-8") as f:
            for i, (item, letter) in enumerate(results, 1):
                f.write(f"=== Письмо {i}/{total} ===\nЗадача: {item}\n\n{letter}\n\n")
        print(f"Письма сохранены: {out_file}")
    except Exception as e:
        print(f"Не удалось сохранить письма: {e}")

    # отправляем по одному, с разбивкой длинных
    def split_text(t, limit=3500):
        return [t[i:i+limit] for i in range(0, len(t), limit)] or [t]

    for i, (item, letter) in enumerate(results, 1):
        header = f"✍️ **Письмо {i}/{total}**\n_Задача: {item}_\n\n"
        full = header + letter
        for part in split_text(full):
            try:
                bot.send_message(message.chat.id, part, parse_mode="Markdown")
            except Exception:
                bot.send_message(message.chat.id, part)



@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "📰 Новости")
def handle_news_ru(message):
    bot.send_chat_action(message.chat.id, "typing")
    from modules.news import get_news_ru
    reply_safe(message, get_news_ru())

@bot.message_handler(func=lambda m: is_owner(m.chat.id) and m.text == "🌍 Мир")
def handle_news_world(message):
    bot.send_chat_action(message.chat.id, "typing")
    from modules.news import get_news_world
    reply_safe(message, get_news_world())

@bot.message_handler(commands=["newsall"])
def handle_news_all(message):
    if not is_owner(message.chat.id):
        return
    bot.send_chat_action(message.chat.id, "typing")
    from modules.news import get_news
    reply_safe(message, get_news())


if __name__ == "__main__":
    print("🚀 GeekHub v5.3 (Memory Edition) запускается!")
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=30, skip_pending=True)
        except Exception as e:
            print(f"⚠️ Сбой: {e}. Перезапуск...")
            time.sleep(5)
