import unittest
import c_teach_bot as c


class TestTeachBot(unittest.TestCase):
    def test_languages_shape(self):
        self.assertGreaterEqual(len(c.LANGS), 8)
        ids = [l[0] for l in c.LANGS]
        self.assertEqual(len(ids), len(set(ids)))
        for lid, name, emoji, lessons in c.LANGS:
            self.assertTrue(lid and name and emoji)
            self.assertGreaterEqual(len(lessons), 3)
            for title, theory, code, q, opts, correct in lessons:
                self.assertTrue(title and theory and code and q)
                self.assertIn(correct, range(len(opts)))
        self.assertGreaterEqual(c.total_lessons(), 30)
        self.assertEqual(c.LANGS[0][0], "c")
        self.assertEqual(len(c.LESSONS), 8)  # уроки C сохранены

    def test_check_code_good(self):
        good = '#include <stdio.h>\nint main(void){ printf("hi"); return 0; }'
        self.assertTrue(c.check_code(good)[0].startswith("✅"))

    def test_check_code_hints(self):
        self.assertTrue(any("stdio.h" in h for h in c.check_code("int main(){}")))
        self.assertTrue(any(";" in h for h in c.check_code('#include <stdio.h>\nint main(void){ printf("x") }')))
        self.assertTrue(any("&n" in h or "адрес" in h for h in c.check_code('#include <stdio.h>\nint main(void){int n; scanf("%d", n);}')))
        self.assertTrue(any("После def" in h for h in c.check_code('def f(x)\nprint(f(1))')))

    def test_score(self):
        self.assertEqual(c.score_answer(3, True), 4)
        self.assertEqual(c.score_answer(3, False), 3)

    def test_selftest(self):
        self.assertEqual(c.selftest(), 0)

    def test_gen_png(self):
        import tempfile
        from pathlib import Path
        import gen_c_images as g
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.png"
            cv = g.render_lesson(0, 0)
            g.save_png(p, cv.w, cv.h, cv.pix)
            data = p.read_bytes()
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertGreater(len(data), 1000)
            self.assertEqual((cv.w, cv.h), (900, 500))
            self.assertEqual((g.render_menu().w, g.render_menu().h), (1000, 560))
            self.assertEqual(len(g.LANG_META), len(c.LANGS))

    def test_webapp_and_bot_source(self):
        from pathlib import Path
        here = Path(__file__).resolve().parent
        html = (here / "webapp" / "index.html").read_text(encoding="utf-8")
        for needle in ("telegram-web-app.js", "Material+Symbols+Rounded", "material-symbols-rounded",
                       "localStorage", "assets/menu.png", "/api/progress", "/lessons.js",
                       "@keyframes", "confetti", "ripple", "morph"):
            self.assertIn(needle, html)
        src = (here / "c_teach_bot.py").read_text(encoding="utf-8")
        for needle in ("InlineKeyboardMarkup", "WebAppInfo", "web_app=", "send_photo",
                       "edit_message_media", "InputMediaPhoto", "start_webapp",
                       "quizlang_", "lang_done", "lessons.js"):
            self.assertIn(needle, src)
        self.assertNotIn("ReplyKeyboardMarkup", src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
