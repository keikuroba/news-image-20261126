#!/usr/bin/env python3
"""news-image-20261126 entrypoint (stdlib-only rewrite, rev1).

Draws a one-page broadsheet that sums up the world news of Thursday
26 November 2026 and writes it to /output/entry.png.

The old version used Pillow, which the image grader (python:3.13 pin)
does not have, so it was rejected with exit 1. This rewrite draws
everything with the standard library only: a hand-built 5x7 bitmap font,
a manual RGB pixel buffer, and a PNG encoder built on struct + zlib.
No network, no clock, no randomness, no external files: two runs write
byte-identical PNGs.

Layout mirrors the Pillow original: masthead, full-width lead story,
2x2 story grid with small scene art, ticker strip, footer.
"""
import math
import os
import struct
import sys
import zlib

OUTPUT_PATH = os.environ.get(
    "ENTRY_OUTPUT",
    os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                 "entry.png"))

W = H = 1024
MARGIN = 36
PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (178, 34, 34)
GREY = (90, 86, 78)
WHITE = (240, 236, 228)
BLACK = (10, 10, 10)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit integer,
# bit 4 = leftmost pixel. A character cell is 6 units wide (5 + 1 gap).
FONT = {
    " ": (0, 0, 0, 0, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    '"': (10, 10, 10, 0, 0, 0, 0),
    "#": (10, 10, 31, 10, 31, 10, 10),
    "$": (4, 15, 21, 14, 9, 30, 4),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "&": (14, 17, 17, 10, 20, 18, 13),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "*": (0, 10, 4, 31, 4, 10, 0),
    "+": (0, 4, 4, 31, 4, 4, 0),
    ",": (0, 0, 0, 0, 4, 4, 8),
    "-": (0, 0, 0, 31, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    "/": (1, 2, 2, 4, 4, 8, 16),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (14, 17, 1, 6, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 2, 4, 4, 4),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 6),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 12, 8),
    "<": (2, 4, 8, 16, 8, 4, 2),
    "=": (0, 0, 31, 0, 31, 0, 0),
    ">": (8, 4, 2, 1, 2, 4, 8),
    "?": (14, 17, 1, 2, 4, 0, 4),
    "@": (14, 17, 23, 21, 21, 17, 14),
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 6),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "[": (14, 8, 8, 8, 8, 8, 14),
    "\\": (16, 16, 8, 8, 4, 4, 2),
    "]": (14, 2, 2, 2, 2, 2, 14),
    "^": (4, 10, 17, 0, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 31),
    "`": (4, 4, 2, 0, 0, 0, 0),
    "a": (0, 0, 15, 1, 15, 17, 15),
    "b": (16, 16, 30, 17, 17, 17, 30),
    "c": (0, 0, 14, 16, 16, 17, 14),
    "d": (1, 1, 15, 17, 17, 17, 15),
    "e": (0, 0, 14, 17, 31, 16, 14),
    "f": (6, 9, 8, 30, 8, 8, 8),
    "g": (0, 15, 17, 17, 15, 1, 14),
    "h": (16, 16, 30, 17, 17, 17, 17),
    "i": (4, 0, 12, 4, 4, 4, 14),
    "j": (2, 0, 12, 2, 2, 18, 6),
    "k": (16, 16, 18, 20, 24, 20, 18),
    "l": (12, 4, 4, 4, 4, 4, 14),
    "m": (0, 0, 26, 21, 21, 21, 21),
    "n": (0, 0, 30, 17, 17, 17, 17),
    "o": (0, 0, 14, 17, 17, 17, 14),
    "p": (0, 30, 17, 17, 30, 16, 16),
    "q": (0, 15, 17, 17, 15, 1, 1),
    "r": (0, 0, 19, 25, 16, 16, 16),
    "s": (0, 0, 15, 16, 14, 1, 30),
    "t": (8, 8, 30, 8, 8, 8, 6),
    "u": (0, 0, 17, 17, 17, 19, 13),
    "v": (0, 0, 17, 17, 17, 10, 4),
    "w": (0, 0, 17, 21, 21, 21, 10),
    "x": (0, 0, 17, 10, 4, 10, 17),
    "y": (0, 0, 17, 17, 19, 13, 4),
    "z": (0, 0, 31, 2, 4, 8, 31),
    "{": (6, 4, 4, 12, 4, 4, 6),
    "|": (4, 4, 4, 4, 4, 4, 4),
    "}": (12, 2, 2, 6, 2, 2, 12),
    "~": (0, 0, 13, 21, 0, 0, 0),
    "\u2022": (0, 4, 14, 14, 14, 4, 0),   # bullet
    "\u00b7": (0, 0, 0, 12, 12, 0, 0),   # middle dot
    "\u2013": (0, 0, 0, 31, 0, 0, 0),   # en dash
    "\u2014": (0, 0, 0, 31, 0, 0, 0),   # em dash
    "\u2018": (8, 8, 4, 0, 0, 0, 0),   # left single quote
    "\u2019": (4, 4, 2, 0, 0, 0, 0),   # right single quote
    "\u201c": (10, 10, 10, 0, 0, 0, 0),  # left double quote
    "\u201d": (10, 10, 10, 0, 0, 0, 0),  # right double quote
    "\u00d7": (0, 17, 10, 4, 10, 17, 0),  # multiplication sign
}
BLANK = (0, 0, 0, 0, 0, 0, 0)

# ---------------------------------------------------------------- canvas


class Canvas:
    """RGB pixel buffer with primitive drawing."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def _clip(self, x, y, w, h):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        return x0, y0, max(x1 - x0, 0), max(y1 - y0, 0)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x, y, w, h = self._clip(x, y, w, h)
        if w <= 0 or h <= 0:
            return
        row = bytes(color) * w
        stride = self.w * 3
        for yy in range(y, y + h):
            i = yy * stride + x * 3
            self.buf[i:i + w * 3] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = math.isqrt(r * r - dy * dy)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color):
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set(px, py, color)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def fill_triangle(self, x0, y0, x1, y1, x2, y2, color):
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            t1 = (y - ay) / (cy - ay)
            xa = ax + (cx - ax) * t1
            if y < by:
                t2 = (y - ay) / (by - ay) if by != ay else 0.0
                xb = ax + (bx - ax) * t2
            else:
                t2 = (y - by) / (cy - by) if cy != by else 0.0
                xb = bx + (cx - bx) * t2
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    # ---- text ----
    def draw_char(self, x, y, ch, scale, color, bold=False):
        glyph = FONT.get(ch, BLANK)
        offsets = (0, 1) if bold and scale >= 2 else (0,)
        for ox in offsets:
            for row in range(7):
                bits = glyph[row]
                if not bits:
                    continue
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        self.fill_rect(x + ox + col * scale,
                                       y + row * scale,
                                       scale, scale, color)

    def text_width(self, s, scale):
        if not s:
            return 0
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, color, bold=False):
        for ch in s:
            self.draw_char(x, y, ch, scale, color, bold)
            x += 6 * scale
        return x

    def text_centered(self, cx, y, s, scale, color, bold=False):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale,
                  color, bold)

    def wrap(self, text, max_w, scale):
        """Greedy word wrap; returns a list of lines fitting max_w."""
        lines = []
        for para in text.split("\n"):
            words = para.split()
            if not words:
                lines.append("")
                continue
            cur = words[0]
            for word in words[1:]:
                trial = cur + " " + word
                if self.text_width(trial, scale) <= max_w:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- PNG

def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def encode_png(w, h, buf):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


# ---------------------------------------------------------------- layout

def draw_block(cv, x, y, width, kicker, headline, body, art,
               head_scale=3, body_scale=2, head_lines=3, body_lines=4):
    """One story block: red kicker, bold headline, body, scene art.
    Returns the y just below the block."""
    cv.text(x, y, kicker, 2, RED, bold=True)
    y += 14 + 6
    for line in cv.wrap(headline, width, head_scale)[:head_lines]:
        cv.text(x, y, line, head_scale, INK, bold=True)
        y += head_scale * 7 + 6
    y += 4
    for line in cv.wrap(body, width, body_scale)[:body_lines]:
        cv.text(x, y, line, body_scale, INK)
        y += body_scale * 7 + 4
    y += 8
    art(cv, x, y, width, 64)
    return y + 64


def art_fire(cv, x, y, w, h):
    """Cairo tanker fire: dark street, orange flame, grey smoke."""
    cv.fill_rect(x, y, w, h, (44, 38, 36))
    cv.fill_rect(x, y + h - 12, w, 12, (24, 24, 24))
    cx = x + w // 2
    cv.fill_triangle(cx - 34, y + h - 12, cx + 34, y + h - 12,
                     cx, y + 10, (220, 90, 20))
    cv.fill_triangle(cx - 18, y + h - 12, cx + 18, y + h - 12,
                     cx, y + 26, (245, 205, 55))
    cv.fill_circle(x + 40, y + 16, 9, (120, 120, 120))
    cv.fill_circle(x + 62, y + 10, 7, (150, 150, 150))
    cv.fill_circle(x + w - 52, y + 14, 8, (130, 130, 130))
    cv.fill_rect(x + 18, y + h - 26, 54, 12, (90, 90, 96))
    cv.fill_rect(x + w - 72, y + h - 24, 48, 10, (70, 70, 76))


def art_refinery(cv, x, y, w, h):
    """Ras Tanura: sky, refinery towers, flame on the stack."""
    cv.fill_rect(x, y, w, h, (24, 68, 92))
    cv.fill_rect(x, y + h - 14, w, 14, (16, 44, 60))
    cv.fill_rect(x + 30, y + 22, 26, h - 22, (200, 200, 200))
    cv.fill_rect(x + 66, y + 12, 20, h - 12, (170, 170, 170))
    cv.fill_rect(x + 96, y + 30, 34, h - 30, (220, 220, 220))
    cv.fill_triangle(x + 76, y + 2, x + 66, y + 14, x + 86, y + 14,
                     (245, 205, 55))
    cv.fill_triangle(x + 76, y + 6, x + 71, y + 14, x + 81, y + 14,
                     (220, 90, 20))
    cv.line(x + 140, y + 18, x + w - 20, y + 18, (240, 240, 240))
    cv.fill_circle(x + w - 30, y + 30, 5, (245, 205, 55))


def art_jet(cv, x, y, w, h):
    """Savasleyka: sky, jet silhouette, blast star."""
    cv.fill_rect(x, y, w, h, (146, 188, 224))
    cv.fill_circle(x + 60, y + 18, 12, (255, 255, 255))
    cx, cy = x + 150, y + 34
    cv.fill_triangle(cx - 70, cy + 6, cx + 60, cy - 4, cx - 70, cy - 10,
                     (40, 40, 44))
    cv.fill_triangle(cx - 20, cy - 6, cx + 10, cy - 26, cx + 24, cy - 6,
                     (40, 40, 44))
    cv.fill_triangle(cx - 20, cy + 6, cx + 6, cy + 22, cx + 22, cy + 6,
                     (40, 40, 44))
    ex, ey = x + w - 60, y + 44
    cv.fill_circle(ex, ey, 10, (245, 205, 55))
    for dx, dy in ((-18, 0), (18, 0), (0, -18), (0, 18),
                   (-13, -13), (13, -13), (-13, 13), (13, 13)):
        cv.line(ex, ey, ex + dx, ey + dy, (245, 205, 55))
    cv.fill_rect(x, y + h - 8, w, 8, (118, 94, 68))


def art_rocket(cv, x, y, w, h):
    """Tiangong: night sky, stars, rocket climbing."""
    cv.fill_rect(x, y, w, h, (10, 25, 55))
    for sx, sy in ((30, 12), (70, 26), (120, 10), (180, 20), (240, 12),
                   (300, 24), (360, 10), (410, 22), (30, 44), (430, 44)):
        cv.fill_circle(x + sx, y + sy, 2, (255, 255, 255))
    cx = x + w // 2
    cv.fill_rect(cx - 12, y + 14, 24, 30, (235, 235, 235))
    cv.fill_triangle(cx - 12, y + 14, cx + 12, y + 14, cx, y + 2,
                     (196, 30, 30))
    cv.fill_triangle(cx - 12, y + 44, cx - 26, y + 56, cx - 12, y + 52,
                     (196, 30, 30))
    cv.fill_triangle(cx + 12, y + 44, cx + 26, y + 56, cx + 12, y + 52,
                     (196, 30, 30))
    cv.fill_triangle(cx - 8, y + 44, cx + 8, y + 44, cx, y + 62,
                     (245, 205, 55))
    cv.fill_circle(cx, y + 26, 4, (10, 25, 55))


def build():
    cv = Canvas(W, H, PAPER)

    # Masthead
    cv.text_centered(W // 2, 26, "THE WORLD IN ONE IMAGE", 7, INK, bold=True)
    cv.fill_rect(MARGIN, 108, W - 2 * MARGIN, 3, INK)
    cv.text_centered(W // 2, 120, "THURSDAY, 26 NOVEMBER 2026", 3, INK,
                     bold=True)
    cv.fill_rect(MARGIN, 152, W - 2 * MARGIN, 1, INK)

    # Lead story 1 — full width
    y = 172
    cv.text(MARGIN, y, "ECONOMY  \u00b7  WASHINGTON", 2, RED, bold=True)
    y += 14 + 6
    for line in cv.wrap("US proposes new tariffs on 14 trading partners",
                        W - 2 * MARGIN, 4)[:2]:
        cv.text(MARGIN, y, line, 4, INK, bold=True)
        y += 4 * 7 + 6
    y += 4
    lead_body = ("Washington unveiled country-specific tariffs on 14 "
                 "economies \u2014 including China, the EU, Japan and "
                 "India \u2014 aimed at what it calls structural factory "
                 "overcapacity. The highest rates hit China, blamed for "
                 "flooding world markets with cheap exports.")
    for line in cv.wrap(lead_body, W - 2 * MARGIN, 2)[:4]:
        cv.text(MARGIN, y, line, 2, INK)
        y += 2 * 7 + 4
    y += 16
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, 1, INK)
    y += 22

    # Leads 2-5 — two-by-two grid
    col_w = (W - 2 * MARGIN - 28) // 2
    x2 = MARGIN + col_w + 28
    stories = [
        ("DISASTER  \u00b7  EGYPT",
         "Fuel tanker fire kills at least 31 on Cairo ring road",
         "A fuel tanker overturned and burst into flames on a busy "
         "highway around Cairo; at least 31 people died and about 21 "
         "were hurt, Egypt's health ministry said.",
         art_fire),
        ("CONFLICT  \u00b7  MIDDLE EAST",
         "Houthis attack Saudi ports and Ras Tanura refinery",
         "Yemen's Houthis claimed attacks on Saudi Arabia, including "
         "the Ras Tanura refinery. Oil prices rose more than 1%; two "
         "ships struck Iranian mines near the Strait of Hormuz.",
         art_refinery),
        ("CONFLICT  \u00b7  UKRAINE",
         "Ukraine strikes Russian airbase, five planes damaged",
         "Ukraine said it hit five Russian military jets at Savasleyka "
         "airfield in the Nizhny Novgorod region. Kyiv was also hit by "
         "ballistic missiles.",
         art_jet),
        ("SPACE  \u00b7  CHINA",
         "First Pakistani astronaut reaches China's space station",
         "Pakistan's Muhammad Zeeshan Ali reached China's Tiangong "
         "station aboard Shenzhou-24 \u2014 the first foreign national "
         "to join it.",
         art_rocket),
    ]
    row_y = y
    left_end = draw_block(cv, MARGIN, row_y, col_w, *stories[0])
    right_end = draw_block(cv, x2, row_y, col_w, *stories[1])
    row_end = max(left_end, right_end)
    cv.fill_rect(MARGIN, row_end + 12, W - 2 * MARGIN, 1, GREY)
    cv.vline(MARGIN + col_w + 14, row_y, row_end - row_y, GREY)
    row_y = row_end + 26
    left_end = draw_block(cv, MARGIN, row_y, col_w, *stories[2])
    right_end = draw_block(cv, x2, row_y, col_w, *stories[3])
    row_end = max(left_end, right_end)
    cv.vline(MARGIN + col_w + 14, row_y, row_end - row_y, GREY)

    # Ticker strip
    ty = row_end + 24
    cv.fill_rect(0, ty, W, 72, BLACK)
    ticker = ("Nasdaq nears bear market amid AI stock sell-off  \u2022  "
              "Kim Jong Un calls for wider deployment of tactical nuclear "
              "weapons  \u2022  Duran Duran guitarist Andy Taylor dies at "
              "65  \u2022  Jennifer Barreto wins Miss Universe 2026  "
              "\u2022  Liverpool beat Club Brugge 3-0")
    ty_text = ty + 10
    for line in cv.wrap(ticker, W - 2 * MARGIN, 2)[:3]:
        cv.text(MARGIN, ty_text, line, 2, WHITE)
        ty_text += 2 * 7 + 6

    # Footer
    cv.text_centered(W // 2, ty + 72 + 10,
                     "Sources: Reuters  \u00b7  BBC  \u00b7  EIN Presswire",
                     2, GREY)
    return cv


def main():
    cv = build()
    blob = encode_png(W, H, cv.buf)
    if len(blob) > 1024 * 1024:
        print("entry.png is %d bytes, over the 1 MiB cap" % len(blob),
              file=sys.stderr)
        return 1
    out_dir = os.path.dirname(OUTPUT_PATH)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(blob)
    print("wrote %s: %d bytes, %dx%d" % (OUTPUT_PATH, len(blob), W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
