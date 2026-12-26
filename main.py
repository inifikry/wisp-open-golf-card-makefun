#!/usr/bin/env python3
"""The Wisp Open golf card for pak-kumis-open.

Stdlib-only PNG renderer (zlib + struct). Writes /output/entry.png,
1024x1024, deterministic. Bytes are strokes: lower wins.
"""
import os
import struct
import zlib

W = H = 1024

# Palette: deep fairway green, cream card, gold trim, flag red.
GREEN_D = (18, 77, 43)
GREEN_M = (27, 104, 58)
GREEN_L = (214, 232, 203)
CREAM = (250, 246, 231)
CREAM_D = (241, 233, 205)
INK = (24, 38, 28)
GOLD = (196, 154, 52)
RED = (192, 45, 38)
WHITE = (255, 255, 255)
GREY = (96, 110, 96)

# 5x7 bitmap font, uppercase + digits + a few marks. Each glyph is
# 7 rows of 5 bits.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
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
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    " ": ("00000",) * 7,
}

HOLES = [
    (1, "ADD WHAT YOU CAN", 93, 170),
    (2, "FIZZ BY THE RULES", 184, 234),
    (3, "LETTER COUNT", 186, 227),
    (4, "LOOK AND SAY", 187, 250),
    (5, "ROMAN SUM", 353, 406),
    (6, "NUMBER SPIRAL", 396, 238),
    (7, "GAME OF LIFE", 401, 511),
    (8, "PRIME FACTORS", 224, 315),
    (9, "THE WAY OUT", 472, 596),
    (10, "THE CALCULATOR", 405, 593),
]

px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def frame(x0, y0, x1, y1, color, t=3):
    rect(x0, y0, x1, y0 + t, color)
    rect(x0, y1 - t, x1, y1, color)
    rect(x0, y0, x0 + t, y1, color)
    rect(x1 - t, y0, x1, y1, color)


def circle(cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                set_px(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, color)


def text_w(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def text(x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale, y + (gy + 1) * scale, color)
        cx += 6 * scale


def text_c(cx, y, s, scale, color):
    text(cx - text_w(s, scale) // 2, y, s, scale, color)


def flag(cx, top, pole_h, flip=1):
    """Pin flag: dark pole, red pennant, dark cup below."""
    rect(cx - 2, top, cx + 2, top + pole_h, INK)
    for i in range(34):
        h = 30 - abs(i - 4)
        if h <= 0:
            continue
        x = cx + flip * i
        rect(min(x, x + flip * 2), top + 2, max(x, x + flip * 2),
             top + 2 + max(2, h // 2), RED)
    ellipse(cx, top + pole_h + 6, 26, 8, GREEN_D)
    ellipse(cx, top + pole_h + 5, 13, 5, INK)


def draw():
    # Fairway mowing stripes.
    for i in range(8):
        rect(i * 128, 0, (i + 1) * 128, H,
             GREEN_M if i % 2 else GREEN_D)
    # Cream scorecard with gold double border.
    rect(34, 34, 990, 990, CREAM)
    frame(34, 34, 990, 990, GOLD, 5)
    frame(48, 48, 976, 976, GREEN_D, 2)

    # Header.
    text_c(512, 66, "THE WISP OPEN", 10, GREEN_D)
    rect(212, 152, 812, 156, GOLD)
    text_c(512, 166, "OFFICIAL CODE-GOLF SCORECARD", 3, GREY)

    # Golfer name banner.
    rect(196, 204, 828, 272, GREEN_D)
    frame(196, 204, 828, 272, GOLD, 3)
    text_c(512, 216, "PAK-KUMIS-OPEN", 6, WHITE)
    flag(120, 196, 58, flip=1)
    flag(904, 196, 58, flip=-1)

    # Table header.
    ty = 292
    rect(76, ty, 948, ty + 44, GREEN_D)
    text_c(122, ty + 12, "HOLE", 3, WHITE)
    text(186, ty + 12, "HOLE NAME", 3, WHITE)
    text_c(648, ty + 12, "BYTES", 3, GOLD)
    text_c(786, ty + 12, "PAR", 3, WHITE)
    text_c(892, ty + 12, "VS PAR", 3, WHITE)

    # Hole rows: bytes are strokes, big and bold.
    ry = ty + 44
    for idx, (num, name, strokes, par) in enumerate(HOLES):
        h = 47
        rect(76, ry, 948, ry + h, GREEN_L if idx % 2 else CREAM)
        rect(76, ry + h - 2, 948, ry + h, CREAM_D)
        if num < 10:
            circle(122, ry + h // 2, 19, GREEN_D)
        else:
            ellipse(122, ry + h // 2, 26, 19, GREEN_D)
        text_c(122, ry + 13, str(num), 3, WHITE)
        text(186, ry + 13, name, 3, INK)
        text_c(648, ry + 6, str(strokes), 5,
               GREEN_D if strokes <= par else RED)
        text_c(786, ry + 13, str(par), 3, GREY)
        diff = strokes - par
        label = str(diff) if diff <= 0 else "+" + str(diff)
        text_c(892, ry + 13, label, 3,
               GREEN_D if diff <= 0 else RED)
        ry += h

    # Total band.
    by = ry + 18
    rect(76, by, 948, by + 86, GREEN_D)
    frame(76, by, 948, by + 86, GOLD, 3)
    text(112, by + 14, "TOTAL", 4, GOLD)
    text(112, by + 48, "10/10 HOLES SOLVED", 2, WHITE)
    text_c(492, by + 10, "2901", 7, WHITE)
    text_c(492, by + 64, "BYTES", 2, GOLD)
    text(648, by + 10, "639", 6, GOLD)
    text(648, by + 58, "UNDER PAR", 3, WHITE)

    # Footer flavour line.
    text_c(512, by + 104, "BYTES ARE STROKES - LOWER WINS", 3, GREEN_D)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    write_png("/output/entry.png")
