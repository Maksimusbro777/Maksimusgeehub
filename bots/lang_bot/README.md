# LangBot Learn — бот изучения языков программирования + WebApp

Telegram-бот `@SenseiCode_bot`: 10 языков (Python, JavaScript, Java, C, C++, Go, Rust,
Swift, Kotlin, SQL), уроки с кодом, тесты, прогресс/XP, профиль ученика для нейросети,
проверка кода, новости из многих RSS-источников, озвучка (Edge TTS → gTTS).
Весь интерфейс — инлайн-кнопки, экран редактируется на месте (`edit_text`/`edit_caption`),
чат не засоряется. Вниз каждого ИИ-ответа ставится подпись провайдера и модели.

## Структура

```
lang_bot/
  bot.py          # бот (pyTelegramBotAPI), все экраны инлайн-кнопками
  lessons.py      # 10 языков × 8 уроков с кодом + тест (1-4 бесплатные)
  premium_lessons.py # уроки 5-8 по каждому языку (Premium за 50⭐)
  providers.py    # OpenRouter(:free) → Groq → Gemini → DeepSeek → Pollinations, автоперебор
  store.py        # SQLite: профиль (имя/цель/о себе/уровень), прогресс, XP, провайдер
  codecheck.py    # локальная проверка (скобки, Python compile()) + разбор ИИ
  news.py         # RSS: РФ+независимые / мир / технологии (stdlib ET, без ключей)
  tts.py          # озвучка: Microsoft Edge TTS, фолбэк gTTS
  gen_images.py   # картинки кодом (stdlib PNG, шрифт 5×7): иконка-сквиркл + название раздела
  assets/         # сгенерированные PNG (menu.png, <lang>_1..4.png)
  webapp/
    index.html    # Liquid Glass WebApp (Apple-стиль): стекло, SF-иконки SVG, анимации
    assets/       # те же PNG для WebApp
  .env            # ключи (НЕ коммитить; см. .env.example)
```

## Запуск

Нужен Python 3.10+. На этом телефоне Python нет — включи в MargyCode:
*Настройки → Linux (Alpine)*, затем:

```sh
cd /storage/emulated/0/GeekHub/bots/lang_bot
apk add python3 py3-pip   # или на ПК: pip install -r requirements.txt
pip install -r requirements.txt
python3 gen_images.py     # перегенерировать картинки с названиями (необязательно)
python3 bot.py
```

## Ключи: статус на 29.12.2026 (проверено curl)

| Ключ | Результат |
|---|---|
| BOT_TOKEN | ✅ живой, бот `@SenseiCode_bot` |
| OPENROUTER | ❌ 401 User not found |
| GROQ | ❌ 401 Invalid API Key |
| GEMINI | ❌ 401 (присланный токен — OAuth, не API-ключ) |
| DEEPSEEK | ❌ 401 Authentication Fails |

Чужие «бесплатные ключи» из интернета и вход в чужие аккаунты не беру и не советую —
это кража доступов. Свои бесплатные ключи (2 минуты каждый, со своим Google-аккаунтом):

- Gemini: https://aistudio.google.com/apikey
- Groq: https://console.groq.com/keys
- OpenRouter: https://openrouter.ai/keys (бесплатные модели `:free` в коде уже первой строкой)
- DeepSeek: https://platform.deepseek.com/api_keys

Вставь новые в `.env`. Пока ключи мертвы, бот работает полностью без ИИ:
уроки, тесты, прогресс, новости, локальная проверка кода; ИИ-цепочка дойдёт до
бесплатного Pollinations без ключа. Старые ключи из этого чата стоит перевыпустить —
они засвечены.

## Premium за 50⭐ (Telegram Stars)

Кнопка «💎 Premium» в боте и карточка в WebApp → счёт `sendInvoice` в валюте XTR, 50 звёзд.
`pre_checkout` подтверждается автоматически, после `successful_payment` бот пишет
`premium_until = сейчас + 30 дней` в SQLite (`store.extend_premium`) — подписка сохраняется
в профиле и переживает перезапуски. Даёт: уроки 5–8 по всем языкам, ИИ без лимита
(бесплатно 15/день), проверку кода без лимита (бесплатно 5/день), точечный выбор провайдера, значок 💎.

## WebApp

WebApp ходит в API того же сервера (`_serve.py`): `/api/lessons`, `/api/me`, `/api/ai`,
`/api/code`, `/api/news`, `/api/profile`, `/api/progress`, `/api/quiz`, `/api/premium`.
initData Telegram валидируется по HMAC (`WebAppData` + BOT_TOKEN) — сервер видит
настоящие Telegram ID и @username, прогресс бота и WebApp общий (SQLite).

Liquid Glass в стиле Apple: mesh-градиент, стекло с blur+saturate, блики, пружинные
анимации (`cubic-bezier(.32,1.4,.36,1)`), SVG-иконки в духе SF Symbols, кольцо прогресса,
хаптики `HapticFeedback`, привязка к Telegram-аккаунту через `initDataUnsafe.user`,
профиль отправляется боту через `sendData` (сохраняется в SQLite).

Telegram требует HTTPS. Захости `webapp/` на GitHub Pages (или любой https-хостинг),
полученный URL впиши в `.env`: `WEBAPP_URL=https://твой-юзер.github.io/lang_bot/`,
перезапусти бота — кнопка «🌐 Открыть WebApp» появится сама.

## Новости и озвучка

- Новости: 20+ RSS (ТАСС, РБК, Meduza, Новая газета Европа, BBC, Al Jazeera, DW,
  Hacker News, The Verge…), категории «Россия и независимые / Мир / Технологии».
  Иноагенты и гос-СМИ — все в одном месте, выбирай сам.
- Озвучка: Microsoft Edge TTS (голоса Дмитрий/Светлана) — тот же движок, что в GeekHub
  (`modules/voice.py`); если `edge-tts` недоступен — фолбэк gTTS.
