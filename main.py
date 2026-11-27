#!/usr/bin/env python3
"""news-image-20261127: draw one 1024x1024 editorial image summing up
Friday 27 November 2026 and write it to /output/entry.png.

Stdlib only. Deterministic: no randomness, no clock, no network, no files
read at run time. Run twice -> byte-identical output.

Design: a newspaper front page. Masthead names the day; a large top panel
for the Gulf war; five smaller panels (US storm, Ukraine, ECB, Delhi,
cricket) in a clean grid. All text is drawn with a 5x7 bitmap font defined
below, in capitals, so no glyph can ever come out garbled.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (20, 32, 43)
NAVY = (15, 42, 67)
NAVY2 = (23, 58, 88)
RED = (192, 57, 43)
RED2 = (231, 76, 60)
GOLD = (212, 160, 23)
GOLD2 = (232, 190, 60)
CREAM = (255, 252, 244)
SLATE = (52, 73, 94)
SKY = (174, 214, 241)
GREY = (133, 146, 158)
LIGHT = (234, 240, 245)
GREEN = (39, 174, 96)
DARKGREEN = (30, 100, 60)
TEAL = (23, 100, 110)
ORANGE = (230, 126, 34)
YELLOW = (241, 196, 15)
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, written as strings ('#' = on).
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}


def text_width(s, scale):
    """Pixel width of a string at the given integer scale."""
    return len(s) * 6 * scale - scale


def wrap(text, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.buf[0::3] = bytes([r]) * (self.w * self.h)
        self.buf[1::3] = bytes([g]) * (self.w * self.h)
        self.buf[2::3] = bytes([b]) * (self.w * self.h)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.buf[base:base + (x1 - x0) * 3] = row

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def border(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t < d <= r:
                    self.px(xx, yy, color)

    def triangle(self, p1, p2, p3, color):
        xs = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = xs
        for yy in range(y1, y3 + 1):
            if yy < y2:
                xa = x1 + (x2 - x1) * (yy - y1) / max(1, y2 - y1)
                xb = x1 + (x3 - x1) * (yy - y1) / max(1, y3 - y1)
            else:
                xa = x2 + (x3 - x2) * (yy - y2) / max(1, y3 - y2)
                xb = x1 + (x3 - x1) * (yy - y1) / max(1, y3 - y1)
            lo, hi = sorted([int(xa), int(xb)])
            self.rect(lo, yy, hi - lo + 1, 1, color)

    def text(self, x, y, s, color, string):
        # The font is capitals-only: fold everything to upper case so a
        # mixed-case source string can never render as question marks.
        string = string.upper()
        cx = x
        for ch in string:
            glyph = FONT.get(ch)
            if glyph is None:
                ch = '?'
                glyph = FONT['?']
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * s, y + row * s, s, s, color)
            cx += 6 * s
        return cx

    def text_centre(self, cx, y, s, color, string):
        self.text(cx - text_width(string, s) // 2, y, s, color, string)

    def block(self, x, y, max_w, scale, color, lines, leading=None):
        """Draw wrapped lines; returns the y just below the block."""
        lead = leading if leading is not None else int(9 * scale)
        yy = y
        for ln in lines:
            self.text(x, yy, scale, color, ln)
            yy += lead
        return yy


def png_bytes(c):
    """Encode the canvas as a PNG (colour type 2, filter 0 per row)."""
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.buf[y * stride:(y + 1) * stride]
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- helpers
def tag_chip(c, x, y, text, bg, fg=WHITE, scale=2):
    w = text_width(text, scale) + 16
    h = 7 * scale + 10
    c.rect(x, y, w, h, bg)
    c.text(x + 8, y + 5, scale, fg, text)
    return w, h


def headline_block(c, x, y, max_w, lines, scale, color, leading=None):
    lead = leading if leading is not None else int(8.5 * scale)
    yy = y
    for ln in lines:
        c.text(x, yy, scale, color, ln)
        yy += lead
    return yy


def summary_block(c, x, y, max_w, text, scale, color, max_lines):
    lines = wrap(text, max_w, scale)[:max_lines]
    return c.block(x, y, max_w, scale, color, lines, leading=int(8.5 * scale))


# ---------------------------------------------------------------- art: top story (Gulf)
def art_gulf(c, x, y, w, h):
    # sky and sea
    c.rect(x, y, w, h, NAVY2)
    sea_y = y + h - 84
    c.rect(x, sea_y, w, h - (sea_y - y), (10, 31, 51))
    c.hline(x, sea_y, w, (70, 110, 140), 2)
    # glow behind the fire
    c.circle(x + w // 2 - 30, sea_y - 46, 44, (120, 60, 20))
    c.circle(x + w // 2 - 30, sea_y - 46, 30, ORANGE)
    # tanker: hull, deck, superstructure, funnel
    hx, hy, hw, hh = x + 24, sea_y - 26, w - 48, 30
    c.rect(hx, hy, hw, hh, BLACK)
    c.rect(hx, hy, hw, 4, (40, 40, 44))
    c.rect(hx + hw - 92, hy - 30, 68, 30, CREAM)
    c.rect(hx + hw - 92, hy - 30, 68, 5, RED)
    for i in range(3):
        c.rect(hx + hw - 84 + i * 20, hy - 22, 10, 8, NAVY)
    c.rect(hx + hw - 130, hy - 44, 22, 44, (60, 60, 64))
    c.rect(hx + hw - 130, hy - 44, 22, 8, RED2)
    c.line(hx + 30, hy, hx + 30, hy - 34, (40, 40, 44), 3)
    # flames above the hull
    fx = x + w // 2 - 30
    c.triangle((fx - 34, sea_y - 26), (fx - 6, sea_y - 92), (fx + 6, sea_y - 26), RED2)
    c.triangle((fx - 6, sea_y - 26), (fx + 18, sea_y - 110), (fx + 34, sea_y - 26), YELLOW)
    c.triangle((fx + 2, sea_y - 26), (fx + 16, sea_y - 74), (fx + 30, sea_y - 26), ORANGE)
    # smoke
    c.circle(fx + 8, sea_y - 122, 12, GREY)
    c.circle(fx + 26, sea_y - 138, 9, GREY)
    # drone, upper right
    dx, dy = x + w - 78, y + 26
    c.rect(dx, dy + 8, 44, 8, BLACK)
    c.line(dx - 8, dy, dx + 52, dy + 16, BLACK, 2)
    c.line(dx - 8, dy + 16, dx + 52, dy, BLACK, 2)
    c.circle(dx - 8, dy, 4, BLACK)
    c.circle(dx + 52, dy, 4, BLACK)
    c.circle(dx - 8, dy + 16, 4, BLACK)
    c.circle(dx + 52, dy + 16, 4, BLACK)
    # waves
    for i, wy in enumerate((sea_y + 18, sea_y + 40, sea_y + 62)):
        xx = x + 14 + (i * 53) % 90
        c.line(xx, wy, xx + 46, wy, (70, 110, 140), 2)
        c.line(xx + 120, wy, xx + 166, wy, (70, 110, 140), 2)
        c.line(xx + 240, wy, xx + 286, wy, (70, 110, 140), 2)


# ---------------------------------------------------------------- art: storm
def art_storm(c, x, y, w, h):
    c.rect(x, y, w, h, (93, 109, 126))
    c.circle(x + 60, y + 26, 30, (70, 82, 96))
    c.circle(x + 110, y + 18, 36, (84, 96, 110))
    c.circle(x + 168, y + 30, 26, (70, 82, 96))
    c.rect(x, y + 44, w, h - 44, (74, 88, 104))
    # rain slashes
    for i in range(26):
        rx = x + 12 + (i * 37) % (w - 24)
        ry = y + 46 + (i * 23) % (h - 52)
        c.line(rx, ry, rx - 8, ry + 16, SKY, 2)
    # lightning bolt
    bx, by = x + w - 150, y + 6
    bolt = [(bx + 18, by), (bx - 6, by + 34), (bx + 8, by + 34),
            (bx - 10, by + 72), (bx + 22, by + 30), (bx + 8, by + 30),
            (bx + 30, by)]
    for i in range(len(bolt)):
        p, q = bolt[i], bolt[(i + 1) % len(bolt)]
        c.line(p[0], p[1], q[0], q[1], YELLOW, 3)
    # leaning power pole with drooping wire
    px, py = x + 52, y + h - 6
    c.line(px, py, px + 14, y + 14, (60, 42, 26), 5)
    c.line(px + 14, y + 14, px - 16, y + 22, (60, 42, 26), 4)
    c.line(px - 16, y + 22, px - 40, y + 44, (60, 42, 26), 2)
    c.line(px + 14, y + 14, px + 44, y + 22, (60, 42, 26), 4)
    c.line(px + 44, y + 22, px + 68, y + 46, (60, 42, 26), 2)


# ---------------------------------------------------------------- art: Ukraine
def art_ukraine(c, x, y, w, h):
    c.rect(x, y, w, h, (44, 62, 80))
    # stars
    for sx, sy in ((x + 30, y + 14), (x + 90, y + 22), (x + w - 60, y + 16),
                   (x + w - 120, y + 30), (x + 200, y + 10)):
        c.rect(sx, sy, 3, 3, WHITE)
    # pylon: two legs, crossarms, lattice
    cx = x + w // 2 - 40
    top = y + 8
    base = y + h - 4
    c.line(cx - 34, base, cx + 6, top, INK, 4)
    c.line(cx + 34, base, cx - 6, top, INK, 4)
    c.line(cx - 44, top + 26, cx + 44, top + 26, INK, 4)
    c.line(cx - 30, top + 44, cx + 30, top + 44, INK, 3)
    c.line(cx - 34, base, cx + 34, base - 40, INK, 2)
    c.line(cx + 34, base, cx - 34, base - 40, INK, 2)
    # sparks at the wires
    for sx, sy, ln in ((cx - 44, top + 26, 12), (cx + 44, top + 26, 10),
                       (cx, top + 2, 12)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1),
                       (1, -1), (-1, 1)):
            c.line(sx, sy, sx + dx * ln, sy + dy * ln, YELLOW, 2)
    # drone silhouette, upper right
    dx, dy = x + w - 66, y + 18
    c.rect(dx, dy + 6, 34, 6, BLACK)
    c.line(dx - 6, dy, dx + 40, dy + 12, BLACK, 2)
    c.line(dx - 6, dy + 12, dx + 40, dy, BLACK, 2)


# ---------------------------------------------------------------- art: ECB
def art_ecb(c, x, y, w, h):
    c.rect(x, y, w, h, (31, 97, 141))
    # temple on the left two thirds, so the euro coin clears the pediment
    tx, tw = x + 16, (w * 2) // 3
    c.triangle((tx, y + 34), (tx + tw, y + 34), (tx + tw // 2, y + 6), GOLD)
    c.rect(tx, y + 34, tw, 5, GOLD2)
    col_w, gap = 22, (tw - 4 * 22) // 3
    for i in range(4):
        cx0 = tx + i * (col_w + gap)
        c.rect(cx0, y + 44, col_w, h - 62, CREAM)
        c.rect(cx0 - 3, y + 39, col_w + 6, 5, CREAM)
        c.rect(cx0 - 3, y + h - 22, col_w + 6, 5, CREAM)
    c.rect(tx - 6, y + h - 16, tw + 12, 5, GOLD2)
    c.rect(tx - 12, y + h - 10, tw + 24, 5, GOLD)
    # euro coin, clear right of the temple
    ex, ey, er = x + w - 52, y + 30, 22
    c.circle(ex, ey, er, GOLD)
    c.ring(ex, ey, er, GOLD2, 3)
    c.rect(ex - er - 2, ey - 8, er + 4, 16, (31, 97, 141))
    c.rect(ex - 12, ey - 6, 24, 4, NAVY)
    c.rect(ex - 12, ey + 4, 24, 4, NAVY)


# ---------------------------------------------------------------- art: Delhi
def art_delhi(c, x, y, w, h):
    c.rect(x, y, w, h, TEAL)
    # shield with a check
    sx, sy = x + 26, y + 8
    sw, sh = 74, 84
    c.triangle((sx, sy), (sx + sw, sy), (sx + sw // 2, sy + 26), GOLD)
    c.rect(sx, sy + 22, sw, sh - 22, GOLD)
    c.triangle((sx, sy + sh - 26), (sx + sw, sy + sh - 26),
               (sx + sw // 2, sy + sh), GOLD)
    c.triangle((sx + 7, sy + 7), (sx + sw - 7, sy + 7),
               (sx + sw // 2, sy + 28), (212, 160, 23))
    c.rect(sx + 7, sy + 26, sw - 14, sh - 30, (212, 160, 23))
    c.triangle((sx + 7, sy + sh - 30), (sx + sw - 7, sy + sh - 30),
               (sx + sw // 2, sy + sh - 7), (212, 160, 23))
    c.line(sx + 18, sy + 48, sx + 32, sy + 62, WHITE, 5)
    c.line(sx + 32, sy + 62, sx + 58, sy + 30, WHITE, 5)
    # phones with red screens, right side
    for i, (px, py) in enumerate(((x + w - 118, y + 16), (x + w - 66, y + 34),
                                  (x + w - 96, y + 58))):
        c.rect(px, py, 34, 52, (16, 24, 32))
        c.rect(px + 4, py + 6, 26, 34, RED2)
        c.line(px + 10, py + 12, px + 24, py + 34, WHITE, 3)
        c.line(px + 24, py + 12, px + 10, py + 34, WHITE, 3)
        c.rect(px + 12, py + 44, 10, 3, GREY)


# ---------------------------------------------------------------- art: cricket
def art_cricket(c, x, y, w, h):
    c.rect(x, y, w, h, DARKGREEN)
    # pitch strip
    c.rect(x, y + h - 34, w, 34, (196, 164, 110))
    c.rect(x, y + h - 34, w, 3, CREAM)
    # stumps and bails
    sx = x + 44
    for i in range(3):
        c.rect(sx + i * 12, y + h - 66, 7, 32, YELLOW)
    c.rect(sx + 2, y + h - 70, 8, 4, YELLOW)
    c.rect(sx + 16, y + h - 70, 8, 4, YELLOW)
    # bat: blade + handle, leaning
    c.line(x + w - 120, y + h - 10, x + w - 84, y + 22, (160, 110, 60), 9)
    c.line(x + w - 84, y + 22, x + w - 72, y + 8, (90, 60, 30), 5)
    # red ball
    c.circle(x + w - 52, y + h - 52, 13, RED2)
    c.circle(x + w - 52, y + h - 52, 13, RED2)
    c.line(x + w - 60, y + h - 58, x + w - 44, y + h - 46, (255, 255, 255), 2)
    # grass tufts
    for gx in (x + 130, x + 170, x + 210, x + w - 150):
        c.line(gx, y + h - 36, gx - 4, y + h - 48, GREEN, 2)
        c.line(gx, y + h - 36, gx + 4, y + h - 48, GREEN, 2)


# ---------------------------------------------------------------- layout
def small_panel(c, x, y, w, h, art, art_h, tag, tag_bg, tag_fg,
                head, hscale, summary, sum_lines, sum_lead=25):
    c.rect(x, y, w, h, CREAM)
    c.border(x, y, w, h, INK, 2)
    art(c, x + 2, y + 2, w - 4, art_h)
    tag_chip(c, x + 10, y + 10, tag, tag_bg, fg=tag_fg, scale=2)
    yy = headline_block(c, x + 12, y + art_h + 12, w - 24, head, hscale,
                        INK, leading=int(8.5 * hscale))
    lines = wrap(summary, w - 24, 3)[:sum_lines]
    c.block(x + 12, yy + 6, w - 24, 3, SLATE, lines, leading=sum_lead)


def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.rect(0, 0, W, 92, NAVY)
    c.text_centre(W // 2, 12, 2, GOLD, "THE WORLD IN ONE PICTURE")
    c.text_centre(W // 2, 36, 5, WHITE, "FRIDAY 27 NOVEMBER 2026")
    c.rect(0, 88, W, 4, GOLD)

    # ---- top story: the Gulf war
    tx, ty, tw, th = 12, 100, 1000, 300
    c.rect(tx, ty, tw, th, NAVY)
    c.border(tx, ty, tw, th, GOLD, 2)
    art_gulf(c, 660, ty + 12, 340, th - 24)
    tag_chip(c, 676, ty + 24, "BRENT $97", GOLD, fg=INK, scale=2)
    tag_chip(c, tx + 16, ty + 16, "MIDDLE EAST", RED, scale=2)
    headline_block(c, tx + 16, ty + 52, 620, ["GULF WAR WIDENS"], 5, WHITE)
    summary_block(
        c, tx + 16, ty + 104, 612,
        "Trump claims 'victory at hand' and offers Tehran a deal. "
        "Iran denies the Kuwait attack that killed two Italians. "
        "Two tankers hit mines and burn in Hormuz; Brent crude nears $97.",
        3, WHITE, 6)

    # ---- row 1: storm | Ukraine
    small_panel(c, 12, 408, 494, 264, art_storm, 76, "USA", (31, 97, 141),
                WHITE, ["STORM WRECKS", "THANKSGIVING"], 4,
                "724,000 without power, 400+ flights cancelled; "
                "Macy's parade postponed, a first in 100 years.", 4)
    small_panel(c, 518, 408, 494, 264, art_ukraine, 76, "UKRAINE", GOLD, INK,
                ["KYIV BRACES FOR", "NEW MASS STRIKE"], 4,
                "Zelensky warns of a new mass strike on the grid; "
                "overnight missiles and 113 drones hit 20 sites.", 4)

    # ---- row 2: ECB | Delhi | cricket
    small_panel(c, 12, 680, 326, 312, art_ecb, 120, "EUROPE", NAVY, WHITE,
                ["EUROPE PICKS", "NEW ECB CHIEF"], 3,
                "Spain's Pablo Hernandez de Cos succeeds Lagarde "
                "in February.", 4)
    small_panel(c, 350, 680, 326, 312, art_delhi, 120, "ASIA", TEAL, WHITE,
                ["164 FREED FROM", "CYBER SLAVERY"], 3,
                "Delhi police free 164 Indonesians and Malaysians.", 5, sum_lead=24)
    small_panel(c, 686, 680, 326, 312, art_cricket, 120, "SPORT", GREEN,
                WHITE, ["LATHAM'S FIFTY", "STEADIES NZ"], 3,
                "New Zealand bat first on day one in Christchurch; "
                "debutant Brar strikes.", 5, sum_lead=24)

    # ---- footer
    c.text_centre(W // 2, 1002, 2, INK,
                  "SOURCES: REUTERS - AL JAZEERA - NDTV - WSJ - DAWN")
    return c


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
