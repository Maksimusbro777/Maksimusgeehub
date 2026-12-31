"""Тесты основы GeekHub. Только стандартная библиотека, сеть и боты не нужны.

Запуск из корня GeekHub:  python3 -m unittest discover -s tests -v
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import geekhub
from core.registry import enabled_modules, load_registry, main_module


def write_module(root, dirname, filename, code, **manifest_extra):
    folder = root / dirname
    folder.mkdir(parents=True, exist_ok=True)
    (folder / filename).write_text(code, encoding="utf-8")
    manifest = {"name": dirname, "entry": filename}
    manifest.update(manifest_extra)
    (folder / "manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    return folder


class RegistryTest(unittest.TestCase):
    def test_main_first_and_broken_module_does_not_break_others(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_module(root, "extra_mod", "main.py", "x = 1\n", status="extra", enabled=True)
            write_module(root, "main_mod", "main.py", "x = 2\n", status="main", enabled=True)
            write_module(root, "broken_mod", "main.py", "x = 3\n", status="extra", enabled=True)
            # У broken_mod нет точки входа: ядро должно записать ошибку, а не упасть.
            (root / "broken_mod" / "main.py").unlink()

            mods, errs = load_registry(root)
            on = enabled_modules(mods)
            self.assertEqual([m["name"] for m in on], ["main_mod", "extra_mod"])
            self.assertEqual(main_module(mods)["name"], "main_mod")
            self.assertTrue(any("broken_mod" in e for e in errs))

    def test_disabled_module_is_not_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_module(root, "off_mod", "main.py", "x = 1\n", status="extra", enabled=False)
            mods, _errs = load_registry(root)
            self.assertEqual(enabled_modules(mods), [])


class CheckTest(unittest.TestCase):
    def test_check_detects_syntax_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_module(root, "bad_mod", "main.py", "def broken(:\n", status="main", enabled=True)
            ok, lines = geekhub.check(root)
            self.assertFalse(ok)
            self.assertTrue(any("bad_mod" in line for line in lines))

    def test_check_passes_on_valid_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_module(root, "good_mod", "main.py", "x = 1\n", status="main", enabled=True)
            ok, _lines = geekhub.check(root)
            self.assertTrue(ok)


class CreateModuleTest(unittest.TestCase):
    def make_template(self, root, subdir="module"):
        tpl = root / "templates" / subdir
        tpl.mkdir(parents=True)
        (tpl / "manifest.json").write_text(
            json.dumps({"name": "module_template", "entry": "main.py", "enabled": False}),
            encoding="utf-8",
        )
        (tpl / "main.py").write_text("print('hi')\n", encoding="utf-8")

    def test_new_module_from_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_template(root)
            dest = geekhub.create_module(root, "my_bot", kind="bot", title="Мой бот")
            self.assertEqual(dest, root / "bots" / "my_bot")
            manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["name"], "my_bot")
            self.assertEqual(manifest["title"], "Мой бот")
            self.assertTrue(manifest["enabled"])
            self.assertTrue((dest / ".env.example").is_file())
            # Существующую папку не перезаписываем.
            with self.assertRaises(FileExistsError):
                geekhub.create_module(root, "my_bot")

    def test_new_function_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_template(root, "function")
            dest = geekhub.create_module(root, "utils_lib", kind="function")
            self.assertEqual(dest, root / "functions" / "utils_lib")
            manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["name"], "utils_lib")
            self.assertEqual(manifest["kind"], "function")
            self.assertTrue(manifest["enabled"])

    def test_bad_name_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_template(root)
            with self.assertRaises(ValueError):
                geekhub.create_module(root, "1bad-name!")


if __name__ == "__main__":
    unittest.main()
