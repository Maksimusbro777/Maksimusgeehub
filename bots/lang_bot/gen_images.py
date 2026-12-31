#!/usr/bin/env python3
"""Генерация картинок кодом (чистый stdlib, БЕЗ Pillow): PNG 900x500.

На каждой: градиент, окно кода, сквиркл-иконка с монограммой языка,
НАЗВАНИЕ раздела (bitmap-шрифт 5x7, латиница) и точки прогресса.

Запуск:  python3 gen_images.py   ->  assets/*.png  (bot + webapp/assets)
Старые PNG из GeekHub тоже подходят боту, этот скрипт добавляет текст и kotlin/sql.
"""
import math
import random
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"

# id -> (имя на картинке, монограмма, верх, низ, акцент, [EN-заголовки уроков])
META = [
    ("python", "PYTHON", "Py", (55, 118, 171), (18, 48, 88), (255, 213, 74),
     ["VARIABLES", "LISTS AND LOOPS", "FUNCTIONS", "DICTS AND CLASSES"]),
    ("javascript", "JAVASCRIPT", "JS", (232, 185, 0), (110, 80, 0), (255, 241, 160),
     ["LET AND CONST", "ARROW FUNCTIONS", "ARRAYS AND MAP", "DOM EVENTS"]),
    ("java", "JAVA", "Ja", (231, 111, 0), (94, 36, 4), (255, 205, 180),
     ["CLASS AND MAIN", "TYPES", "LOOPS", "OBJECTS"]),
    ("c", "C", "C", (92, 141, 188), (30, 55, 90), (200, 225, 255),
     ["FIRST PROGRAM", "TYPES", "LOOPS", "POINTERS"]),
    ("cpp", "C++", "C+", (0, 89, 156), (8, 30, 70), (190, 220, 255),
     ["HELLO WORLD", "REFERENCES", "CLASSES", "VECTOR"]),
    ("go", "GO", "Go", (0, 173, 216), (0, 70, 95), (178, 240, 245),
     ["HELLO GO", "SHORT DECL", "FUNCTIONS", "GOROUTINES"]),
    ("rust", "RUST", "Rs", (222, 165, 132), (110, 45, 15), (255, 224, 200),
     ["LET AND MUT", "OWNERSHIP", "MATCH", "RESULT"]),
    ("swift", "SWIFT", "Sw", (240, 81, 56), (110, 22, 60), (255, 205, 190),
     ["LET AND VAR", "STRINGS", "OPTIONALS", "SWIFTUI"]),
    ("kotlin", "KOTLIN", "Kt", (127, 82, 255), (50, 22, 110), (220, 200, 255),
     ["VAL AND VAR", "NULL SAFETY", "DATA CLASS", "ONE LINE FUN"]),
    ("sql", "SQL", "SQL", (51, 103, 145), (16, 38, 60), (190, 225, 255),
     ["SELECT", "INSERT UPDATE", "JOIN", "GROUP BY"]),
]

# Заголовки премиум-уроков 5-8 (Premium за 50⭐)
_EXTRA_TITLES = {
    "python": ["FILES", "EXCEPTIONS", "MODULES", "PROJECT GAME"],
    "javascript": ["PROMISES", "FETCH API", "LOCALSTORAGE", "PROJECT QUIZ"],
    "java": ["COLLECTIONS", "EXCEPTIONS", "INTERFACES", "PROJECT ACCOUNT"],
    "c": ["ARRAYS", "STRUCTS", "FILES", "PROJECT PHONEBOOK"],
    "cpp": ["SMART POINTERS", "STL ALGORITHMS", "TEMPLATES", "PROJECT TASKS"],
    "go": ["SLICES MAPS", "STRUCTS METHODS", "HTTP SERVER", "REST API PROJECT"],
    "rust": ["REFERENCES", "STRUCTS IMPL", "ITERATORS", "CLI PROJECT"],
    "swift": ["CLASSES", "PROTOCOLS", "SWIFTUI LISTS", "PROJECT NOTES"],
    "kotlin": ["HIGHER ORDER", "SEALED CLASSES", "COROUTINES", "PROJECT TASKS"],
    "sql": ["SUBQUERIES", "HAVING", "INDEXES", "PROJECT SCHEMA"],
}
META = [
    (m[0], m[1], m[2], m[3], m[4], m[5], m[6] + _EXTRA_TITLES.get(m[0], []))
    for m in META
]

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#####", "...#.", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    ":": [".....", "..#..", ".....", ".....", ".....", "..#..", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".###.", ".###."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    " ": ["....."] * 7,
}


def _chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))


def save_png(path, w, h, pix):
    raw = b"".join(b"\x00" + bytes(pix[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(raw, 6))
           + _chunk(b"IEND", b""))
    path.write_bytes(png)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self, w, h, bg=(30, 30, 40)):
        self.w, self.h = w, h
        self.pix = bytearray(bytes(bg) * w * h)

    def _row(self, y, x0, x1, rgb):
        s, e = (y * self.w + x0) * 3, (y * self.w + x1) * 3
        self.pix[s:e] = bytes(rgb) * (x1 - x0)

    def vgrad(self, top, bottom):
        for y in range(self.h):
            self._row(y, 0, self.w, lerp(top, bottom, y / max(1, self.h - 1)))

    def rrect(self, x0, y0, x1, y1, r, rgb):
        for y in range(max(0, y0), min(self.h, y1)):
            t = min(y - y0, y1 - 1 - y, r)
            inset = 0 if t >= r else round(r - math.sqrt(max(0, r * r - (r - t) ** 2)))
            self._row(y, x0 + inset, x1 - inset, rgb)

    def circle(self, cx, cy, r, rgb):
        for y in range(max(0, cy - r), min(self.h, cy + r + 1)):
            span = int((r * r - (y - cy) ** 2) ** 0.5)
            self._row(y, max(0, cx - span), min(self.w, cx + span), rgb)

    def text(self, x, y, s, scale, rgb, align="left"):
        s = s.upper()
        width = len(s) * 6 * scale - scale
        if align == "center":
            x -= width // 2
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch) or FONT[" "]
            for row, line in enumerate(glyph):
                for col, px in enumerate(line):
                    if px == "#":
                        gx = x + (ci * 6 + col) * scale
                        gy = y + row * scale
                        for dy in range(scale):
                            self._row(gy + dy, gx, gx + scale, rgb)

    def code_window(self, x0, y0, x1, y1, seed, bars=6):
        rnd = random.Random(seed)
        bar_cols = [(255, 205, 210), (255, 236, 179), (200, 230, 201),
                    (179, 229, 252), (225, 190, 231), (255, 224, 178)]
        self.rrect(x0, y0, x1, y1, 22, (26, 28, 44))
        for i, col in enumerate([(244, 67, 54), (255, 193, 7), (76, 175, 80)]):
            self.circle(x0 + 26 + i * 30, y0 + 24, 8, col)
        y = y0 + 58
        for i in range(bars):
            indent = rnd.choice([0, 24, 48, 72])
            ln = rnd.randint(90, x1 - x0 - 120 - indent)
            self.rrect(x0 + 26 + indent, y, x0 + 26 + indent + ln, y + 11, 5, bar_cols[(seed + i) % len(bar_cols)])
            y += 30

    def squircle_icon(self, x, y, size, mono, rgb):
        """Apple-style сквиркл с монограммой языка внутри."""
        self.rrect(x, y, x + size, y + size, size // 3, rgb)
        scale = max(2, size // 34)
        tw = len(mono) * 6 * scale - scale
        self.text(x + size // 2, y + size // 2 - 4 * scale, mono, scale, (255, 255, 255), align="center")

    def dots(self, n_total, n_done, x, y, gap=34, r=11):
        for i in range(n_total):
            self.circle(x + i * gap, y, r, (255, 255, 255) if i < n_done else (120, 120, 140))


def render_menu():
    cv = Canvas(1000, 560)
    cv.vgrad((103, 80, 164), (28, 16, 58))
    cv.circle(880, 70, 150, (124, 104, 190))
    cv.circle(70, 500, 170, (84, 62, 140))
    cv.code_window(230, 120, 770, 370, seed=7, bars=6)
    cv.squircle_icon(60, 60, 110, "Py", (55, 118, 171))
    cv.squircle_icon(830, 320, 110, "Go", (0, 173, 216))
    cv.squircle_icon(830, 120, 80, "Rs", (222, 165, 132))
    cv.text(500, 400, "LANGBOT LEARN", 7, (255, 255, 255), align="center")
    cv.text(500, 470, "10 LANGUAGES", 4, (230, 220, 255), align="center")
    cv.dots(len(META), 3, 380, 525)
    return cv


def render_lesson(li, i):
    lid, name, mono, top, bottom, accent, titles = META[li % len(META)]
    title = titles[i % len(titles)]
    cv = Canvas(900, 500)
    cv.vgrad(top, bottom)
    cv.circle(800, 60, 130, accent)
    cv.circle(60, 460, 140, top)
    cv.code_window(210, 150, 700, 390, seed=1000 * li + i, bars=6)
    cv.squircle_icon(60, 60, 120, mono, accent)
    cv.text(210, 52, name, 6, (255, 255, 255))
    cv.text(210, 105, title, 5, (255, 255, 255))
    cv.text(210, 420, f"LESSON {i + 1} OF {len(titles)}", 3, accent)
    cv.dots(len(titles), i + 1, 340, 465)
    return cv


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [("menu.png", render_menu())]
    for li, (lid, *_rest) in enumerate(META):
        for i in range(8):
            jobs.append((f"{lid}_{i + 1}.png", render_lesson(li, i)))
    for name, cv in jobs:
        p = OUT / name
        save_png(p, cv.w, cv.h, cv.pix)
        print("OK", p.name, p.stat().st_size, f"{cv.w}x{cv.h}")


if __name__ == "__main__":
    main()
