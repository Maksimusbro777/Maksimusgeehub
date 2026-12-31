"""SQLite-профиль пользователя: анкета для ИИ, прогресс уроков, XP, провайдер, Premium, экраны."""
import sqlite3
import time

import config

_conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
_conn.row_factory = sqlite3.Row
_conn.executescript(
    """
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT DEFAULT '',
        name TEXT DEFAULT '',
        info TEXT DEFAULT '',           -- свободное описание себя для нейросети
        level TEXT DEFAULT 'beginner',  -- beginner | middle | advanced
        goal TEXT DEFAULT '',
        provider TEXT DEFAULT 'auto',
        xp INTEGER DEFAULT 0,
        updated TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS progress (
        user_id INTEGER,
        lang TEXT,
        lesson INTEGER,
        done INTEGER DEFAULT 1,
        PRIMARY KEY (user_id, lang, lesson)
    );
    CREATE TABLE IF NOT EXISTS quiz (
        user_id INTEGER,
        lang TEXT,
        question INTEGER,
        correct INTEGER DEFAULT 0,
        PRIMARY KEY (user_id, lang, question)
    );
    CREATE TABLE IF NOT EXISTS usage (
        user_id INTEGER,
        day TEXT,
        kind TEXT,
        cnt INTEGER DEFAULT 0,
        PRIMARY KEY (user_id, day, kind)
    );
    CREATE TABLE IF NOT EXISTS screens (
        chat_id INTEGER PRIMARY KEY,
        msg_id INTEGER,
        photo INTEGER DEFAULT 0
    );
    """
)
_conn.commit()

# Миграция: premium_until в users (если БД старая)
_cols = [r["name"] for r in _conn.execute("PRAGMA table_info(users)").fetchall()]
if "premium_until" not in _cols:
    _conn.execute("ALTER TABLE users ADD COLUMN premium_until INTEGER DEFAULT 0")
    _conn.commit()


# ---------- Premium (подписка за Telegram Stars, хранится в БД) ----------
PREMIUM_DAYS = 30
FREE_LIMITS = {"ai": 15, "code": 5}  # в день для бесплатных


def is_premium(user):
    return bool(user) and int(user.get("premium_until") or 0) > int(time.time())


def extend_premium(user_id, days=PREMIUM_DAYS, username=""):
    get_user(user_id, username)
    cur = int(_conn.execute(
        "SELECT premium_until FROM users WHERE user_id=?", (user_id,)
    ).fetchone()["premium_until"] or 0)
    until = max(cur, int(time.time())) + days * 86400
    _conn.execute("UPDATE users SET premium_until=? WHERE user_id=?", (until, user_id))
    _conn.commit()
    return until


def premium_until(user_id):
    get_user(user_id)
    return int(_conn.execute(
        "SELECT premium_until FROM users WHERE user_id=?", (user_id,)
    ).fetchone()["premium_until"] or 0)


# ---------- Дневные лимиты бесплатного тарифа ----------
def _today():
    return time.strftime("%Y-%m-%d", time.localtime())


def usage_get(user_id, kind):
    row = _conn.execute(
        "SELECT cnt FROM usage WHERE user_id=? AND day=? AND kind=?",
        (user_id, _today(), kind),
    ).fetchone()
    return int(row["cnt"]) if row else 0


def usage_check_and_inc(user_id, kind, username=""):
    """True если запрос разрешён (и счётчик увеличен). Premium — без лимита."""
    u = get_user(user_id, username)
    if is_premium(u):
        return True
    limit = FREE_LIMITS.get(kind, 10 ** 9)
    if usage_get(user_id, kind) >= limit:
        return False
    _conn.execute(
        "INSERT INTO usage(user_id, day, kind, cnt) VALUES(?,?,?,1) "
        "ON CONFLICT(user_id, day, kind) DO UPDATE SET cnt=cnt+1",
        (user_id, _today(), kind),
    )
    _conn.commit()
    return True


def usage_left(user_id, kind):
    u = get_user(user_id)
    if is_premium(u):
        return None  # безлимит
    return max(0, FREE_LIMITS.get(kind, 0) - usage_get(user_id, kind))


# ---------- Экраны бота: один экран на чат, переживает перезапуск ----------
def get_screen(chat_id):
    row = _conn.execute("SELECT msg_id, photo FROM screens WHERE chat_id=?", (chat_id,)).fetchone()
    if row:
        return {"id": int(row["msg_id"]), "photo": bool(row["photo"])}
    return None


def set_screen(chat_id, msg_id, photo):
    _conn.execute(
        "INSERT INTO screens(chat_id, msg_id, photo) VALUES(?,?,?) "
        "ON CONFLICT(chat_id) DO UPDATE SET msg_id=excluded.msg_id, photo=excluded.photo",
        (chat_id, int(msg_id), 1 if photo else 0),
    )
    _conn.commit()


def clear_screen(chat_id):
    _conn.execute("DELETE FROM screens WHERE chat_id=?", (chat_id,))
    _conn.commit()


def get_user(user_id, username=""):
    _conn.execute(
        "INSERT OR IGNORE INTO users(user_id, username) VALUES(?,?)",
        (user_id, username or ""),
    )
    _conn.commit()
    return dict(_conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone())


def set_field(user_id, field, value):
    allowed = {"name", "info", "level", "goal", "provider", "username"}
    if field not in allowed:
        return
    _conn.execute(f"UPDATE users SET {field}=? WHERE user_id=?", (value, user_id))
    _conn.commit()


def add_xp(user_id, xp, username=""):
    get_user(user_id, username)
    _conn.execute("UPDATE users SET xp=xp+? WHERE user_id=?", (xp, user_id))
    _conn.commit()


def mark_lesson(user_id, lang, lesson_idx, username=""):
    get_user(user_id, username)
    cur = _conn.execute(
        "SELECT done FROM progress WHERE user_id=? AND lang=? AND lesson=?",
        (user_id, lang, lesson_idx),
    ).fetchone()
    if not cur:
        _conn.execute(
            "INSERT INTO progress(user_id, lang, lesson) VALUES(?,?,?)",
            (user_id, lang, lesson_idx),
        )
        _conn.commit()
        add_xp(user_id, 10, username)
        return True
    return False


def mark_quiz(user_id, lang, q_idx, correct, username=""):
    """Записываем только первый ответ на вопрос; возвращаем (уже_был, верно)."""
    get_user(user_id, username)
    cur = _conn.execute(
        "SELECT correct FROM quiz WHERE user_id=? AND lang=? AND question=?",
        (user_id, lang, q_idx),
    ).fetchone()
    if cur:
        return True, bool(cur["correct"])
    _conn.execute(
        "INSERT INTO quiz(user_id, lang, question, correct) VALUES(?,?,?,?)",
        (user_id, lang, q_idx, 1 if correct else 0),
    )
    _conn.commit()
    if correct:
        add_xp(user_id, 15, username)
    return False, correct


def stats(user_id, lang_id=None, total_lessons=None):
    get_user(user_id)
    u = dict(_conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone())
    if lang_id:
        done = _conn.execute(
            "SELECT COUNT(*) c FROM progress WHERE user_id=? AND lang=?",
            (user_id, lang_id),
        ).fetchone()["c"]
        q_all = _conn.execute(
            "SELECT COUNT(*) c, COALESCE(SUM(correct),0) ok FROM quiz WHERE user_id=? AND lang=?",
            (user_id, lang_id),
        ).fetchone()
        return {"done_lessons": done, "total_lessons": total_lessons or 0,
                "quiz_total": q_all["c"], "quiz_ok": int(q_all["ok"]), "user": u}
    total_done = _conn.execute(
        "SELECT COUNT(*) c FROM progress WHERE user_id=?", (user_id,)
    ).fetchone()["c"]
    q_all = _conn.execute(
        "SELECT COUNT(*) c, COALESCE(SUM(correct),0) ok FROM quiz WHERE user_id=?",
        (user_id,),
    ).fetchone()
    return {"done_lessons": total_done, "quiz_total": q_all["c"],
            "quiz_ok": int(q_all["ok"]), "user": u}


def profile_for_ai(user_id):
    """Короткая выжимка о пользователе — подмешивается в системный промпт."""
    u = get_user(user_id)
    bits = []
    if u.get("name"):
        bits.append(f"Имя пользователя: {u['name']}")
    if u.get("level"):
        bits.append(f"Уровень: {u['level']}")
    if u.get("goal"):
        bits.append(f"Цель обучения: {u['goal']}")
    if u.get("info"):
        bits.append(f"О себе: {u['info']}")
    return " ".join(bits)
