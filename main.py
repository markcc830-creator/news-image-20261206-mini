#!/usr/bin/env python3
"""Sunday 6 December 2026, in one image.

A pure-stdlib program that draws a newspaper front page (1024x1024 PNG)
summing up the world news of Sunday 6 December 2026 (UTC): one lead story
on the Bitcoin rout, six smaller sourced stories in a three-column grid,
and a footer strip. No network, no external files, no randomness: the
output is byte-identical on every run.

News was gathered from published Dec 6 roundups (vietnam.vn, SimpleLife,
Manila Times, NBC News, Finnhub/Binance) and is baked into the program
below; every story on the page names its source and the date 6 Dec 2026.
"""

import struct
import zlib

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # newsprint cream
INK = (26, 26, 26)
MUTED = (92, 84, 72)
RULE = (26, 26, 26)
RED = (178, 34, 34)
DARKRED = (128, 20, 20)
BLUE = (38, 84, 138)
SKY = (168, 205, 235)
SEA = (44, 92, 128)
ORANGE = (232, 116, 24)
YELLOW = (244, 196, 48)
GREEN = (64, 128, 72)
LIGHTGREEN = (178, 214, 160)
GREY = (120, 120, 118)
LIGHTGREY = (208, 204, 196)
BROWN = (122, 84, 52)
WHITE = (255, 255, 255)

W, H = 1024, 1024

# ---------------------------------------------------------------- bitmap font
# 5 wide x 7 tall, '#' = ink, '.' = empty. Written for this page.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#.", ),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "#...#", "####."),
    "q": (".....", ".....", ".####", "#...#", "#...#", "#...#", ".####"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", "..#.."),
    ":": (".....", ".##..", ".....", ".##..", ".....", ".##..", "....."),
    ";": (".....", ".##..", ".....", ".##..", ".....", ".##..", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "*": (".....", "..#..", "#.#.#", ".###.", "#.#.#", "..#..", "....."),
    "#": ("#.#.#", "#.#.#", "#####", "#.#.#", "#####", "#.#.#", "#.#.#"),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "~": (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    "^": ("..#..", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "`": (".#...", "..#..", ".....", ".....", ".....", ".....", "....."),
    "{": ("...##", "..#..", "..#..", ".####", "..#..", "..#..", "...##"),
    "}": ("##...", "..#..", "..#..", "####.", "..#..", "..#..", "##..."),
    "\\": ("#....", ".#...", "..#..", "...#.", "....#", "....#", "....#"),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    # descender fix-ups: g, j, p, q, y sit one row lower in a 8-row box
    "g2": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "j2": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##..."),
    "p2": (".....", ".....", "####.", "#...#", "#...#", "#...#", "####.", "#...."),
    "q2": (".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#"),
    "y2": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
}
# 8-row forms for letters with descenders; everything else is 7 rows.
DESC = {"g": "g2", "j": "j2", "p": "p2", "q": "q2", "y": "y2"}
for _k, _v in DESC.items():
    GLYPHS[_k] = GLYPHS[_v]

CHAR_W, CHAR_H = 5, 7
LINE_H = 8  # glyph rows incl. descender row


def glyph_rows(ch):
    return GLYPHS.get(ch, GLYPHS["?"])


def text_width(text, scale):
    return len(text) * (CHAR_W + 1) * scale - scale if text else 0


def wrap_text(text, max_px, scale):
    """Greedy word wrap; returns list of lines that fit max_px."""
    unit = (CHAR_W + 1) * scale
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) * unit - scale <= max_px or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Page:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.buf[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def box(self, x, y, w, h, color, t=1):
        self.fill(x, y, w, t, color)
        self.fill(x, y + h - t, w, t, color)
        self.fill(x, y, t, h, color)
        self.fill(x + w - t, y, t, h, color)

    def hline(self, x, y, length, color, t=1):
        self.fill(x, y, length, t, color)

    def vline(self, x, y, length, color, t=1):
        self.fill(x, y, t, length, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.fill(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def poly(self, pts, color, t=2):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            self.line(ax, ay, bx, by, color, t)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.px(xx, yy, color)

    def tri(self, ax, ay, bx, by, cx, cy, color):
        # scanline triangle fill
        pts = sorted([(ax, ay), (bx, by), (cx, cy)], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(y0, y2 + 1):
            if y < y1:
                xa = edge(x0, y0, x1, y1, y)
                xb = edge(x0, y0, x2, y2, y)
            else:
                xa = edge(x1, y1, x2, y2, y)
                xb = edge(x0, y0, x2, y2, y)
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            self.fill(lo, y, hi - lo + 1, 1, color)

    def glyph(self, x, y, ch, scale, color):
        rows = glyph_rows(ch)
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.fill(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        for ch in s:
            self.glyph(x, y, ch, scale, color)
            x += (CHAR_W + 1) * scale
        return x

    def text_c(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, max_px, scale, color, leading=None):
        lh = leading if leading is not None else LINE_H * scale + 3
        for ln in wrap_text(s, max_px, scale):
            self.text(x, y, ln, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- png writer
def write_png(page, path):
    raw = bytearray()
    stride = page.w * 3
    for y in range(page.h):
        raw.append(0)  # filter: none
        raw += page.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- scenes
def scene_chart(p, x, y, w, h):
    """Bitcoin price chart: jagged fall from the Oct record to Sat's low."""
    p.fill(x, y, w, h, WHITE)
    p.box(x, y, w, h, INK, 1)
    ox, oy = x + 34, y + h - 34
    p.line(ox, y + 10, ox, oy, GREY, 1)
    p.line(ox, oy, x + w - 10, oy, GREY, 1)
    for gy in range(4):
        yy = y + 14 + gy * (h - 60) // 3
        p.hline(ox, yy, w - 44, LIGHTGREY, 1)
    pts = []
    n = 11
    for i in range(n):
        px = ox + 8 + i * (w - 60) // (n - 1)
        # price as a fraction of the $126,200 record: high price = top of chart
        frac = [1.00, 0.94, 0.97, 0.82, 0.74, 0.78, 0.63, 0.55, 0.60, 0.44, 0.34][i]
        py = y + 16 + int((1.0 - frac) * (h - 64))
        pts.append((px, py))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        p.tri(ax, ay, bx, by, bx, oy, (250, 222, 222))
    p.poly(pts, RED, 3)
    for px, py in pts:
        p.disc(px, py, 3, DARKRED)
    p.text(x + 8, y + 6, "$126,200  Oct 6 record", 1, MUTED)
    p.text(x + w - 150, y + h - 18, "$40,833  Sat low", 1, RED)


def scene_tanker(p, x, y, w, h):
    p.fill(x, y, w, h, SKY)
    p.fill(x, y + h - 26, w, 26, SEA)
    p.fill(x + 12, y + h - 44, w - 24, 16, (70, 70, 70))  # hull
    p.fill(x + 30, y + h - 58, 26, 14, (90, 90, 90))      # bridge
    p.tri(x + 60, y + h - 58, x + 76, y + 16, x + 92, y + h - 58, ORANGE)
    p.tri(x + 84, y + h - 58, x + 98, y + 28, x + 112, y + h - 58, YELLOW)
    p.tri(x + 120, y + h - 58, x + 134, y + 22, x + 148, y + h - 58, ORANGE)
    p.disc(x + 76, y + 10, 9, GREY)
    p.disc(x + 96, y + 6, 7, LIGHTGREY)
    p.disc(x + 120, y + 12, 8, GREY)


def scene_jet(p, x, y, w, h):
    p.fill(x, y, w, h, SKY)
    p.disc(x + w - 26, y + 18, 12, YELLOW)
    p.fill(x + 30, y + 34, 130, 10, (90, 96, 104))        # fuselage
    p.tri(x + 160, y + 34, x + 196, y + 39, x + 160, y + 44, (90, 96, 104))
    p.tri(x + 66, y + 44, x + 96, y + 44, x + 74, y + 66, (120, 126, 134))  # wing
    p.tri(x + 110, y + 44, x + 140, y + 44, x + 128, y + 66, (120, 126, 134))
    p.tri(x + 30, y + 34, x + 46, y + 26, x + 46, y + 44, (120, 126, 134))  # tail
    p.fill(x + 40, y + 36, 18, 6, (40, 60, 90))           # canopy
    for i in range(3):
        p.disc(x + 210 + i * 8, y + 52 + i * 6, 3, WHITE)  # smoke trail
    p.fill(x, y + h - 8, w, 8, SEA)


def scene_court(p, x, y, w, h):
    p.fill(x, y, w, h, LIGHTGREY)
    p.fill(x + 24, y + 18, w - 48, 10, (80, 80, 80))      # roof
    p.tri(x + 24, y + 18, x + w // 2, y + 2, x + w - 24, y + 18, (80, 80, 80))
    for cx in (x + 40, x + 84, x + 128, x + 172):
        p.fill(cx, y + 30, 10, h - 42, WHITE)             # columns
    p.fill(x + 24, y + h - 14, w - 48, 12, (80, 80, 80))  # steps
    # small flag
    p.vline(x + w - 34, y + 6, 26, INK, 2)
    for i in range(4):
        p.fill(x + w - 32, y + 8 + i * 5, 22, 2, RED if i % 2 == 0 else WHITE)


def scene_atom(p, x, y, w, h):
    p.fill(x, y, w, h, LIGHTGREEN)
    cx, cy = x + w // 2, y + h // 2 + 4
    p.fill(cx - 26, cy + 16, 52, 8, (90, 90, 90))         # base
    p.fill(cx - 20, cy - 6, 40, 24, (150, 150, 150))      # tower body
    p.tri(cx - 26, cy - 6, cx + 26, cy - 6, cx + 12, cy - 22, (150, 150, 150))
    p.tri(cx - 26, cy - 6, cx + 26, cy - 6, cx - 12, cy - 22, (150, 150, 150))
    p.disc(cx, cy + 6, 5, YELLOW)                        # core
    # lightning bolt
    p.tri(cx + 34, cy - 26, cx + 22, cy + 2, cx + 30, cy + 2, YELLOW)
    p.tri(cx + 30, cy + 2, cx + 18, cy + 26, cx + 28, cy + 2, YELLOW)


def scene_tunnel(p, x, y, w, h):
    p.fill(x, y, w, h, (60, 60, 64))
    p.fill(x + 20, y + 14, w - 40, h - 14, (28, 28, 30))  # tunnel mouth
    p.box(x + 20, y + 14, w - 40, h - 14, LIGHTGREY, 2)
    p.tri(x + 80, y + h - 12, x + 96, y + h - 52, x + 112, y + h - 12, ORANGE)
    p.tri(x + 104, y + h - 12, x + 118, y + h - 44, x + 132, y + h - 12, YELLOW)
    p.tri(x + 128, y + h - 12, x + 142, y + h - 50, x + 156, y + h - 12, ORANGE)
    p.disc(x + 118, y + 22, 8, GREY)
    p.fill(x + 24, y + h - 6, w - 48, 3, YELLOW)          # road line


def scene_mine(p, x, y, w, h):
    p.fill(x, y, w, h, (232, 220, 196))
    p.tri(x + 8, y + h - 10, x + 70, y + 12, x + 132, y + h - 10, BROWN)
    p.tri(x + 90, y + h - 10, x + 150, y + 26, x + 210, y + h - 10, (150, 110, 70))
    p.tri(x + 62, y + 20, x + 78, y + 20, x + 70, y + 8, WHITE)   # snow cap
    p.fill(x + 8, y + h - 10, w - 16, 10, (96, 66, 40))   # ground
    # warning triangle
    p.tri(x + 168, y + 18, x + 196, y + 18, x + 182, y + 44, YELLOW)
    p.box(x + 168, y + 18, 28, 26, INK, 1)
    p.text(x + 179, y + 24, "!", 1, INK)


SCENES = {
    "chart": scene_chart,
    "tanker": scene_tanker,
    "jet": scene_jet,
    "court": scene_court,
    "atom": scene_atom,
    "tunnel": scene_tunnel,
    "mine": scene_mine,
}


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "MARKETS - LEAD STORY",
    "headline": ["BITCOIN ROUT ROLLS", "INTO SUNDAY"],
    "body": (
        "Bitcoin traded near $43,935 at 05:19 UTC, down 24.5% in five sessions "
        "after falling to $40,833 on Saturday, its lowest since January 2024. "
        "Holders locked in $5B of losses in a day, the most ever. The slide "
        "followed a Dec 2 warning that AI advances could threaten current "
        "encryption. OpenAI and Anthropic said today they are speeding up "
        "protections."
    ),
    "source": "Finnhub / Binance prices - 6 Dec 2026",
    "scene": "chart",
}

GRID = [
    {
        "scene": "tanker",
        "headline": "FIVE TANKERS ABLAZE OFF HORMUZ",
        "body": (
            "Five oil tankers caught fire while moving crude between ships "
            "east of the strait, the IRGC Navy said."
        ),
        "source": "IRGC Navy via vietnam.vn - 6 Dec 2026",
    },
    {
        "scene": "jet",
        "headline": "F-16 DOWN OVER THE STRAIT",
        "body": (
            "A US fighter jet went down over the Strait of Hormuz. Washington "
            "is probing whether friendly fire brought it down."
        ),
        "source": "Manila Times - 6 Dec 2026",
    },
    {
        "scene": "court",
        "headline": "FIRST US MILITARY EXECUTION IN 65 YEARS",
        "body": (
            "Former Maj. Nidal Hasan was executed by firing squad at Fort Hood, "
            "Texas, on Saturday - the first since 1961."
        ),
        "source": "NBC News - 6 Dec 2026 (Sat event)",
    },
    {
        "scene": "atom",
        "headline": "ZAPORIZHZHIA PLANT BACK ON GRID",
        "body": (
            "The IAEA said the plant in south-east Ukraine is back on the grid "
            "after repairs to the Ferosplavna-1 line."
        ),
        "source": "IAEA via vietnam.vn - 6 Dec 2026",
    },
    {
        "scene": "tunnel",
        "headline": "TUNNEL FIRE KILLS 26 IN CHINA",
        "body": (
            "A blaze in an expressway tunnel in eastern China killed 26 people "
            "- the world's deadliest road tunnel fire."
        ),
        "source": "SimpleLife / Manila Times - 6 Dec 2026",
    },
    {
        "scene": "mine",
        "headline": "EIGHT KILLED AT PAKISTAN MINE",
        "body": (
            "Militants attacked the Reko Diq copper mine camp in Balochistan. "
            "Eight were killed and hostages taken."
        ),
        "source": "BBC / SimpleLife - 6 Dec 2026",
    },
]

FOOTER = [
    "ALSO TODAY: Trump warns firms not building in the US could face 300% tariffs.",
    "US stocks to trade 23 hours a day from 9pm ET tonight - Nvidia delays 10-Q filing.",
    "Sources: vietnam.vn, SimpleLife, CNN - 6 Dec 2026",
]


# ---------------------------------------------------------------- build
def build():
    p = Page(W, H, PAPER)

    # --- masthead
    p.text_c(W // 2, 30, "THE SUNDAY WORLD", 7, INK)
    p.hline(24, 108, W - 48, RULE, 3)
    p.hline(24, 114, W - 48, RULE, 1)
    p.text_c(W // 2, 122, "SUNDAY 6 DECEMBER 2026  -  WORLD NEWS IN ONE PAGE", 2, MUTED)

    # --- lead story
    p.text(24, 148, LEAD["kicker"], 2, RED)
    ly = 172
    for ln in LEAD["headline"]:
        p.text(24, ly, ln, 4, INK)
        ly += 34
    p.para(24, 248, LEAD["body"], 596, 2, INK, leading=18)
    p.text(24, 408, "Source: " + LEAD["source"], 2, MUTED)
    SCENES[LEAD["scene"]](p, 648, 148, 352, 272)
    p.text(648, 428, "BTC, USD - down almost two-thirds", 1, MUTED)
    p.text(648, 442, "from the $126,200 record of Oct 6.", 1, MUTED)
    p.hline(24, 462, W - 48, RULE, 2)

    # --- grid: 3 columns x 2 rows
    cw, ch, gx, gy = 317, 232, 12, 12
    for i, story in enumerate(GRID):
        col, row = i % 3, i // 3
        x = 24 + col * (cw + gx)
        y = 476 + row * (ch + gy)
        p.box(x, y, cw, ch, INK, 1)
        SCENES[story["scene"]](p, x + 1, y + 1, cw - 2, 76)
        ty = y + 86
        for ln in wrap_text(story["headline"], cw - 20, 2):
            p.text(x + 10, ty, ln, 2, INK)
            ty += 17
        ty += 4
        ty = p.para(x + 10, ty, story["body"], cw - 20, 2, INK, leading=17)
        p.text(x + 10, y + ch - 20, "Source: " + story["source"], 1, MUTED)

    # --- footer strip
    p.hline(24, 960, W - 48, RULE, 2)
    fy = 968
    for ln in FOOTER:
        p.text(24, fy, ln, 2, MUTED if ln.startswith("Sources") else INK)
        fy += 15

    return p


def main():
    page = build()
    n = write_png(page, "entry.png")
    print("entry.png: %dx%d, %d bytes" % (W, H, n))


if __name__ == "__main__":
    main()
