#!/usr/bin/env python3
"""news-image-20261203-fresh: sum up the world news of Thursday 3 December 2026
in one 1024x1024 PNG poster.

Pure Python standard library only (zlib + struct for the PNG encoder, os/sys).
Deterministic: no clock, no randomness, fixed compression level, so two runs
write byte-identical files.

Six stories, all first reported / headlining on 3 December 2026:
  1. Lok Sabha passes delimitation + women's reservation bills (India)
  2. Epstein Files Transparency Act II passes Congress, heads to Trump (USA)
  3. Migrant boat capsizes off Mauritania: 224 dead, 171 survive (BBC)
  4. Oxford names 'slopaganda' its Word of the Year 2026
  5. AI agents beat published research code on the FrontierCS 2 benchmark
  6. India-New Zealand second Test ends in a draw, series 0-0

Run:  python3 main.py            (writes $MAKEFUN_OUTPUT_DIR/entry.png,
                                   default /output/entry.png)
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (246, 241, 227)
INK = (26, 26, 26)
RED = (179, 39, 30)
RULE = (26, 26, 26)
PANEL_BG = (255, 253, 245)
PANEL_EDGE = (120, 110, 90)
WHITE = (255, 255, 255)
SKY = (214, 232, 240)

CAT_COLORS = {
    "india": (31, 78, 121),
    "usa": (140, 30, 30),
    "sea": (38, 84, 96),
    "word": (94, 53, 130),
    "ai": (14, 110, 105),
    "sport": (46, 110, 46),
}

# ------------------------------------------------------------- 5x7 font -----
# Each glyph: 7 rows of 5 bits, written fresh for this entry.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, scale, color, text):
    """Draw uppercase text at (x, y); returns width drawn."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(px, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def draw_text_centered(px, x, y, w, scale, color, text):
    tw = text_width(text, scale)
    draw_text(px, x + max(0, (w - tw) // 2), y, scale, color, text)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns list of lines fitting max_width px."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------ canvas --------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        for i in range(0, len(self.buf), 3):
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = bg

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color


def fill_rect(cv, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(cv.w, x + w), min(cv.h, y + h)
    for yy in range(y0, y1):
        base = (yy * cv.w + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            cv.buf[i], cv.buf[i + 1], cv.buf[i + 2] = color


def hline(cv, x, y, w, color):
    fill_rect(cv, x, y, w, 1, color)


def vline(cv, x, y, h, color):
    fill_rect(cv, x, y, 1, h, color)


def line(cv, x0, y0, x1, y1, color):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        cv.set(x0, y0, color)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def fill_circle(cv, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
        if dx:
            fill_rect(cv, cx - dx, yy, 2 * dx + 1, 1, color)


def fill_poly(cv, pts, color):
    """Scanline fill for a simple polygon (list of (x, y))."""
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(cv, int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)


# ------------------------------------------------------- illustrations ------
def art_parliament(cv, ox, oy, w, h, accent):
    # Parliament building: plinth, columns, dome, flag.
    fill_rect(cv, ox, oy, w, h, SKY)
    fill_rect(cv, ox + 8, oy + h - 18, w - 16, 14, accent)
    for cx in range(ox + 16, ox + w - 16, 18):
        fill_rect(cv, cx, oy + 34, 7, h - 52, WHITE)
    fill_rect(cv, ox + 8, oy + 28, w - 16, 6, WHITE)
    fill_circle(cv, ox + w // 2, oy + 30, 20, accent)
    fill_rect(cv, ox + w // 2 - 20, oy + 28, 40, 4, accent)
    vline(cv, ox + w // 2, oy + 2, 12, INK)
    fill_poly(cv, [(ox + w // 2, oy + 2), (ox + w // 2 + 14, oy + 6),
                   (ox + w // 2, oy + 10)], RED)


def art_capitol(cv, ox, oy, w, h, accent):
    # Capitol dome + a document folder.
    fill_rect(cv, ox, oy, w, h, SKY)
    fill_circle(cv, ox + w // 2 - 18, oy + 42, 24, WHITE)
    fill_rect(cv, ox + w // 2 - 42, oy + 40, 48, 26, WHITE)
    fill_rect(cv, ox + w // 2 - 52, oy + 64, 68, 10, WHITE)
    vline(cv, ox + w // 2 - 18, oy + 12, 8, INK)
    fill_circle(cv, ox + w // 2 - 18, oy + 12, 3, accent)
    fill_rect(cv, ox + w - 44, oy + h - 34, 36, 26, (255, 255, 255))
    fill_rect(cv, ox + w - 44, oy + h - 34, 36, 3, accent)
    for i in range(3):
        hline(cv, ox + w - 40, oy + h - 26 + i * 6, 28, (150, 150, 150))


def art_boat(cv, ox, oy, w, h, accent):
    # Small boat on waves.
    fill_rect(cv, ox, oy, w, h, SKY)
    fill_poly(cv, [(ox + 14, oy + 46), (ox + w - 14, oy + 46),
                   (ox + w - 24, oy + 62), (ox + 24, oy + 62)], accent)
    vline(cv, ox + w // 2, oy + 14, 34, INK)
    fill_poly(cv, [(ox + w // 2, oy + 14), (ox + w // 2 + 24, oy + 34),
                   (ox + w // 2, oy + 34)], WHITE)
    for i, yy in enumerate((oy + h - 22, oy + h - 12)):
        for xx in range(ox + 4, ox + w - 4, 16):
            line(cv, xx, yy, xx + 8, yy + 5, (38, 84, 130))
            line(cv, xx + 8, yy + 5, xx + 16, yy, (38, 84, 130))


def art_book(cv, ox, oy, w, h, accent):
    # Open book with the word of the year.
    fill_rect(cv, ox, oy, w, h, SKY)
    fill_poly(cv, [(ox + 10, oy + 16), (ox + w // 2, oy + 24),
                   (ox + w // 2, oy + h - 14), (ox + 10, oy + h - 8)], WHITE)
    fill_poly(cv, [(ox + w - 10, oy + 16), (ox + w // 2, oy + 24),
                   (ox + w // 2, oy + h - 14), (ox + w - 10, oy + h - 8)], WHITE)
    vline(cv, ox + w // 2, oy + 24, h - 38, accent)
    for i in range(3):
        hline(cv, ox + 16, oy + 30 + i * 10, w // 2 - 24, (150, 150, 150))
        hline(cv, ox + w // 2 + 8, oy + 30 + i * 10, w // 2 - 24, (150, 150, 150))
    fill_rect(cv, ox + 8, oy + h - 26, w - 16, 16, accent)
    draw_text_centered(cv, ox, oy + h - 24, w, 1, WHITE, "SLOPAGANDA")


def art_robot(cv, ox, oy, w, h, accent):
    # Robot head with circuit traces.
    fill_rect(cv, ox, oy, w, h, SKY)
    fill_rect(cv, ox + 22, oy + 22, w - 44, h - 40, WHITE)
    fill_rect(cv, ox + 22, oy + 22, w - 44, 4, accent)
    vline(cv, ox + w // 2, oy + 6, 16, INK)
    fill_circle(cv, ox + w // 2, oy + 6, 4, RED)
    fill_circle(cv, ox + w // 2 - 16, oy + 44, 7, accent)
    fill_circle(cv, ox + w // 2 + 16, oy + 44, 7, accent)
    fill_rect(cv, ox + w // 2 - 14, oy + 60, 28, 4, INK)
    for i, xx in enumerate((ox + 6, ox + w - 10)):
        vline(cv, xx, oy + 30, 20, (120, 120, 120))
        fill_circle(cv, xx, oy + 30, 3, accent)


def art_cricket(cv, ox, oy, w, h, accent):
    # Stumps, bat and ball on a green strip.
    fill_rect(cv, ox, oy, w, h, SKY)
    fill_rect(cv, ox, oy + h - 16, w, 16, (120, 190, 110))
    for i in range(3):
        fill_rect(cv, ox + 22 + i * 9, oy + h - 52, 5, 36, (240, 210, 140))
    fill_rect(cv, ox + 22, oy + h - 56, 23, 4, (240, 210, 140))
    line(cv, ox + w - 34, oy + 14, ox + w - 52, oy + h - 30, (170, 120, 60))
    line(cv, ox + w - 33, oy + 15, ox + w - 51, oy + h - 29, (170, 120, 60))
    fill_rect(cv, ox + w - 58, oy + h - 34, 14, 22, (170, 120, 60))
    fill_circle(cv, ox + w - 26, oy + h - 26, 8, RED)
    fill_circle(cv, ox + w - 26, oy + h - 26, 3, WHITE)


ARTS = [art_parliament, art_capitol, art_boat, art_book, art_robot, art_cricket]

# ------------------------------------------------------------- stories ------
STORIES = [
    {
        "tag": "POLITICS - INDIA",
        "color": "india",
        "title": "INDIA VOTES TO EXPAND PARLIAMENT",
        "body": ("Lok Sabha passes delimitation and women's reservation bills, "
                 "850 seats, a 33% quota for women. (Jagran Josh)"),
        "art": 0,
    },
    {
        "tag": "POLITICS - USA",
        "color": "usa",
        "title": "EPSTEIN FILES BILL HEADS TO TRUMP",
        "body": ("Congress passes Epstein Files Transparency Act II, 419-4 in "
                 "the House, victims and states can now sue the DOJ. (WSJ)"),
        "art": 1,
    },
    {
        "tag": "TRAGEDY - ATLANTIC",
        "color": "sea",
        "title": "224 DEAD AS MIGRANT BOAT SINKS",
        "body": ("Boat from Senegal capsizes off Mauritania, 171 of 395 aboard "
                 "survive. One of the deadliest Atlantic crossings. (BBC)"),
        "art": 2,
    },
    {
        "tag": "CULTURE - LANGUAGE",
        "color": "word",
        "title": "'SLOPAGANDA' IS WORD OF THE YEAR",
        "body": ("Oxford names 'slopaganda' its Word of the Year 2026 as "
                 "AI-made propaganda floods the web. (Jagran Josh)"),
        "art": 3,
    },
    {
        "tag": "TECH - AI",
        "color": "ai",
        "title": "AI AGENTS OUTWRITE THE SCIENTISTS",
        "body": ("Claude Opus 5.5 tops FrontierCS 2, improving published "
                 "research code on 28 of 48 challenges in 5 hours. (Neuron)"),
        "art": 4,
    },
    {
        "tag": "SPORT - CRICKET",
        "color": "sport",
        "title": "INDIA-NZ TEST ENDS IN A DRAW",
        "body": ("Rain-hit second Test drawn, the series ends 0-0 and KL "
                 "Rahul is Player of the Series. (Jagran Josh)"),
        "art": 5,
    },
]

FOOTER = ("SOURCES: JAGRAN JOSH - BBC - THE NEURON - WSJ - THE TIMES OF INDIA  -  "
          "THURSDAY 3 DECEMBER 2026")


# ------------------------------------------------------------ compose -------
def compose():
    cv = Canvas(W, H, PAPER)

    # Masthead.
    fill_rect(cv, 0, 0, W, 8, RED)
    draw_text_centered(cv, 0, 30, W, 4, INK, "THE WORLD IN ONE IMAGE")
    draw_text_centered(cv, 0, 72, W, 3, RED, "THURSDAY 3 DECEMBER 2026")
    hline(cv, 24, 108, W - 48, RULE)
    hline(cv, 24, 111, W - 48, RULE)

    # Grid: 2 columns x 3 rows.
    margin, gap = 24, 16
    pw = (W - 2 * margin - gap) // 2
    ph = 262
    top = 126
    for idx, story in enumerate(STORIES):
        col, row = idx % 2, idx // 2
        x = margin + col * (pw + gap)
        y = top + row * (ph + gap)
        accent = CAT_COLORS[story["color"]]

        fill_rect(cv, x, y, pw, ph, PANEL_BG)
        # border
        hline(cv, x, y, pw, PANEL_EDGE)
        hline(cv, x, y + ph - 1, pw, PANEL_EDGE)
        vline(cv, x, y, ph, PANEL_EDGE)
        vline(cv, x + pw - 1, y, ph, PANEL_EDGE)
        # category band
        fill_rect(cv, x, y, pw, 30, accent)
        draw_text(cv, x + 12, y + 8, 2, WHITE, story["tag"])
        # title (up to 2 lines)
        title_lines = wrap_text(story["title"], pw - 24, 2)
        ty = y + 40
        for ln in title_lines[:2]:
            draw_text(cv, x + 12, ty, 2, INK, ln)
            ty += 20
        # illustration left, body right
        art_x, art_y, art_w, art_h = x + 12, ty + 6, 128, 96
        ARTS[story["art"]](cv, art_x, art_y, art_w, art_h, accent)
        body_lines = wrap_text(story["body"], pw - 24 - art_w - 12, 1)
        bx, by = art_x + art_w + 12, art_y + 2
        for ln in body_lines[:7]:
            draw_text(cv, bx, by, 1, INK, ln.upper())
            by += 12

    # Footer.
    fy = top + 3 * ph + 2 * gap + 12
    hline(cv, 24, fy, W - 48, RULE)
    draw_text_centered(cv, 0, fy + 10, W, 1, INK, FOOTER)
    return cv


# -------------------------------------------------------------- PNG ---------
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(compose())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
