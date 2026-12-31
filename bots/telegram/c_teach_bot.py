#!/usr/bin/env python3
"""Telegram-бот «Школа программирования»: C, Python, JS, C++, Java, Go, Rust, Swift.

Всё на inline-кнопках: языки -> уроки (картинка+теория+код) -> тест -> прогресс.
Ключ бота: BOT_TOKEN (или TELEGRAM_BOT_TOKEN / TG_TOKEN) — из окружения или
keys.env / key.env рядом с файлом, в cwd, в корне проекта и в $HOME (Termux).
Запуск:  python3 c_teach_bot.py
Тесты:   python3 c_teach_bot.py --selftest
Картинки: python3 gen_c_images.py  (webapp/assets/*.png)
Web App: бот сам раздаёт webapp/ на WEBAPP_PORT (по умолчанию 8080) +
  /api/progress, /api/lessons, /lessons.js. Публичный адрес для кнопки —
  WEBAPP_URL в keys.env.
"""
import functools, json, os, sys, threading, urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEBAPP_DIR = HERE / "webapp"
ASSETS = WEBAPP_DIR / "assets"

# ---------- ключи (без зависимости от dotenv) ----------
def _load_env_file(p: Path) -> None:
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("\"'"))

def load_keys() -> str:
    cands = [HERE / n for n in ("keys.env", "key.env")]
    cands += [Path.cwd() / n for n in ("keys.env", "key.env")]
    cands += [HERE.parents[1] / n for n in ("keys.env", "key.env")] if len(HERE.parents) > 1 else []
    home = Path(os.environ.get("HOME", ""))  # Termux: ~/GeekHub/... (в общей папке .env может не быть)
    if str(home):
        cands += [home / "GeekHub/bots/telegram" / n for n in ("keys.env", "key.env")]
        cands += [home / n for n in ("keys.env", "key.env")]
    for p in cands:
        _load_env_file(p)
    for name in ("BOT_TOKEN", "TELEGRAM_BOT_TOKEN", "TG_TOKEN"):
        if os.getenv(name):
            return os.environ[name].strip()
    raise RuntimeError("Не найден BOT_TOKEN. Положи keys.env (или key.env) рядом с ботом: BOT_TOKEN=...")

# ---------- языки и уроки ----------
# (id, название, эмодзи, [(заголовок, теория, код, вопрос, варианты, верный_индекс)])
LANGS = [
    ("c", "C", "🔵", [
        ("👋 Привет, C!", "Программа на C начинается с main().\nФункция printf() печатает текст на экран.",
         '#include <stdio.h>\nint main(void) {\n    printf("Привет, мир!");\n    return 0;\n}',
         "С чего начинается любая программа на C?", ["С main()", "С цикла for", "С переменной"], 0),
        ("🔢 Переменные и типы", "int — целые числа, float — дробные, char — один символ.\nЗначение кладут знаком =.",
         'int age = 15;\nfloat pi = 3.14;\nprintf("%d", age); // %d — для int',
         "Какое слово объявляет целое число?", ["float", "int", "char"], 1),
        ("⌨️ Ввод: scanf", "scanf читает ввод пользователя.\n& перед переменной — адрес, куда писать.",
         'int n;\nscanf("%d", &n);',
         "Что нужно перед переменной в scanf?", ["#", "&", "!"], 1),
        ("🔀 Условия if / else", "if (условие) { ... } — выполнить, если условие верно.\nelse — иначе.",
         'if (n > 10) {\n    printf("больше 10");\n} else {\n    printf("маленько");\n}',
         "Какой блок выполнится, если условие ложно?", ["if", "else", "никакой"], 1),
        ("🔁 Циклы for и while", "for повторяет код заданное число раз.\nwhile — пока условие верно (не забудь менять переменную!).",
         'for (int i = 1; i <= 3; i++) {\n    printf("%d ", i);\n}',
         "Что делает этот for?", ["Печатает 1 2 3", "Печатает 0 1 2", "Падает"], 0),
        ("🧩 Функции", "Функция — именованный кусок кода.\nСвою функцию описывают до main() или объявляют заранее.",
         'int square(int x) { return x * x; }\n// вызов: square(4) -> 16',
         "Какое слово возвращает значение из функции?", ["print", "return", "echo"], 1),
        ("📦 Массивы", "Массив — несколько значений одного типа.\nИндексы начинаются с 0!",
         'int a[3] = {10, 20, 30};\nprintf("%d", a[0]); // 10',
         "Что выведет a[0] в примере?", ["20", "30", "10"], 2),
        ("🔗 Указатели (первые шаги)", "Указатель хранит адрес переменной.\n* — разыменовать, & — взять адрес.",
         'int x = 5;\nint *p = &x;\nprintf("%d", *p); // 5',
         "Что хранит указатель?", ["Текст", "Адрес переменной", "Цикл"], 1),
    ]),
    ("python", "Python", "🐍", [
        ("👋 Привет, Python!", "В Python не нужны фигурные скобки и main.\nОтступы вместо блоков — это важно!",
         'print("Привет, Python!")',
         "Что выведет этот код?", ["Привет, Python!", "Ошибка", "Ничего"], 0),
        ("🔢 Переменные", "Тип писать не надо — Python сам поймёт по значению.\n= кладёт значение в переменную.",
         'name = "Аня"\nage = 15\nprint(name, age)',
         "Какого типа переменная age?", ["str", "int", "bool"], 1),
        ("🔀 Условия и циклы", "После if и for — двоеточие, дальше код с отступом.\nrange(3) даёт числа 0, 1, 2.",
         'for i in range(3):\n    print(i)',
         "Что напечатает этот цикл?", ["0 1 2", "1 2 3", "0 1 2 3"], 0),
        ("🧩 Функции и списки", "def объявляет функцию, return возвращает результат.\nСписок в [] — как массив, но гибче.",
         'def square(x):\n    return x * x\nprint(square(4))',
         "Что выведет square(4)?", ["8", "16", "4"], 1),
    ]),
    ("js", "JavaScript", "🟡", [
        ("👋 Привет, JavaScript!", "В браузере JS печатает через console.log.\nlet — переменная, const — константа.",
         'console.log("Привет, JS!");',
         "Какая функция печатает текст в JS?", ["print()", "console.log()", "echo()"], 1),
        ("🔢 Переменные", "let можно менять, const — нельзя.\nСтроки в кавычках, числа без кавычек.",
         'let age = 15;\nconst PI = 3.14;',
         "Что произойдёт при PI = 3;", ["Всё ок", "Ошибка", "PI станет 3"], 1),
        ("🔀 Условия и массивы", "if / else как в C.\nМассив в [] — элементы нумеруются с 0.",
         'const a = [10, 20, 30];\nconsole.log(a[0]);',
         "Что выведет a[0]?", ["20", "10", "30"], 1),
        ("🧩 Функции", "function объявляет функцию, return — результат.\nВызов — имя функции с круглыми скобками.",
         'function square(x) { return x * x; }\nconsole.log(square(4));',
         "Что выведет square(4)?", ["8", "16", "ошибку"], 1),
    ]),
    ("cpp", "C++", "🟣", [
        ("👋 Привет, C++!", "C++ — родственник C, но с классами.\nПечать — через std::cout из <iostream>.",
         '#include <iostream>\nint main() {\n    std::cout << "Привет, C++!";\n    return 0;\n}',
         "Чем печатают текст в C++?", ["printf", "std::cout", "print"], 1),
        ("🔢 Переменные", "auto сам выводит тип по значению.\nstd::string — строка текста.",
         'auto age = 15;\nstd::string name = "Аня";',
         "Что делает auto?", ["Создаёт класс", "Выводит тип сам", "Удаляет переменную"], 1),
        ("🔁 Циклы", "Обычный for как в C.\nА for по коллекции идёт по всем элементам подряд.",
         'for (int i = 0; i < 3; i++) {\n    std::cout << i;\n}',
         "Что напечатает цикл?", ["0 1 2", "1 2 3", "0123"], 0),
        ("🧩 Структуры и классы", "struct объединяет данные в один тип.\nОбъект Point хранит x и y вместе.",
         'struct Point { int x; int y; };\nPoint p = {3, 4};',
         "Сколько полей хранит Point?", ["Одно", "Два", "Много"], 1),
    ]),
    ("java", "Java", "☕", [
        ("👋 Привет, Java!", "Всё в Java — внутри класса.\nТочка входа: public static void main.",
         'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Привет, Java!");\n    }\n}',
         "Как называется точка входа в Java?", ["start()", "main()", "run()"], 1),
        ("🔢 Переменные", "Тип указывается всегда: int, String, double.\nString с большой буквы — это объект.",
         'int age = 15;\nString name = "Аня";',
         "Какое слово объявляет строку в Java?", ["string", "String", "str"], 1),
        ("🔁 Циклы", "for как в C: старт; условие; шаг.\nТело цикла — в фигурных скобках.",
         'for (int i = 1; i <= 3; i++) {\n    System.out.println(i);\n}',
         "Что напечатает цикл?", ["1 2 3", "0 1 2", "1 2"], 0),
        ("📦 Массивы", "Массив объявляют с типом и размером.\n.length — длина массива.",
         'int[] a = {10, 20, 30};\nSystem.out.println(a.length);',
         "Что выведет a.length?", ["2", "3", "30"], 1),
    ]),
    ("go", "Go", "🐹", [
        ("👋 Привет, Go!", "Каждая программа — package main.\nТочка входа: func main(), печать — fmt.Println.",
         'package main\nimport "fmt"\nfunc main() {\n    fmt.Println("Привет, Go!")\n}',
         "Как пишется точка входа в Go?", ["def main():", "func main()", "main() {"], 1),
        ("🔢 Переменные", ":= создаёт переменную в одно действие.\nТип выведется сам по значению.",
         'name := "Аня"\nage := 15',
         "Что значит знак := ?", ["Сравнить", "Создать переменную", "Присвоить ноль"], 1),
        ("🔁 Циклы", "В Go нет while — только for во всех видах.\nОн же считает, он же — пока условие.",
         'for i := 0; i < 3; i++ {\n    fmt.Println(i)\n}',
         "Что напечатает цикл?", ["0 1 2", "1 2 3", "0 1 2 3"], 0),
        ("🧩 Функции", "func, имя, параметры с типами, тип результата.\nreturn возвращает значение.",
         'func square(x int) int {\n    return x * x\n}',
         "Где в Go указан тип результата?", ["Перед func", "После параметров", "Нигде"], 1),
    ]),
    ("rust", "Rust", "🦀", [
        ("👋 Привет, Rust!", "Rust быстрый и безопасный.\nПечать — макрос println! с восклицательным знаком.",
         'fn main() {\n    println!("Привет, Rust!");\n}',
         "Что печатает текст в Rust?", ["print()", "println!()", "echo!()"], 1),
        ("🔢 Переменные: let mut", "По умолчанию переменные неизменны.\nmut разрешает менять значение.",
         'let mut x = 5;\nx = 6;',
         "Что будет без mut при x = 6?", ["Всё ок", "Ошибка компиляции", "x станет 5"], 1),
        ("🔀 Условия и циклы", "if — выражение, возвращает значение.\nloop крутится вечно, выход — break.",
         'let n = 7;\nif n > 10 {\n    println!("big");\n} else {\n    println!("small");\n}',
         "Что напечатает код?", ["big", "small", "ошибку"], 1),
    ]),
    ("swift", "Swift", "🦅", [
        ("👋 Привет, Swift!", "Swift — язык Apple для iPhone и Mac.\nПечать — просто print().",
         'print("Привет, Swift!")',
         "Чем отличается Swift от Python по скобкам?", ["Ничем", "В Swift нужны { }", "В Swift нет print"], 1),
        ("🔢 Переменные: let и var", "let — константа, var — меняемая.\nТип выводится сам.",
         'let pi = 3.14\nvar score = 0\nscore = 1',
         "Какую строку компилятор отклонит?", ["score = 1", "pi = 3", "var score = 0"], 1),
        ("🔁 Циклы", "for i in 1...3 — диапазон с троеточием.\nВыведет 1, 2, 3 по очереди.",
         'for i in 1...3 {\n    print(i)\n}',
         "Что напечатает цикл?", ["1 2 3", "0 1 2", "1...3"], 0),
    ]),
]
LESSONS = LANGS[0][3]  # уроки C (обратная совместимость)

def lang_by_id(lid: str):
    return next(l for l in LANGS if l[0] == lid)

def total_lessons() -> int:
    return sum(len(l[3]) for l in LANGS)

def check_code(code: str) -> list:
    """Подсказки по присланному коду. Чистая функция — тестируется без сети."""
    hints = []
    if "def " in code and "print(" in code:  # похоже на Python
        for line in code.splitlines():
            s = line.strip()
            if s.startswith("def ") and not s.endswith(":"):
                hints.append("После def ... нужны двоеточие `:` в строке: " + s)
        if "    " not in code and "\t" not in code and "\n" in code:
            hints.append("В Python тело функции/цикла выделяют отступом (пробелы), а не скобками.")
        return hints or ["✅ Python-код выглядит нормально: отступы и двоеточия на месте. Пробуй запустить!"]
    if "#include <stdio.h>" not in code and ("#" in code or "printf" in code or "int main" in code or ";" in code or not code.strip()):
        if "#include <stdio.h>" not in code:
            hints.append("Не хватает `#include <stdio.h>` — без него компилятор не знает printf/scanf.")
        if "main(" not in code:
            hints.append("Не хватает `int main(...)` — точки входа программы.")
    for stmt in code.replace("\n", " ").split(";"):
        s = stmt.strip()
        if any(k in s for k in ("printf(", "scanf(", "return")) and ")" in s and not s.endswith(")"):
            hints.append("Похоже, забыта точка с запятой `;` после: " + s[-40:])
            break
    if "scanf(" in code and "&" not in code.split("scanf(", 1)[-1].split(")", 1)[0]:
        hints.append("В scanf для обычной переменной пишут адрес: scanf(\"%d\", &n);")
    if code.count("(") != code.count(")"):
        hints.append("Скобки не сходятся: открой редактор и посчитай `(` и `)`.")
    if code.count("{") != code.count("}"):
        hints.append("Фигурные скобки не сходятся: каждой `{` нужна пара `}`.")
    return hints or ["✅ База на месте: скобки сходятся, ошибки не видно. Дальше — пробуй запускать в компиляторе!"]

def score_answer(total: int, correct: bool) -> int:
    return total + (1 if correct else 0)

# ---------- самотесты (без токена и сети) ----------
def selftest() -> int:
    assert len(LANGS) >= 8
    for _lid, _n, _e, lessons in LANGS:
        assert len(lessons) >= 3
        for t in lessons:
            assert len(t) == 6 and t[5] < len(t[4]) and t[2] and t[3]
    assert check_code('#include <stdio.h>\nint main(void){ printf("hi"); return 0; }')[0].startswith("✅")
    assert check_code('def f(x)\nprint(f(1))')[0].startswith("После def")
    assert score_answer(3, True) == 4 and score_answer(3, False) == 3
    print(f"selftest OK: языков={len(LANGS)}, уроков всего={total_lessons()}, check_code и счёт — ок")
    return 0

def start_webapp(progress: dict):
    """Раздаёт webapp/ + /api/progress, /api/lessons, /lessons.js в отдельном потоке."""
    if os.getenv("WEBAPP", "1") == "0" or not WEBAPP_DIR.is_dir():
        return None
    port = int(os.getenv("WEBAPP_PORT", "8080"))

    def prog_json(uid):
        p = progress.get(uid, {"done": set(), "score": 0})
        done = {}
        for lid, i in p["done"]:
            done.setdefault(lid, []).append(i)
        return {"done": {k: sorted(v) for k, v in done.items()}, "score": p["score"]}

    def langs_json():
        return [{"id": lid, "name": n, "emoji": e, "lessons": [list(t) for t in ls]} for lid, n, e, ls in LANGS]

    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, body: bytes, ctype: str):
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            if u.path == "/api/lessons":
                return self._send(json.dumps(langs_json(), ensure_ascii=False).encode(), "application/json; charset=utf-8")
            if u.path == "/lessons.js":
                body = ("window.LANGS=" + json.dumps(langs_json(), ensure_ascii=False) + ";").encode()
                return self._send(body, "application/javascript; charset=utf-8")
            if u.path == "/api/progress":
                try:
                    uid = int(urllib.parse.parse_qs(u.query).get("id", ["0"])[0])
                except ValueError:
                    uid = 0
                return self._send(json.dumps(prog_json(uid), ensure_ascii=False).encode(), "application/json; charset=utf-8")
            return super().do_GET()

    try:
        srv = ThreadingHTTPServer(("0.0.0.0", port), functools.partial(Handler, directory=str(WEBAPP_DIR)))
    except OSError as e:
        print("⚠️ Web App сервер не стартовал (порт занят?):", e)
        return None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"🌐 Web App: http://127.0.0.1:{port}/", flush=True)
    return srv

# ---------- Telegram-часть (импорт ленивый: тестам telebot не нужен) ----------
def main() -> None:
    import telebot
    from telebot import types

    bot = telebot.TeleBot(load_keys())
    progress = {}  # uid -> {"done": set[(lang_id, idx)], "score": int}
    webapp_url = os.getenv("WEBAPP_URL", "").strip() or f"http://127.0.0.1:{os.getenv('WEBAPP_PORT', '8080')}/"

    def prog(uid):
        return progress.setdefault(uid, {"done": set(), "score": 0})

    # --- только inline-кнопки под сообщением ---
    B = types.InlineKeyboardButton
    MENU_TEXT = "👋 Привет! Я учу программированию: C, Python, JS, C++, Java, Go, Rust и Swift — коротко, по кнопкам и с тестами.\n\n👇 Выбери, что делать:"

    def menu_kb():
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(B("🌍 Языки", callback_data="langs"), B("🧪 Тест", callback_data="quiz"))
        kb.add(B("🏆 Прогресс", callback_data="progress"), B("▶️ След. урок", callback_data="next"))
        kb.add(B("📊 Мой прогресс · Web App", web_app=types.WebAppInfo(url=webapp_url)))
        return kb

    def nav_kb(*btns):
        kb = types.InlineKeyboardMarkup(row_width=2)
        kb.add(*btns)
        return kb

    def lang_done(uid, lid):
        return sorted(i for (l, i) in prog(uid)["done"] if l == lid)

    def lesson_text(lid, i):
        _id, name, emoji, lessons = lang_by_id(lid)
        t, theory, code, q, _opts, _ = lessons[i]
        return f"{emoji} {name} · {t}  ({i+1}/{len(lessons)})\n\n{theory}\n\n```\n{code}\n```\n\n🧪 Проверка: {q}"

    def quiz_kb(lid, i):
        kb = types.InlineKeyboardMarkup(row_width=1)
        for j, opt in enumerate(lang_by_id(lid)[3][i][4]):
            kb.add(B(opt, callback_data=f"ans_{lid}_{i}_{j}"))
        kb.row(B("📚 К урокам", callback_data=f"lang_{lid}"), B("🏠 Меню", callback_data="menu"))
        return kb

    def langs_kb(uid, mode="lang"):
        kb = types.InlineKeyboardMarkup(row_width=1)
        for lid, name, emoji, lessons in LANGS:
            kb.add(B(f"{emoji} {name} — {len(lang_done(uid, lid))}/{len(lessons)}", callback_data=f"{mode}_{lid}"))
        kb.row(B("🏠 Меню", callback_data="menu"))
        return kb

    def lessons_kb(uid, lid):
        _id, name, emoji, lessons = lang_by_id(lid)
        done = set(lang_done(uid, lid))
        kb = types.InlineKeyboardMarkup(row_width=1)
        for i, l in enumerate(lessons):
            kb.add(B(("✅ " if i in done else "") + l[0], callback_data=f"lesson_{lid}_{i}"))
        kb.row(B("🧪 Тест по языку", callback_data=f"quizlang_{lid}"), B("🌍 Языки", callback_data="langs"))
        kb.row(B("🏠 Меню", callback_data="menu"))
        return kb

    def first_todo(uid, lid=None):
        p_done = prog(uid)["done"]
        for _lid, _n, _e, lessons in ([lang_by_id(lid)] if lid else LANGS):
            for i in range(len(lessons)):
                if (_lid, i) not in p_done:
                    return _lid, i
        return None

    def edit(c, text, kb=None):
        try:
            bot.edit_message_text(text, chat_id=c.message.chat.id, message_id=c.message.message_id,
                                  parse_mode="Markdown", reply_markup=kb)
        except Exception:
            bot.send_message(c.message.chat.id, text, parse_mode="Markdown", reply_markup=kb)

    def edit_media(c, lid, i, caption, kb):
        try:
            with open(ASSETS / f"{lid}_{i+1}.png", "rb") as f:
                media = types.InputMediaPhoto(media=f, caption=caption, parse_mode="Markdown")
            bot.edit_message_media(chat_id=c.message.chat.id, message_id=c.message.message_id,
                                   media=media, reply_markup=kb)
        except Exception:
            edit(c, caption, kb)

    @bot.message_handler(commands=["start", "menu"])
    def start(m):
        try:
            with open(ASSETS / "menu.png", "rb") as f:
                bot.send_photo(m.chat.id, f, caption=MENU_TEXT, reply_markup=menu_kb())
        except Exception:
            bot.send_message(m.chat.id, MENU_TEXT, reply_markup=menu_kb())

    @bot.callback_query_handler(func=lambda c: True)
    def on_click(c):
        d, uid = c.data, c.from_user.id
        if d.startswith("ans_"):
            _, lid, i, j = d.split("_"); i, j = int(i), int(j)
            if j == lang_by_id(lid)[3][i][5]:
                p = prog(uid)
                p["score"] = score_answer(p["score"], True)
                p["done"].add((lid, i))
                bot.answer_callback_query(c.id, "✅ Верно! +1 балл")
                nxt = i + 1
                has_next = nxt < len(lang_by_id(lid)[3])
                kb = nav_kb(
                    B(f"▶️ След. урок · {lang_by_id(lid)[1]}" if has_next else "🌍 К языкам",
                      callback_data=f"lesson_{lid}_{nxt}" if has_next else "langs"),
                    B("📚 К урокам", callback_data=f"lang_{lid}"), B("🏠 Меню", callback_data="menu"))
                edit_media(c, lid, i, f"✅ Верно! +1 балл ⭐\n\n{lesson_text(lid, i)}", kb)
            else:
                bot.answer_callback_query(c.id, "❌ Не то. Подумай ещё!", show_alert=True)
            return
        bot.answer_callback_query(c.id)
        if d == "menu":
            try:
                with open(ASSETS / "menu.png", "rb") as f:
                    media = types.InputMediaPhoto(media=f, caption=MENU_TEXT, parse_mode="Markdown")
                bot.edit_message_media(chat_id=c.message.chat.id, message_id=c.message.message_id,
                                       media=media, reply_markup=menu_kb())
            except Exception:
                edit(c, MENU_TEXT, menu_kb())
        elif d == "langs":
            edit(c, "🌍 **Языки программирования** — выбери язык:", langs_kb(uid))
        elif d == "quiz":
            edit(c, "🧪 По какому языку тест? Выбери:", langs_kb(uid, mode="quizlang"))
        elif d.startswith("quizlang_"):
            lid = d.split("_", 1)[1]
            todo = first_todo(uid, lid)
            i = todo[1] if todo else 0
            edit(c, f"🧪 **Тест** · {lang_by_id(lid)[1]}\n\n{lang_by_id(lid)[3][i][3]}", quiz_kb(lid, i))
        elif d.startswith("lang_"):
            lid = d.split("_", 1)[1]
            edit(c, f"{lang_by_id(lid)[2]} **{lang_by_id(lid)[1]}** — выбери урок:", lessons_kb(uid, lid))
        elif d.startswith("lesson_"):
            _, lid, i = d.split("_"); i = int(i)
            edit_media(c, lid, i, lesson_text(lid, i), quiz_kb(lid, i))
        elif d == "next":
            todo = first_todo(uid)
            if todo is None:
                edit(c, "🎉 Все уроки всех языков пройдены! Повтори любой в разделе 🌍 Языки.", menu_kb())
            else:
                lid, i = todo
                edit_media(c, lid, i, lesson_text(lid, i), quiz_kb(lid, i))
        elif d == "progress":
            p = prog(uid)
            lines = "\n".join(f"{e} {n}: {len(lang_done(uid, lid))}/{len(ls)}" for lid, n, e, ls in LANGS)
            edit(c, f"🏆 **Твой прогресс**\n\n{lines}\n\n⭐ Баллы за тесты: {p['score']}\n✅ Всего уроков: {len(p['done'])}/{total_lessons()}",
                 nav_kb(B("🌍 К языкам", callback_data="langs"), B("🏠 Меню", callback_data="menu")))

    @bot.message_handler(content_types=["text"])
    def on_text(m):  # всё остальное считаем присланным кодом ученика
        hints = check_code(m.text)
        bot.reply_to(m, "🔍 Проверил твой код:\n" + "\n".join("• " + h for h in hints) + "\n\n👇 Меню:", reply_markup=menu_kb())

    start_webapp(progress)
    print("🚀 Школа программирования запущена. Языков:", len(LANGS), "Уроков:", total_lessons(), flush=True)
    bot.infinity_polling(timeout=20, long_polling_timeout=20)

if __name__ == "__main__":
    raise SystemExit(selftest() if "--selftest" in sys.argv else main())
