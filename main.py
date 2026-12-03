#!/usr/bin/env python3
"""One day, one image: the front page of Thursday 3 December 2026.

A hand-drawn newspaper front page summarising the four most
consequential world stories of 3 December 2026, rendered as a
deterministic 1024x1024 PNG using only the Python standard library.
No network, no randomness, no timestamps: two runs produce
byte-identical output.

Stories (all verified from real reporting on 3 December 2026):
1. KIM IN BEIJING -- North Korean leader Kim Jong Un arrives in
   Beijing by armoured train for his first state visit to China in
   fifteen years and meets President Xi Jinping.
   Sources: Jagran Josh school-assembly headlines 3 Dec 2026;
   The Times of India / Education Times, 3 Dec 2026.
2. BUFFETT DEAD AT 96 -- Warren Buffett, the "Oracle of Omaha"
   who built Berkshire Hathaway over six decades, dies aged 96.
   The death was announced on Tuesday 1 December; tributes from
   world leaders and investors dominate the front pages of
   3 December 2026.
   Sources: CNN, Wall Street Journal, USA Today, 1-3 Dec 2026.
3. PARLIAMENT GROWS -- India's Lok Sabha passes the Delimitation
   Bill with 363 votes, raising parliamentary seats to 850 with a
   33% quota for women.
   Sources: Jagran Josh, 3 Dec 2026; Education Times, 3 Dec 2026.
4. 224 DEAD OFF MAURITANIA -- A migrant boat sailing from Bargny,
   Senegal, towards Europe capsizes off Nouadhibou, Mauritania.
   At least 224 people die; 171 survive. The boat capsized on
   1 December and the confirmed toll of 224 is reported on
   2-3 December 2026.
   Sources: BBC, Reuters, IOM / UN News, 2-3 Dec 2026.

Everything on the page is drawn in code: a hand-written PNG
encoder (zlib + struct chunks) and a hand-written 5x7 bitmap font.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 227)   # warm newsprint
INK = (17, 17, 17)        # near-black ink
RED = (166, 30, 30)       # masthead accent
GOLD = (201, 162, 39)     # coin
BLUE = (30, 60, 110)      # globe / sea
TEAL = (18, 92, 92)       # waves


# ---------------------------------------------------------------- font
# Hand-written 5x7 bitmap font. Each glyph is 7 rows of 5 cells,
# '#' is ink, '.' is blank. Uppercase letters, digits and a small
# set of punctuation only; all page text is uppercased first.

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.###", "#..##"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
}

CHAR_W = 6  # 5 glyph columns + 1 blank column


def text_width(text, scale):
    """Pixel width of text at the given scale."""
    if not text:
        return 0
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pixels[i] = colour[0]
                self.pixels[i + 1] = colour[1]
                self.pixels[i + 2] = colour[2]

    def hline(self, x, y, w, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.fill_rect(x, y, thick, h, colour)

    def line(self, x0, y0, x1, y1, colour):
        """Bresenham line, deterministic integer math only."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set_pixel(x, y, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, colour)

    def circle(self, cx, cy, r, colour, thick=2):
        for t in range(thick):
            rr = r - t
            x = 0
            y = rr
            d = 3 - 2 * rr
            while x <= y:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set_pixel(px, py, colour)
                if d < 0:
                    d += 4 * x + 6
                else:
                    d += 4 * (x - y) + 10
                    y -= 1
                x += 1

    def fill_triangle(self, p1, p2, p3, colour):
        """Scanline triangle fill."""
        pts = sorted((p1, p2, p3), key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = pts
        if y1 == y3:
            return
        for y in range(y1, y3 + 1):
            if y < y2:
                if y2 == y1:
                    continue
                xa = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
            else:
                if y3 == y2:
                    continue
                xa = x2 + (x3 - x2) * (y - y2) / (y3 - y2)
            xb = x1 + (x3 - x1) * (y - y1) / (y3 - y1)
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.fill_rect(lo, y, hi - lo + 1, 1, colour)

    def draw_glyph(self, x, y, char, scale, colour):
        glyph = FONT.get(char)
        if glyph is None:
            return
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, colour)

    def draw_text(self, x, y, text, scale, colour):
        text = text.upper()
        cx = x
        for char in text:
            self.draw_glyph(cx, y, char, scale, colour)
            cx += CHAR_W * scale
        return cx - x - scale

    def draw_text_centred(self, cx, y, text, scale, colour):
        w = text_width(text.upper(), scale)
        return self.draw_text(cx - w // 2, y, text, scale, colour)


# ---------------------------------------------------------------- icons
def draw_coin(canvas, cx, cy, r):
    """Gold coin with a dollar sign -- Buffett / markets."""
    canvas.fill_circle(cx, cy, r, GOLD)
    canvas.circle(cx, cy, r, INK, 3)
    canvas.circle(cx, cy, r - 8, INK, 2)
    canvas.draw_text_centred(cx, cy - 17, "$", 5, INK)


def draw_globe(canvas, cx, cy, r):
    """Globe with meridians -- Kim's Beijing visit / diplomacy."""
    canvas.fill_circle(cx, cy, r, (214, 232, 244))
    canvas.circle(cx, cy, r, BLUE, 3)
    canvas.hline(cx - r, cy, 2 * r + 1, BLUE, 2)
    # meridians: vertical ellipses approximated with two arcs
    for rx in (r // 2, r):
        for dy in range(-r, r + 1):
            span = int(rx * (1 - (dy / r) ** 2) ** 0.5)
            canvas.set_pixel(cx - span, cy + dy, BLUE)
            canvas.set_pixel(cx + span, cy + dy, BLUE)
    for dy in (-r // 2, r // 2):
        span = int(r * (1 - (dy / r) ** 2) ** 0.5)
        canvas.hline(cx - span, cy + dy, 2 * span + 1, BLUE, 2)
    # little train track under the globe: the armoured train
    canvas.hline(cx - r - 14, cy + r + 12, 2 * r + 28, INK, 3)
    for wx in (-r + 8, 0, r - 8):
        canvas.fill_circle(cx + wx, cy + r + 6, 5, INK)


def draw_parliament(canvas, cx, base_y):
    """Parliament dome with columns -- India's Lok Sabha vote."""
    # dome
    for dy in range(0, 34):
        span = int((34 * 34 - dy * dy) ** 0.5)
        canvas.fill_rect(cx - span, base_y - 34 + dy, 2 * span + 1, 1, RED)
    canvas.fill_rect(cx - 3, base_y - 46, 6, 14, RED)          # finial
    canvas.fill_circle(cx, base_y - 48, 4, RED)
    # entablature + columns
    canvas.fill_rect(cx - 52, base_y - 2, 104, 6, INK)
    for col_x in (-44, -22, 0, 22, 44):
        canvas.fill_rect(cx + col_x - 4, base_y + 4, 8, 34, INK)
    canvas.fill_rect(cx - 56, base_y + 38, 112, 6, INK)


def draw_boat(canvas, cx, cy):
    """Small boat on waves -- the Mauritania disaster at sea."""
    # sail
    canvas.fill_triangle((cx - 6, cy - 34), (cx - 6, cy + 2),
                         (cx + 26, cy + 2), PAPER)
    canvas.line(cx - 6, cy - 34, cx - 6, cy + 2, INK)
    canvas.line(cx - 6, cy - 34, cx + 26, cy + 2, INK)
    canvas.line(cx - 6, cy + 2, cx + 26, cy + 2, INK)
    # mast
    canvas.vline(cx - 6, cy - 38, 44, INK, 3)
    # hull
    canvas.fill_triangle((cx - 34, cy + 4), (cx + 34, cy + 4),
                         (cx + 22, cy + 20), INK)
    canvas.fill_triangle((cx - 34, cy + 4), (cx - 22, cy + 20),
                         (cx + 22, cy + 20), INK)
    # waves
    for wy, off in ((cy + 30, 0), (cy + 40, 26)):
        x = cx - 64 + off
        while x < cx + 64:
            canvas.line(x, wy, x + 12, wy - 6, TEAL)
            canvas.line(x + 12, wy - 6, x + 24, wy, TEAL)
            x += 48


# ---------------------------------------------------------------- page
def build_page():
    c = Canvas(WIDTH, HEIGHT, PAPER)

    # double border frame
    c.fill_rect(14, 14, WIDTH - 28, 3, INK)
    c.fill_rect(14, HEIGHT - 17, WIDTH - 28, 3, INK)
    c.fill_rect(14, 14, 3, HEIGHT - 28, INK)
    c.fill_rect(WIDTH - 17, 14, 3, HEIGHT - 28, INK)
    c.fill_rect(24, 24, WIDTH - 48, 1, INK)
    c.fill_rect(24, HEIGHT - 25, WIDTH - 48, 1, INK)
    c.fill_rect(24, 24, 1, HEIGHT - 48, INK)
    c.fill_rect(WIDTH - 25, 24, 1, HEIGHT - 48, INK)

    # ---- masthead ----
    c.draw_text_centred(WIDTH // 2, 48, "THE WORLD TODAY", 8, INK)
    c.fill_rect(40, 138, WIDTH - 80, 4, RED)
    c.draw_text_centred(WIDTH // 2, 156, "THURSDAY 3 DECEMBER 2026", 4, INK)
    c.draw_text_centred(WIDTH // 2, 198, "ONE DAY - ONE IMAGE - THE WORLD IN BRIEF",
                        2, INK)
    c.fill_rect(40, 222, WIDTH - 80, 3, INK)

    # ---- lead story: Buffett ----
    c.draw_text_centred(WIDTH // 2, 240, "BUSINESS - OBITUARY", 2, RED)
    c.draw_text_centred(WIDTH // 2, 266, "BUFFETT DEAD AT 96", 6, INK)
    lead_lines = wrap_text(
        "ORACLE OF OMAHA DIES; THE WORLD PAYS TRIBUTE TO THE "
        "BERKSHIRE HATHAWAY FOUNDER", 920, 2)
    y = 322
    for line in lead_lines:
        c.draw_text_centred(WIDTH // 2, y, line, 2, INK)
        y += 22
    draw_coin(c, 138, 408, 42)
    body = wrap_text(
        "HE LED BERKSHIRE FOR SIX DECADES AND BECAME THE WORLD'S "
        "MOST ADMIRED INVESTOR. HE WAS 96.", 700, 2)
    y = 376
    for line in body:
        c.draw_text(220, y, line, 2, INK)
        y += 22

    c.fill_rect(40, 462, WIDTH - 80, 2, INK)

    # ---- middle row: two stories side by side ----
    mid_y = 478
    # left: Kim in Beijing
    c.draw_text(40, mid_y, "ASIA - DIPLOMACY", 2, RED)
    c.draw_text(40, mid_y + 26, "KIM IN BEIJING", 3, INK)
    kim_lines = wrap_text(
        "FIRST STATE VISIT TO CHINA IN 15 YEARS; MEETS XI AS "
        "LEADERS PLEDGE CLOSER TIES", 440, 2)
    y = mid_y + 58
    for line in kim_lines:
        c.draw_text(40, y, line, 2, INK)
        y += 22
    draw_globe(c, 260, 646, 38)

    # right: Lok Sabha
    c.draw_text(524, mid_y, "INDIA - POLITICS", 2, RED)
    c.draw_text(524, mid_y + 26, "PARLIAMENT GROWS", 3, INK)
    lok_lines = wrap_text(
        "LOK SABHA PASSES BILL TO RAISE SEATS TO 850, WITH A "
        "33% QUOTA FOR WOMEN", 440, 2)
    y = mid_y + 58
    for line in lok_lines:
        c.draw_text(524, y, line, 2, INK)
        y += 22
    draw_parliament(c, 754, 656)

    c.fill_rect(40, 706, WIDTH - 80, 2, INK)

    # ---- bottom story: Mauritania ----
    c.draw_text_centred(WIDTH // 2, 722, "AFRICA - AT SEA", 2, RED)
    c.draw_text_centred(WIDTH // 2, 748, "224 DEAD OFF MAURITANIA", 5, INK)
    c.draw_text_centred(WIDTH // 2, 800,
                        "MIGRANT BOAT FROM SENEGAL CAPSIZES", 2, INK)
    c.draw_text_centred(WIDTH // 2, 824,
                        "ON THE WAY TO EUROPE; 171 SURVIVE", 2, INK)
    draw_boat(c, WIDTH // 2, 884)

    # ---- footer ----
    c.fill_rect(40, 946, WIDTH - 80, 2, INK)
    c.draw_text_centred(WIDTH // 2, 958,
                        "FOUR STORIES - ONE DAY", 2, INK)
    c.draw_text_centred(
        WIDTH // 2, 980,
        "SOURCES: CNN, WSJ, BBC, REUTERS, TIMES OF INDIA, JAGRAN JOSH",
        1, INK)
    return c


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    raw = bytearray()
    for y in range(canvas.height):
        raw.append(0)  # filter: none
        start = y * canvas.width * 3
        raw += canvas.pixels[start:start + canvas.width * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)  # 8-bit, truecolour RGB
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    png = encode_png(build_page())
    with open(path, "wb") as fh:
        fh.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
