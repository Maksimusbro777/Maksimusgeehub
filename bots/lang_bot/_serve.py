#!/usr/bin/env python3
"""Статика WebApp + API одной нитью (потоки нельзя — proot на этом телефоне падает).

API (initData Telegram валидируется по HMAC с BOT_TOKEN):
  GET  /api/lessons            уроки/тесты из lessons.py (JSON, кэш в браузере)
  GET  /api/me                 профиль по подписанному initData: id, username, xp, premium, прогресс
  GET  /api/news?cat=ru|world|tech
  POST /api/profile  {name,goal,info,level}
  POST /api/ai       {text}     -> {text, provider, model}
  POST /api/code     {code}     -> {html}
  POST /api/progress {lang,lesson} / POST /api/quiz {lang,question,correct}
  POST /api/premium  -> {link} ссылка оплаты 50 XTR (createInvoiceLink)
"""
import hashlib
import hmac
import http.server
import json
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
WEBAPP_DIR = os.path.join(HERE, "webapp")
sys.path.insert(0, HERE)

import config  # noqa: E402
import lessons as L  # noqa: E402
import providers  # noqa: E402
import store  # noqa: E402
import codecheck  # noqa: E402
import news as news_mod  # noqa: E402
import requests  # noqa: E402

os.chdir(WEBAPP_DIR)


def validate_initdata(raw):
    """Проверка подписи Telegram WebApp initData. Возвращает user dict или None."""
    if not raw or not config.BOT_TOKEN:
        return None
    try:
        pairs = dict(urllib.parse.parse_qsl(raw, keep_blank_values=True))
        given_hash = pairs.pop("hash", "")
        if not given_hash:
            return None
        data_check = "\n".join(f"{k}={pairs[k]}" for k in sorted(pairs))
        secret = hmac.new(b"WebAppData", config.BOT_TOKEN.encode(), hashlib.sha256).digest()
        calc = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc, given_hash):
            return None
        return json.loads(pairs.get("user") or "{}")
    except Exception:
        return None


def shade(hex_color, factor=0.45):
    h = (hex_color or "#888888").lstrip("#")
    try:
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return "#%02x%02x%02x" % (int(r * factor), int(g * factor), int(b * factor))
    except Exception:
        return "#555555"


def lessons_json():
    out = []
    for lid in L.ORDER:
        lang = L.get(lid)
        out.append({
            "id": lid, "name": lang["name"], "mono": lang["mono"],
            "c1": lang["color"], "c2": shade(lang["color"]),
            "tag": lang["tagline"],
            "lessons": [
                {"t": x["title"], "x": x["text"], "code": x["code"], "premium": bool(x.get("premium"))}
                for x in lang["lessons"]
            ],
            "quiz": [
                {"q": q["q"], "o": q["options"], "a": q["correct"], "w": q["why"]}
                for q in lang["quiz"]
            ],
        })
    return out


class Handler(http.server.SimpleHTTPRequestHandler):
    # --- helpers ---
    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body_json(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0:
                return {}
            return json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception:
            return {}

    def _tg_user(self, body=None):
        raw = self.headers.get("X-Telegram-Init-Data") or ""
        if not raw and body:
            raw = body.get("initData") or ""
        return validate_initdata(raw)

    def end_headers(self):
        # Кэш для картинок (WebApp открывается часто), HTML — всегда свежий
        if self.path.endswith(".png"):
            self.send_header("Cache-Control", "public, max-age=86400")
        elif self.path.endswith((".html", "/")):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    # --- GET ---
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path == "/api/lessons":
            return self._json(lessons_json())
        if path == "/api/me":
            user = self._tg_user()
            if not user or not user.get("id"):
                return self._json({"error": "unauthorized"}, 401)
            uid = int(user["id"])
            u = store.get_user(uid, user.get("username") or "")
            progress = {}
            for row in store._conn.execute(
                    "SELECT lang, lesson FROM progress WHERE user_id=?", (uid,)).fetchall():
                progress.setdefault(row["lang"], []).append(int(row["lesson"]))
            quiz = {}
            for row in store._conn.execute(
                    "SELECT lang, question FROM quiz WHERE user_id=? AND correct=1", (uid,)).fetchall():
                quiz.setdefault(row["lang"], []).append(int(row["question"]))
            return self._json({
                "id": uid, "username": user.get("username") or "",
                "first_name": user.get("first_name") or "",
                "profile": {"name": u.get("name") or "", "goal": u.get("goal") or "",
                            "info": u.get("info") or "", "level": u.get("level") or "beginner"},
                "xp": int(u.get("xp") or 0),
                "premium": {"active": store.is_premium(u),
                            "until": int(u.get("premium_until") or 0)},
                "progress": progress, "quiz": quiz,
            })
        if path == "/api/news":
            cat = (urllib.parse.parse_qs(parsed.query).get("cat") or ["ru"])[0]
            if cat not in news_mod.CATEGORIES:
                cat = "ru"
            return self._json({"html": news_mod.get_news(cat, per_source=3)})
        return super().do_GET()

    # --- POST ---
    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        body = self._body_json()
        user = self._tg_user(body)
        uid = int(user["id"]) if user and user.get("id") else 0  # 0 = гость (ИИ/код/новости)
        username = (user.get("username") or "") if user else ""

        if path == "/api/profile":
            if not uid:
                return self._json({"error": "unauthorized"}, 401)
            store.get_user(uid, username)
            for field in ("name", "goal", "info", "level"):
                if body.get(field) is not None:
                    store.set_field(uid, field, str(body[field])[:500])
            return self._json({"ok": True})

        if path == "/api/progress":
            if not uid:
                return self._json({"error": "unauthorized"}, 401)
            lid, idx = str(body.get("lang") or ""), int(body.get("lesson") or 0)
            lang = L.get(lid)
            if not lang or idx < 0 or idx >= len(lang["lessons"]):
                return self._json({"error": "bad lesson"}, 400)
            if lang["lessons"][idx].get("premium") and not store.is_premium(store.get_user(uid, username)):
                return self._json({"error": "premium", "message": "Урок доступен с Premium за 50⭐"}, 403)
            store.mark_lesson(uid, lid, idx, username)
            return self._json({"ok": True, "xp": int(store.get_user(uid)["xp"])})

        if path == "/api/quiz":
            if not uid:
                return self._json({"error": "unauthorized"}, 401)
            lid = str(body.get("lang") or "")
            q, correct = int(body.get("question") or 0), bool(body.get("correct"))
            already, was = store.mark_quiz(uid, lid, q, correct, username)
            return self._json({"ok": True, "already": already, "correct": was if already else correct,
                               "xp": int(store.get_user(uid)["xp"])})

        if path == "/api/ai":
            text = str(body.get("text") or "")[:3000].strip()
            if not text:
                return self._json({"error": "empty"}, 400)
            if uid and not store.usage_check_and_inc(uid, "ai", username):
                return self._json({"error": "🌠️ Дневной лимит ИИ исчерпан (15/день бесплатно). Premium — 50⭐ безлимит."}, 429)
            if not uid and not store.usage_check_and_inc(0, "ai"):
                return self._json({"error": "🌠️ Гостевой лимит ИИ на сегодня исчерпан."}, 429)
            u = store.get_user(uid, username) if uid else {}
            profile = store.profile_for_ai(uid) if uid else ""
            system = ("Ты — репетитор по программированию в LangBot WebApp. Отвечаешь на русском, "
                      "понятно, с короткими примерами кода. "
                      + (f"Данные ученика: {profile}" if profile else ""))
            reply, provider, model = providers.ask(text, system=system, prefer=u.get("provider") if uid else None)
            if not reply:
                return self._json({"error": "ИИ сейчас недоступен, попробуй позже."}, 503)
            return self._json({"text": reply, "provider": provider, "model": model})

        if path == "/api/code":
            code = str(body.get("code") or "")[:6000].strip()
            if not code:
                return self._json({"error": "empty"}, 400)
            if uid and not store.usage_check_and_inc(uid, "code", username):
                return self._json({"error": "⚠️ Дневной лимит проверки кода исчерпан (5/день бесплатно). Premium — 50⭐ безлимит."}, 429)
            html_text = codecheck.check_code(uid or 0, code) if uid else codecheck.check_code(0, code)
            return self._json({"html": html_text})

        if path == "/api/premium":
            if not uid:
                return self._json({"error": "unauthorized"}, 401)
            try:
                r = requests.post(
                    f"https://api.telegram.org/bot{config.BOT_TOKEN}/createInvoiceLink",
                    json={
                        "title": "LangBot Premium",
                        "description": "Уроки 5-8 по всем языкам, безлимит ИИ и проверки кода на 30 дней.",
                        "payload": f"premium:{uid}",
                        "provider_token": "",
                        "currency": "XTR",
                        "prices": [{"label": "Premium · 30 дней", "amount": 50}],
                    },
                    timeout=20,
                )
                data = r.json()
                if data.get("ok") and data.get("result"):
                    return self._json({"link": data["result"]})
                return self._json({"error": str(data)[:300]}, 502)
            except Exception as e:
                return self._json({"error": str(e)[:300]}, 502)

        return self._json({"error": "not found"}, 404)


if __name__ == "__main__":
    print("Serving WebApp + API on 127.0.0.1:8080 (single-thread)", flush=True)
    http.server.HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
