#!/usr/bin/env python3
"""LangBot Learn — Telegram-бот изучения языков программирования.

Принцип: ЛЮБОЕ действие — инлайн-кнопка, экран редактируется на месте
(edit_text / edit_caption / edit_media), чат не засоряется.
AI-ответы всегда с подписью провайдера и модели снизу.
Запуск: python3 bot.py   (нужен .env рядом, см. .env.example)
"""
import html
import json
import time

import telebot
from telebot import types

import codecheck
import config
import lessons as L
import news as news_mod
import providers
import store
import tts as tts_mod

# threaded=False: на телефоне (proot/Alpine) пул потоков TeleBot роняет proot — проверено.
bot = telebot.TeleBot(config.BOT_TOKEN, parse_mode="HTML", threaded=False)

# --- состояние экранов: один активный экран на чат ---
# Экран хранится в БД (store.screens) — после перезапуска бота тот же экран
# продолжает редактироваться на месте, а не плодит новые сообщения.
screens = {}   # chat_id -> {"id": msg_id, "photo": bool} (кэш над БД)
waiting = {}   # chat_id -> режим ожидания текста
last_text = {}  # chat_id -> последний AI/уроковый текст для TTS


def _get_screen(chat_id):
    if chat_id not in screens:
        saved = store.get_screen(chat_id)
        if saved:
            screens[chat_id] = saved
    return screens.get(chat_id)


def _set_screen(chat_id, msg_id, photo):
    screens[chat_id] = {"id": int(msg_id), "photo": bool(photo)}
    try:
        store.set_screen(chat_id, msg_id, photo)
    except Exception:
        pass


def _not_modified(e):
    return "message is not modified" in str(e).lower()


def esc(s):
    return html.escape(s or "")


def asset(name):
    p = config.ASSETS_DIR / name
    return p if p.exists() else None


def _delete_screen(chat_id):
    scr = screens.pop(chat_id, None)
    if scr is None:
        scr = store.get_screen(chat_id)
    try:
        store.clear_screen(chat_id)
    except Exception:
        pass
    if scr:
        try:
            bot.delete_message(chat_id, scr["id"])
        except Exception:
            pass


def show_text(chat_id, text, kb=None, call=None):
    """Показать текстовый экран на месте предыдущего."""
    text = (text or "")[:4000]
    scr = _get_screen(chat_id)
    if scr and not scr["photo"]:
        try:
            bot.edit_message_text(text, chat_id, scr["id"], reply_markup=kb,
                                  disable_web_page_preview=True)
            return
        except Exception as e:
            if _not_modified(e):
                return  # экран уже такой — ничего не трогаем, дублей нет
    _delete_screen(chat_id)
    msg = bot.send_message(chat_id, text, reply_markup=kb, disable_web_page_preview=True)
    _set_screen(chat_id, msg.message_id, False)


def show_photo(chat_id, path, caption, kb=None):
    caption = (caption or "")[:1020]
    scr = _get_screen(chat_id)
    if path and scr and scr["photo"]:
        try:
            with open(path, "rb") as f:
                media = types.InputMediaPhoto(f, caption=caption)
                bot.edit_message_media(media, chat_id, scr["id"], reply_markup=kb)
            return
        except Exception as e:
            if _not_modified(e):
                return
    _delete_screen(chat_id)
    if path:
        with open(path, "rb") as f:
            msg = bot.send_photo(chat_id, f, caption=caption, reply_markup=kb)
        _set_screen(chat_id, msg.message_id, True)
    else:
        show_text(chat_id, caption, kb)


def kb_main():
    kb = types.InlineKeyboardMarkup()
    kb.row(types.InlineKeyboardButton("📚 Языки", callback_data="langs"),
           types.InlineKeyboardButton("📈 Прогресс", callback_data="prog"))
    kb.row(types.InlineKeyboardButton("👤 Профиль", callback_data="prof"),
           types.InlineKeyboardButton("📰 Новости", callback_data="news"))
    kb.row(types.InlineKeyboardButton("🤖 Спросить ИИ", callback_data="ai"),
           types.InlineKeyboardButton("🔍 Проверить код", callback_data="code"))
    kb.row(types.InlineKeyboardButton("💎 Premium · 50⭐", callback_data="premium"),
           types.InlineKeyboardButton("ℹ️ О боте", callback_data="about"))
    if config.WEBAPP_URL:
        kb.row(types.InlineKeyboardButton(
            "🌐 Открыть WebApp", web_app=types.WebAppInfo(url=config.WEBAPP_URL)))
    return kb


def btn(text, data):
    return types.InlineKeyboardButton(text, callback_data=data)


def bar(done, total, width=10):
    if total <= 0:
        return "—"
    filled = round(width * done / total)
    return "█" * filled + "░" * (width - filled) + f" {done}/{total}"


# ---------------- экраны ----------------

def scr_menu(chat_id, username=""):
    u = store.get_user(chat_id, username)
    name = esc(u.get("name") or "друг")
    premium = "💎" if store.is_premium(u) else ""
    text = (
        "👋 <b>LangBot Learn</b> — учи языки программирования в Telegram\n\n"
        f"Привет, {name}! 📚 10 языков · уроки с кодом и тесты\n"
        "🤖 Вопросы ИИ · 🔍 проверка кода · 📰 новости · 🔊 озвучка\n"
        "Всё кнопками, экран обновляется на месте — чат чистый.\n\n"
        f"⭐ Твой XP: <b>{u['xp']}</b> {premium}\n"
        "💎 Premium за 50⭐ — уроки 5–8 и безлимит ИИ"
    )
    show_photo(chat_id, asset("menu.png"), text, kb_main())


def _premium_date(ts):
    return time.strftime("%d.%m.%Y", time.localtime(ts)) if ts else "—"


def scr_about(chat_id):
    text = (
        "ℹ️ <b>О боте LangBot Learn</b>\n\n"
        "📚 <b>Учёба:</b> 10 языков программирования — Python, JavaScript, Java, C, C++, Go, Rust, Swift, Kotlin, SQL. "
        "По 8 уроков с реальным кодом и тест по каждому языку.\n\n"
        "📈 <b>Прогресс:</b> XP за уроки и тесты, профиль с целью и уровнем — нейросеть подстраивает ответы под тебя.\n\n"
        "🤖 <b>ИИ:</b> спроси что угодно про код; провайдер и модель всегда подписаны внизу ответа. "
        "🔍 Проверка кода: локальная статика + разбор нейросети.\n\n"
        "📰 <b>Новости:</b> Россия, мир и технологии из 20+ источников в одном месте.\n"
        "🔊 <b>Озвучка:</b> уроки и ответы ИИ читаются вслух (Edge TTS).\n\n"
        "🌐 <b>WebApp:</b> тот же прогресс, уроки, ИИ и проверка кода — в стеклянном мини-приложении "
        "(кнопка в главном меню). Там видны твой ID и @username.\n\n"
        "💎 <b>Premium за 50⭐:</b> уроки 5–8 по всем языкам + безлимит ИИ и проверки кода. Сохраняется в профиле 30 дней."
    )
    kb = types.InlineKeyboardMarkup()
    kb.row(btn("💎 Premium · 50⭐", "premium"), btn("🏠 Меню", "m"))
    show_text(chat_id, text, kb)


def scr_premium(chat_id, username="", note=""):
    u = store.get_user(chat_id, username)
    prem = store.is_premium(u)
    until = _premium_date(int(u.get("premium_until") or 0))
    head = f"💎 <b>Premium активна</b> до {until}" if prem else "💎 <b>LangBot Premium — 50⭐ / 30 дней</b>"
    text = (
        f"{note}\n{head}\n\n"
        "Что даёт:\n"
        "🔓 Уроки 5–8 по всем 10 языкам (всего 80 уроков)\n"
        "🤖 ИИ без лимита (бесплатно: 15 вопросов в день)\n"
        "🔍 Проверка кода без лимита (бесплатно: 5 в день)\n"
        "🎛 Любой провайдер ИИ на выбор\n"
        "💎 Значок Premium в профиле\n\n"
        "⭐ Оплата — Telegram Stars, спишется со звёздного баланса Telegram. "
        "Подписка хранится в твоём профиле в боте и действует 30 дней, потом продлевается той же кнопкой."
    )
    kb = types.InlineKeyboardMarkup()
    if prem:
        kb.row(btn("📚 К урокам", "langs"))
    else:
        kb.row(btn("⭐ Купить Premium · 50⭐", "buy"))
    kb.row(btn("🏠 Меню", "m"))
    show_text(chat_id, text, kb)


def scr_langs(chat_id):
    kb = types.InlineKeyboardMarkup(row_width=2)
    for lid in L.ORDER:
        lang = L.get(lid)
        st = store.stats(chat_id, lid, L.total_lessons(lid))
        mark = "✅" if st["done_lessons"] == st["total_lessons"] and st["total_lessons"] else "▶"
        kb.add(btn(f"{mark} {lang['name']} · {st['done_lessons']}/{st['total_lessons']}", f"lang:{lid}"))
    kb.row(btn("🏠 Меню", "m"))
    show_text(chat_id, "📚 <b>Выбери язык</b>\n\nНажми на язык — откроются уроки, прогресс и тест.", kb)


def scr_lang(chat_id, lid, username=""):
    lang = L.get(lid)
    if not lang:
        return scr_langs(chat_id)
    st = store.stats(chat_id, lid, L.total_lessons(lid))
    me = store.get_user(chat_id, username)
    caption = (
        f"{lang['mono']} <b>{esc(lang['name'])}</b>\n{esc(lang['tagline'])}\n\n"
        f"Уроки: {bar(st['done_lessons'], st['total_lessons'])}\n"
        f"Тест: {st['quiz_ok']}/{st['quiz_total']} верно\n"
        f"🤖 Провайдер: {esc(me.get('provider') or 'auto')}"
    )
    kb = types.InlineKeyboardMarkup(row_width=1)
    # done-отметки уроков достаём из БД одним запросом через stats нельзя — помечаем по факту в кнопках ниже
    prem = store.is_premium(me)
    for i, lesson in enumerate(lang["lessons"]):
        lock = "🔒 " if lesson.get("premium") and not prem else ""
        kb.add(btn(f"{lock}📖 {i + 1}. {lesson['title']}", f"les:{lid}:{i}"))
    kb.add(btn("🧪 Тест по языку", f"quiz:{lid}:0"))
    kb.row(btn("‹ Языки", "langs"), btn("🏠 Меню", "m"))
    photo = asset(f"{lid}_1.png")
    if photo:
        show_photo(chat_id, photo, caption, kb)
    else:
        show_text(chat_id, caption, kb)


def _lesson_locked(chat_id, lid, i):
    lang = L.get(lid)
    if not lang or i < 0 or i >= len(lang["lessons"]):
        return False
    if not lang["lessons"][i].get("premium"):
        return False
    return not store.is_premium(store.get_user(chat_id))


def scr_lesson_photo(chat_id, lid, i):
    if _lesson_locked(chat_id, lid, i):
        return scr_premium(chat_id, note="🔒 Этот урок открывается с Premium.\n")
    lang = L.get(lid)
    lesson = lang["lessons"][i]
    total = len(lang["lessons"])
    caption = (
        f"{lang['mono']} <b>{esc(lang['name'])}</b> · урок {i + 1}/{total}\n"
        f"<b>{esc(lesson['title'])}</b>\n\n"
        "Нажми «📖 Читать», чтобы открыть текст урока с кодом."
    )
    kb = types.InlineKeyboardMarkup(row_width=3)
    kb.row(btn("‹", f"les:{lid}:{max(0, i - 1)}") if i > 0 else btn("·", "noop"),
           btn("📖 Читать", f"read:{lid}:{i}"),
           btn("›", f"les:{lid}:{min(total - 1, i + 1)}") if i < total - 1 else btn("·", "noop"))
    kb.row(btn("✅ Завершено +10 XP", f"done:{lid}:{i}"))
    kb.row(btn(f"‹ {lang['name']}", f"lang:{lid}"), btn("🏠 Меню", "m"))
    photo = asset(f"{lid}_{i + 1}.png")
    if photo:
        show_photo(chat_id, photo, caption, kb)
    else:
        scr_lesson_text(chat_id, lid, i)


def scr_lesson_text(chat_id, lid, i):
    if _lesson_locked(chat_id, lid, i):
        return scr_premium(chat_id, note="🔒 Этот урок открывается с Premium.\n")
    lang = L.get(lid)
    lesson = lang["lessons"][i]
    total = len(lang["lessons"])
    last_text[chat_id] = f"{lang['name']}. {lesson['title']}. {lesson['text']}"
    text = (
        f"{lang['mono']} <b>{esc(lang['name'])}</b> · {i + 1}/{total}\n"
        f"<b>{esc(lesson['title'])}</b>\n\n{esc(lesson['text'])}\n\n"
        f"<pre>{esc(lesson['code'])}</pre>\n\n"
        "📚 LangBot Learn · встроенный курс"
    )
    kb = types.InlineKeyboardMarkup(row_width=3)
    row = []
    if i > 0:
        row.append(btn("‹ Назад", f"read:{lid}:{i - 1}"))
    row.append(btn("✅ Готово +10 XP", f"done:{lid}:{i}"))
    if i < total - 1:
        row.append(btn("Далее ›", f"read:{lid}:{i + 1}"))
    kb.row(*row)
    kb.row(btn("🔊 Озвучить урок", "tts"), btn(f"‹ {lang['name']}", f"lang:{lid}"))
    kb.row(btn("🧪 Тест", f"quiz:{lid}:0"), btn("🏠 Меню", "m"))
    show_text(chat_id, text, kb)


def scr_quiz(chat_id, lid, q):
    lang = L.get(lid)
    questions = lang["quiz"]
    if q >= len(questions):
        st = store.stats(chat_id, lid, L.total_lessons(lid))
        text = (
            f"🧪 <b>Тест завершён: {esc(lang['name'])}</b>\n\n"
            f"Верно: {st['quiz_ok']}/{len(questions)} (по всем попыткам {st['quiz_total']})\n"
            f"Уроки: {bar(st['done_lessons'], st['total_lessons'])}\n\n"
            "📚 LangBot Learn · встроенный тест"
        )
        kb = types.InlineKeyboardMarkup()
        kb.row(btn("🔁 Пройти заново", f"quiz:{lid}:0"), btn(f"‹ {lang['name']}", f"lang:{lid}"))
        kb.row(btn("🏠 Меню", "m"))
        return show_text(chat_id, text, kb)
    item = questions[q]
    kb = types.InlineKeyboardMarkup(row_width=1)
    for oi, opt in enumerate(item["options"]):
        kb.add(btn(opt, f"ans:{lid}:{q}:{oi}"))
    kb.row(btn("🏠 Меню", "m"))
    show_text(
        chat_id,
        f"🧪 <b>{esc(lang['name'])}</b> · вопрос {q + 1}/{len(questions)}\n\n{esc(item['q'])}",
        kb,
    )


def scr_progress(chat_id, username=""):
    st = store.stats(chat_id)
    u = st["user"]
    lines = [
        "📈 <b>Твой прогресс</b>\n",
        f"⭐ XP: <b>{u['xp']}</b> · Уроков пройдено: <b>{st['done_lessons']}</b>",
        f"🧪 Тесты: верно {st['quiz_ok']} из {st['quiz_total']}\n",
    ]
    for lid in L.ORDER:
        lang = L.get(lid)
        s = store.stats(chat_id, lid, L.total_lessons(lid))
        lines.append(f"{lang['mono']} {esc(lang['name']):12s} {bar(s['done_lessons'], s['total_lessons'])}")
    kb = types.InlineKeyboardMarkup()
    kb.row(btn("📚 К урокам", "langs"), btn("🏠 Меню", "m"))
    show_text(chat_id, "\n".join(lines), kb)


LEVELS = {"beginner": "🌱 Новичок", "middle": "🌿 Уверенный", "advanced": "🚀 Продвинутый"}


def scr_profile(chat_id, username=""):
    u = store.get_user(chat_id, username)
    prem = store.is_premium(u)
    prem_line = (
        f"💎 Premium: <b>активна до {_premium_date(int(u.get('premium_until') or 0))}</b>"
        if prem else "💎 Premium: <b>нет</b> (50⭐ — уроки 5–8 + безлимит)"
    )
    text = (
        "👤 <b>Профиль</b>\n\n"
        f"Имя: <b>{esc(u.get('name') or '—')}</b>\n"
        f"Уровень: <b>{LEVELS.get(u.get('level') or 'beginner', u.get('level'))}</b>\n"
        f"Цель: {esc(u.get('goal') or '—')}\n"
        f"О себе для ИИ: {esc(u.get('info') or '—')}\n\n"
        f"{prem_line}\n"
        f"⭐ XP: <b>{u['xp']}</b> · 🤖 Провайдер: <b>{esc(u.get('provider') or 'auto')}</b>\n\n"
        "<i>Анкета подмешивается в каждый запрос к нейросети — она будет отвечать с учётом твоего уровня и цели.</i>"
    )
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(btn("✏️ Имя", "pset:name"), btn("🎯 Цель", "pset:goal"))
    kb.add(btn("💬 О себе", "pset:info"), btn("📶 Уровень", "pset:level"))
    kb.add(btn("🤖 Провайдер ИИ", "prov"))
    kb.row(btn("🏠 Меню", "m"))
    show_text(chat_id, text, kb)


def scr_providers(chat_id):
    u = store.get_user(chat_id)
    cur = u.get("provider") or "auto"
    names = {
        "auto": "Авто (цепочка всех)",
        "openrouter": "OpenRouter",
        "groq": "Groq",
        "gemini": "Google Gemini",
        "deepseek": "DeepSeek",
        "pollinations": "Pollinations (free, без ключа)",
    }
    kb = types.InlineKeyboardMarkup(row_width=1)
    for key, label in names.items():
        mark = "✅ " if cur == key else ""
        kb.add(btn(f"{mark}{label}", f"setprov:{key}"))
    kb.row(btn("‹ Профиль", "prof"))
    show_text(chat_id, "🤖 <b>Провайдер ИИ</b>\n\nВыбранный — первый в очереди, остальные подхватывают при ошибке. Подпись с моделью всегда внизу ответа.", kb)


def ask_wait(chat_id, mode, prompt):
    waiting[chat_id] = mode
    kb = types.InlineKeyboardMarkup()
    kb.row(btn("🏠 Меню", "m"))
    show_text(chat_id, prompt, kb)


def answer_ai(chat_id, prompt, system_extra=""):
    """Спрашиваем ИИ, показываем ответ с подписью провайдера и модели."""
    u = store.get_user(chat_id)
    if not store.usage_check_and_inc(chat_id, "ai"):
        return scr_premium(chat_id, note="⚠️ Дневной лимит ИИ исчерпан — бесплатно 15 вопросов в день.\n")
    profile = store.profile_for_ai(chat_id)
    system = (
        "Ты — репетитор по программированию в Telegram-боте LangBot. "
        "Отвечаешь на русском, понятно, с короткими примерами кода в ```-блоках. "
        f"Провайдер пользователя: {u.get('provider') or 'auto'}. "
        + (f"Данные ученика: {profile} " if profile else "")
        + system_extra
    )
    reply, provider, model = providers.ask(prompt, system=system, prefer=u.get("provider"))
    if reply:
        last_text[chat_id] = reply
        text = esc(reply) + esc(providers.footer(provider, model))
        # Код-вставки ``` теряют моноширину в HTML-режиме — оставляем как есть (читаемо)
        kb = types.InlineKeyboardMarkup()
        kb.row(btn("🔊 Озвучить", "tts"), btn("🤖 Ещё вопрос", "ai"))
        kb.row(btn("🏠 Меню", "m"))
        return show_text(chat_id, text, kb)
    text = (
        "⚠️ <b>ИИ сейчас недоступен</b>\n\n"
        "Все провайдеры не ответили (ключи мертвы/лимит). Уроки, тесты, новости и проверка кода локально — работают ниже."
        + esc(providers.footer(None, None))
    )
    kb = types.InlineKeyboardMarkup()
    kb.row(btn("🔍 Проверить код локально", "code"), btn("📚 К урокам", "langs"))
    kb.row(btn("🏠 Меню", "m"))
    show_text(chat_id, text, kb)


# ---------------- handlers ----------------

@bot.message_handler(commands=["start", "menu", "help"])
def cmd_start(message):
    if message.chat.type != "private":
        return
    waiting.pop(message.chat.id, None)
    store.get_user(message.chat.id, message.from_user.username or "")
    scr_menu(message.chat.id, message.from_user.username or "")


@bot.pre_checkout_query_handler(func=lambda q: True)
def on_pre_checkout(query):
    try:
        bot.answer_pre_checkout_query(query.id, ok=True)
    except Exception as e:
        print(f"[pre_checkout] {e}")


@bot.message_handler(content_types=["successful_payment"])
def on_successful_payment(message):
    sp = message.successful_payment
    chat_id = message.chat.id
    try:
        payload = sp.invoice_payload or ""
        if sp.currency == "XTR" and int(sp.total_amount) == 50 and payload.startswith("premium"):
            until = store.extend_premium(chat_id, 30, message.from_user.username or "")
            kb = types.InlineKeyboardMarkup()
            kb.row(btn("📚 К урокам", "langs"), btn("🏠 Меню", "m"))
            show_text(
                chat_id,
                f"🎉 <b>Premium активирована!</b>\n\nДействует до {_premium_date(until)}: "
                "все 80 уроков открыты, ИИ и проверка кода — без лимита.\n\n"
                "Подписка сохранена в твоём профиле 💎",
                kb,
            )
        else:
            show_text(chat_id, "⭐ Платёж получен. Если Premium не видно — нажми /start.", kb_main())
    except Exception as e:
        print(f"[successful_payment] {e}")


@bot.message_handler(content_types=["web_app_data"])
def on_webapp_data(message):
    """WebApp прислал данные (профиль из Liquid Glass экрана)."""
    try:
        data = json.loads(message.web_app_data.data)
    except Exception:
        return
    uid = message.chat.id
    store.get_user(uid, message.from_user.username or "")
    if isinstance(data, dict):
        for field in ("name", "info", "goal"):
            if data.get(field):
                store.set_field(uid, field, str(data[field])[:500])
    scr_profile(uid, message.from_user.username or "")


@bot.callback_query_handler(func=lambda c: True)
def on_callback(call):
    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass
    if not call.message:
        return
    chat_id = call.message.chat.id
    username = call.from_user.username or ""
    data = call.data or ""
    waiting.pop(chat_id, None)  # любая кнопка сбрасывает ожидание текста

    try:
        if data == "noop":
            return
        if data == "m":
            return scr_menu(chat_id, username)
        if data == "langs":
            return scr_langs(chat_id)
        if data == "prog":
            return scr_progress(chat_id, username)
        if data == "prof":
            return scr_profile(chat_id, username)
        if data == "about":
            return scr_about(chat_id)
        if data == "premium":
            return scr_premium(chat_id, username)
        if data == "buy":
            u = store.get_user(chat_id, username)
            if store.is_premium(u):
                return scr_premium(chat_id, username, note="💎 У тебя уже активна Premium.\n")
            try:
                prices = [types.LabeledPrice("Premium · 30 дней", 50)]
                bot.send_invoice(
                    chat_id,
                    title="LangBot Premium",
                    description="Уроки 5–8 по всем языкам, безлимит ИИ и проверки кода на 30 дней.",
                    invoice_payload=f"premium:{chat_id}",
                    provider_token="",
                    currency="XTR",
                    prices=prices,
                )
                return scr_premium(chat_id, username, note="⭐ Счёт на 50⭐ открыт ниже — оплати его, и Premium активируется после оплаты.\n")
            except Exception as e:
                return show_text(chat_id, f"⚠️ Не удалось открыть оплату: {esc(str(e))}\n\nПопробуй ещё раз или позже.", kb_main())
        if data == "prov":
            return scr_providers(chat_id)
        if data == "news":
            kb = types.InlineKeyboardMarkup(row_width=1)
            for key, label in news_mod.CATEGORIES.items():
                kb.add(btn(label, f"news:{key}"))
            kb.row(btn("🏠 Меню", "m"))
            return show_text(chat_id, "📰 <b>Новости</b>\n\nВыбери раздел — соберу свежие заголовки из многих источников сразу.", kb)
        if data == "ai":
            return ask_wait(chat_id, "ai", "🤖 <b>Спроси нейросеть</b>\n\nОтправь следующим сообщением свой вопрос про код, учёбу или любую тему по программированию.\n\n<i>Ответ придёт сюда же, снизу — провайдер и модель.</i>")
        if data == "code":
            return ask_wait(chat_id, "code", "🔍 <b>Проверка кода</b>\n\nОтправь следующим сообщением код (можно в ```-блоке с языком, например ```python).\n\nПроверю локально (скобки, синтаксис) и разберу нейросетью.")
        if data == "tts":
            text = last_text.get(chat_id)
            if not text:
                return show_text(chat_id, "🔊 Нечего озвучивать. Сначала открой урок или задай вопрос ИИ.", kb_main())
            show_text(chat_id, "🔊 <b>Записываю озвучку…</b>", kb_main())
            try:
                path, voice_name = tts_mod.synthesize(text)
                with open(path, "rb") as a:
                    bot.send_voice(chat_id, a, caption=f"🔊 {esc(voice_name)}")
                tts_mod.cleanup(path)
            except Exception as e:
                show_text(chat_id, f"⚠️ Озвучка не вышла: {esc(str(e))}\n\nПроверь интернет и попробуй ещё раз.", kb_main())
                return
            return scr_menu(chat_id, username)

        parts = data.split(":")
        kind = parts[0]
        if kind == "lang" and len(parts) == 2:
            return scr_lang(chat_id, parts[1], username)
        if kind == "les" and len(parts) == 3:
            return scr_lesson_photo(chat_id, parts[1], int(parts[2]))
        if kind == "read" and len(parts) == 3:
            return scr_lesson_text(chat_id, parts[1], int(parts[2]))
        if kind == "done" and len(parts) == 3:
            lid, idx = parts[1], int(parts[2])
            if _lesson_locked(chat_id, lid, idx):
                return scr_premium(chat_id, username, note="🔒 Этот урок открывается с Premium.\n")
            is_new = store.mark_lesson(chat_id, lid, idx, username)
            lang = L.get(lid)
            ans = "✅ Урок завершён, +10 XP!" if is_new else "✅ Уже было засчитано."
            show_text(chat_id, f"{ans}\n\n{lang['name']} · урок {idx + 1}/{len(lang['lessons'])} — «{esc(lang['lessons'][idx]['title'])}»",
                      types.InlineKeyboardMarkup().row(
                          btn("🧪 Тест", f"quiz:{lid}:0"), btn(f"‹ {lang['name']}", f"lang:{lid}"))
                      .row(btn("🏠 Меню", "m")))
            return
        if kind == "quiz" and len(parts) == 3:
            return scr_quiz(chat_id, parts[1], int(parts[2]))
        if kind == "ans" and len(parts) == 4:
            lid, q, oi = parts[1], int(parts[2]), int(parts[3])
            lang = L.get(lid)
            item = lang["quiz"][q]
            correct = oi == item["correct"]
            already, was_correct = store.mark_quiz(chat_id, lid, q, correct, username)
            if already:
                verdict = "📌 Этот вопрос ты уже отвечал — засчитан первый ответ."
                correct = was_correct
            else:
                verdict = "🎉 Верно! +15 XP" if correct else "❌ Неверно."
            kb = types.InlineKeyboardMarkup()
            nxt = q + 1
            kb.row(btn("Следующий вопрос ›" if nxt < len(lang["quiz"]) else "🏁 К результату", f"quiz:{lid}:{nxt}"))
            kb.row(btn(f"‹ {lang['name']}", f"lang:{lid}"), btn("🏠 Меню", "m"))
            text = (
                f"{verdict}\n\nПравильный ответ: <b>{esc(item['options'][item['correct']])}</b>\n\n"
                f"💡 {esc(item['why'])}"
            )
            return show_text(chat_id, text, kb)
        if kind == "pset" and len(parts) == 2:
            field = parts[1]
            if field == "level":
                kb = types.InlineKeyboardMarkup(row_width=1)
                for key, label in LEVELS.items():
                    kb.add(btn(label, f"lvl:{key}"))
                kb.row(btn("‹ Профиль", "prof"))
                return show_text(chat_id, "📶 <b>Твой уровень</b>", kb)
            prompts = {
                "name": "✏️ Отправь своё имя следующим сообщением:",
                "goal": "🎯 Отправь цель обучения следующим сообщением (например: «поступить в вуз на CS»):",
                "info": "💬 Напиши о себе следующим сообщением — это попадёт в профиль для нейросети (возраст, чем занимаешься, что уже знаешь):",
            }
            return ask_wait(chat_id, f"field:{field}", prompts.get(field, "Отправь текст:"))
        if kind == "lvl" and len(parts) == 2:
            store.set_field(chat_id, "level", parts[1])
            return scr_profile(chat_id, username)
        if kind == "setprov" and len(parts) == 2:
            if parts[1] not in ("auto", "pollinations") and not store.is_premium(store.get_user(chat_id, username)):
                return scr_premium(chat_id, username, note="🎛 Конкретный провайдер — функция Premium.\n")
            store.set_field(chat_id, "provider", parts[1])
            return scr_providers(chat_id)
        if kind == "news" and len(parts) == 2:
            cat = parts[1]
            kb = types.InlineKeyboardMarkup()
            kb.row(btn("🏠 Меню", "m"))
            show_text(chat_id, "⏳ Загружаю свежие заголовки из источников…", kb)
            text = news_mod.get_news(cat, per_source=2)
            kb2 = types.InlineKeyboardMarkup(row_width=1)
            for key, label in news_mod.CATEGORIES.items():
                if key != cat:
                    kb2.add(btn(label, f"news:{key}"))
            kb2.row(btn("🏠 Меню", "m"))
            return show_text(chat_id, text, kb2)
    except Exception as e:
        print(f"[callback {data}] {e}")
        try:
            show_text(chat_id, f"⚠️ Ошибка: {esc(str(e))}\n\nПопробуй /start", kb_main())
        except Exception:
            pass


@bot.message_handler(content_types=["text"])
def on_text(message):
    if message.chat.type != "private":
        return
    chat_id = message.chat.id
    mode = waiting.pop(chat_id, None)
    username = message.from_user.username or ""
    if mode is None:
        # Обычный текст без кнопки = вопрос ИИ (удобно)
        show_text(chat_id, "⏳ <b>Думаю…</b> (провайдер и модель будут внизу ответа)", kb_main())
        bot.send_chat_action(chat_id, "typing")
        return answer_ai(chat_id, message.text[:3000])
    if mode.startswith("field:"):
        field = mode.split(":", 1)[1]
        store.set_field(chat_id, field, message.text.strip()[:500])
        return scr_profile(chat_id, username)
    if mode == "ai":
        show_text(chat_id, "⏳ <b>Думаю…</b>", kb_main())
        bot.send_chat_action(chat_id, "typing")
        return answer_ai(chat_id, message.text[:3000])
    if mode == "code":
        if not store.usage_check_and_inc(chat_id, "code", username):
            return scr_premium(chat_id, username, note="⚠️ Дневной лимит проверки кода исчерпан — бесплатно 5 в день.\n")
        show_text(chat_id, "🔍 <b>Проверяю код…</b> локально + нейросеть", kb_main())
        bot.send_chat_action(chat_id, "typing")
        result = codecheck.check_code(chat_id, message.text)
        last_text[chat_id] = result
        kb = types.InlineKeyboardMarkup()
        kb.row(btn("🔊 Озвучить разбор", "tts"), btn("🔍 Ещё код", "code"))
        kb.row(btn("🏠 Меню", "m"))
        return show_text(chat_id, result, kb)
    return scr_menu(chat_id, username)


def main():
    if not config.BOT_TOKEN:
        raise SystemExit("Нет BOT_TOKEN в .env — заполни lang_bot/.env")
    print("🚀 LangBot Learn запущен (@SenseiCode_bot)")
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"[polling] {e}, reconnect in 3s")
            time.sleep(3)


if __name__ == "__main__":
    main()
