#!/usr/bin/env python3
"""Генерация картинок для бота кодом (чистый stdlib, без Pillow).

Пишет PNG в webapp/assets/: menu.png + <lang>_<n>.png для каждого языка из LANG_META.
Запуск: python3 gen_c_images.py
"""
import math, random, struct, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "webapp" / "assets"

# id языка -> палитра (верх, низ, акцент). Порядок = порядок в боте.
LANG_META = [
    ("c",      (103, 80, 164), (49, 27, 99),   (234, 221, 255)),
    ("python", (0, 88, 165),   (0, 45, 91),    (255, 224, 130)),
    ("js",     (183, 106, 0),   (110, 58, 0),   (255, 241, 160)),
    ("cpp",    (62, 80, 180),   (25, 32, 90),   (200, 215, 255)),
    ("java",   (154, 52, 18),   (94, 24, 4),    (255, 205, 180)),
    ("go",     (0, 121, 140),   (0, 62, 74),    (178, 240, 245)),
    ("rust",   (168, 74, 18),   (84, 32, 4),    (255, 214, 190)),
    ("swift",  (200, 60, 30),   (110, 22, 60),  (255, 200, 190)),
]
LESSONS_PER_LANG = {"c": 8, "python": 4, "js": 4, "cpp": 4, "java": 4, "go": 4, "rust": 3, "swift": 3}

# ---------- минимальный PNG-writer ----------
def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

def save_png(path: Path, w: int, h: int, pix: bytearray) -> None:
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

    def code_window(self, x0, y0, x1, y1, seed, bars=7):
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

def dots(cv, n_total, n_done, x, y, gap=34, r=11):
    for i in range(n_total):
        cv.circle(x + i * gap, y, r, (255, 255, 255) if i < n_done else (120, 120, 140))

def render_menu() -> Canvas:
    cv = Canvas(1000, 560)
    cv.vgrad((103, 80, 164), (28, 16, 58))
    cv.circle(880, 70, 150, (124, 104, 190))
    cv.circle(70, 500, 170, (84, 62, 140))
    cv.circle(940, 470, 80, (0, 150, 160))
    cv.circle(90, 90, 55, (150, 130, 210))
    cv.code_window(230, 130, 770, 400, seed=7, bars=7)
    dots(cv, len(LANG_META), 3, 330, 480)  # точки = языки
    return cv

def render_lesson(lang_idx: int, i: int) -> Canvas:
    _lid, top, bottom, accent = LANG_META[lang_idx % len(LANG_META)]
    total = LESSONS_PER_LANG[LANG_META[lang_idx % len(LANG_META)][0]]
    cv = Canvas(900, 500)
    cv.vgrad(top, bottom)
    cv.circle(800, 60, 130, accent)
    cv.circle(60, 460, 140, top)
    cv.circle(840, 430, 60, accent)
    cv.code_window(150, 110, 680, 380, seed=1000 * lang_idx + i, bars=6)
    cv.circle(760, 250, 52, (255, 255, 255))
    cv.circle(760, 250, 38, (45, 45, 60))
    dots(cv, total, i + 1, 300, 450)
    return cv

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [("menu.png", render_menu())]
    for li, (lid, *_rest) in enumerate(LANG_META):
        for i in range(LESSONS_PER_LANG[lid]):
            jobs.append((f"{lid}_{i+1}.png", render_lesson(li, i)))
    for name, cv in jobs:
        p = OUT / name
        save_png(p, cv.w, cv.h, cv.pix)
        print("OK", p.name, p.stat().st_size, f"{cv.w}x{cv.h}")

if __name__ == "__main__":
    main()
