"""Sofa Fluff Denial: the defendant takes the stand.

Pure standard library editorial cartoon. A golden retriever sits proudly
on the exploded sofa cushion wearing a wig of cushion fluff like a judge,
one paw raised in oath, the other on its heart, declaring it has never
seen this sofa before. Writes a 1024x1024 PNG to /output/entry.png.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

INK = (52, 38, 30)
WALL = (238, 226, 205)
WALL_DARK = (222, 206, 178)
FLOOR = (150, 104, 72)
FLOOR_DARK = (128, 86, 58)
SOFA = (38, 104, 110)
SOFA_DARK = (27, 78, 86)
SOFA_LIGHT = (58, 132, 136)
GOLD = (228, 164, 70)
GOLD_DARK = (188, 122, 42)
GOLD_LIGHT = (246, 198, 110)
CREAM = (252, 236, 202)
FLUFF = (253, 251, 246)
FLUFF_SHADE = (214, 208, 196)
PINK = (238, 140, 140)
RED = (196, 62, 58)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(rgb) * (min(W, x1) - max(0, x0))
        px[base + max(0, x0) * 3: base + min(W, x1) * 3] = row


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(cy - ry, cy + ry + 1):
        if ry == 0:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = int(rx * math.sqrt(1 - t * t))
        rect(cx - half, y, cx + half + 1, y + 1, rgb)


def outlined_ellipse(cx, cy, rx, ry, rgb, width=6):
    ellipse(cx, cy, rx + width, ry + width, INK)
    ellipse(cx, cy, rx, ry, rgb)


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, rgb)


def outlined_rrect(x0, y0, x1, y1, r, rgb, width=6):
    rrect(x0 - width, y0 - width, x1 + width, y1 + width, r + width, INK)
    rrect(x0, y0, x1, y1, r, rgb)


def poly(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            rect(int(a), y, int(b) + 1, y + 1, rgb)


def line(x0, y0, x1, y1, width, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        ellipse(int(x0 + (x1 - x0) * s / steps),
                int(y0 + (y1 - y0) * s / steps), width, width, rgb)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, rgb):
    steps = 90
    for s in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * s / steps)
        ellipse(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)),
                width, width, rgb)


def fluff(cx, cy, r):
    blobs = [(0, 0, r), (-r, r // 3, r * 2 // 3), (r, r // 3, r * 2 // 3),
             (-r // 2, -r // 2, r * 3 // 5), (r // 2, -r // 2, r * 3 // 5)]
    for dx, dy, rr in blobs:
        ellipse(cx + dx, cy + dy, rr + 4, rr + 4, FLUFF_SHADE)
    for dx, dy, rr in blobs:
        ellipse(cx + dx, cy + dy, rr, rr, FLUFF)


# 5x7 bitmap font, only the letters the cartoon needs.
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, cx, cy, scale, rgb):
    x = cx - text_width(s, scale) // 2
    y = cy - 7 * scale // 2
    for ch in s:
        glyph = FONT[ch]
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(x + col_i * scale, y + row_i * scale,
                         x + (col_i + 1) * scale, y + (row_i + 1) * scale, rgb)
        x += 6 * scale


def draw_room():
    rect(0, 0, W, 760, WALL)
    for x in range(0, W, 128):  # wallpaper stripes
        rect(x, 0, x + 34, 760, WALL_DARK)
    rect(0, 740, W, 764, INK)
    rect(0, 764, W, H, FLOOR)
    for y in range(800, H, 52):
        rect(0, y, W, y + 5, FLOOR_DARK)
    # Rug under the crime scene.
    outlined_ellipse(512, 928, 430, 78, (172, 74, 66), 6)
    ellipse(512, 928, 372, 56, (196, 96, 82))
    # Framed picture, knocked crooked by the explosion.
    poly([(96, 96), (300, 72), (316, 252), (112, 276)], INK)
    poly([(112, 110), (288, 90), (300, 238), (126, 258)], (250, 244, 224))
    ellipse(206, 168, 52, 40, GOLD_LIGHT)
    ellipse(188, 158, 8, 10, INK)
    ellipse(224, 158, 8, 10, INK)
    arc(206, 178, 26, 18, 15, 165, 4, INK)


def draw_sofa():
    # Backrest and arms behind the dog.
    outlined_rrect(120, 330, 904, 700, 70, SOFA, 7)
    outlined_rrect(170, 380, 470, 640, 46, SOFA_LIGHT, 5)
    outlined_rrect(554, 380, 854, 640, 46, SOFA_LIGHT, 5)
    outlined_rrect(72, 500, 238, 820, 64, SOFA_DARK, 7)
    outlined_rrect(786, 500, 952, 820, 64, SOFA_DARK, 7)
    # Seat base.
    outlined_rrect(150, 680, 874, 850, 40, SOFA, 7)
    # The exploded centre cushion: torn fabric flaps and a burst seam.
    poly([(330, 690), (512, 620), (470, 800), (320, 820)], SOFA_DARK)
    poly([(694, 690), (512, 620), (554, 800), (704, 820)], SOFA_DARK)
    poly([(330, 690), (512, 620), (470, 800), (320, 820)], SOFA)
    # Torn cushion flaps splayed out beside the dog, stuffing spilling.
    poly([(150, 660), (330, 600), (360, 780), (190, 830)], INK)
    poly([(162, 664), (322, 612), (348, 768), (198, 814)], SOFA_LIGHT)
    poly([(874, 660), (694, 600), (664, 780), (834, 830)], INK)
    poly([(862, 664), (702, 612), (676, 768), (826, 814)], SOFA_LIGHT)
    # Exposed springs popping out of the wreck.
    for sx in (262, 762):
        for i in range(4):
            arc(sx, 700 - i * 26, 30, 16, 0, 360, 5, (90, 90, 96))
    # Fluff drifts all over the seat and floor.
    for cx, cy, r in [(250, 720, 54), (790, 716, 58), (180, 850, 62),
                      (850, 856, 66), (330, 890, 52), (700, 896, 56),
                      (512, 930, 60), (120, 640, 40), (908, 636, 42),
                      (420, 820, 44), (612, 826, 46)]:
        fluff(cx, cy, r)


def draw_dog():
    # Tail wagging out from behind, caught mid-wag.
    line(660, 780, 820, 700, 34, INK)
    line(660, 780, 820, 700, 26, GOLD)
    ellipse(828, 694, 44, 34, GOLD_LIGHT)
    # Sitting body, chest out with pride.
    outlined_ellipse(512, 690, 196, 210, GOLD, 7)
    ellipse(512, 720, 128, 150, CREAM)
    # Haunches and front legs planted in the fluff.
    outlined_ellipse(356, 820, 96, 66, GOLD_DARK, 6)
    outlined_ellipse(668, 820, 96, 66, GOLD_DARK, 6)
    outlined_rrect(428, 720, 492, 884, 30, GOLD, 6)
    outlined_rrect(532, 720, 596, 884, 30, GOLD, 6)
    for fx in (460, 564):  # paws with toe lines
        outlined_ellipse(fx, 892, 52, 30, GOLD_LIGHT, 6)
        line(fx - 18, 874, fx - 18, 898, 4, INK)
        line(fx + 18, 874, fx + 18, 898, 4, INK)
    # Left paw raised in oath (viewer right), right paw on heart.
    line(640, 620, 770, 470, 40, INK)
    line(640, 620, 770, 470, 31, GOLD)
    outlined_ellipse(782, 448, 52, 62, GOLD_LIGHT, 6)
    for dx in (-30, 0, 30):  # oath paw toes
        ellipse(782 + dx, 392, 15, 22, GOLD_LIGHT)
        arc(782 + dx, 392, 15, 22, 180, 360, 4, INK)
    line(400, 610, 470, 672, 42, INK)
    line(400, 610, 470, 672, 33, GOLD)
    outlined_ellipse(482, 680, 46, 38, GOLD_LIGHT, 6)
    # Ears, big and floppy.
    outlined_ellipse(338, 392, 74, 150, GOLD_DARK, 7)
    outlined_ellipse(686, 392, 74, 150, GOLD_DARK, 7)
    ellipse(352, 410, 40, 104, GOLD)
    ellipse(672, 410, 40, 104, GOLD)
    # Head held high.
    outlined_ellipse(512, 396, 188, 172, GOLD, 7)
    ellipse(512, 330, 150, 96, GOLD_LIGHT)
    # Muzzle with a smug, serene smile.
    outlined_ellipse(512, 486, 104, 74, CREAM, 6)
    outlined_ellipse(512, 452, 42, 30, INK, 3)
    ellipse(498, 442, 13, 9, (255, 255, 255))
    line(512, 482, 512, 512, 5, INK)
    arc(478, 500, 36, 26, 20, 150, 6, INK)   # left half-smile
    arc(546, 500, 36, 26, 30, 160, 6, INK)   # right half-smile, smugger
    ellipse(512, 548, 30, 20, PINK)          # tongue tip, unbothered
    arc(512, 540, 30, 20, 0, 180, 4, INK)
    # Eyes looking up and away, pure innocence; brows raised high.
    for ex in (436, 588):
        outlined_ellipse(ex, 384, 34, 40, (255, 255, 255), 5)
        ellipse(ex - 12, 366, 15, 19, INK)   # pupils up-left, avoiding gaze
        ellipse(ex - 17, 359, 5, 6, (255, 255, 255))
        arc(ex, 322, 44, 26, 200, 340, 8, INK)  # raised brow
    # Blush of a dog who has definitely done something.
    ellipse(392, 470, 34, 20, PINK)
    ellipse(632, 470, 34, 20, PINK)
    # The wig: cushion fluff worn like a judge, curls down both sides.
    for cx, cy, r in [(512, 222, 62), (418, 240, 48), (606, 240, 48),
                      (344, 292, 40), (680, 292, 40), (330, 372, 34),
                      (694, 372, 34), (452, 204, 44), (572, 204, 44)]:
        fluff(cx, cy, r)
    # A single incriminating tuft stuck beside the nose.
    fluff(578, 462, 18)


def draw_bubble_and_sign():
    # Speech bubble with the sworn statement.
    outlined_rrect(116, 30, 908, 166, 56, (255, 255, 255), 7)
    poly([(430, 158), (512, 232), (560, 158)], INK)
    poly([(442, 156), (512, 218), (548, 156)], (255, 255, 255))
    draw_text("NEVER SEEN IT.", 512, 80, 8, INK)
    draw_text("NOT GUILTY", 512, 136, 5, RED)
    # Fluff still falling from the blast.
    for cx, cy, r in [(140, 330, 30), (890, 300, 34), (820, 180, 26),
                      (196, 210, 24), (940, 470, 28), (84, 500, 26)]:
        fluff(cx, cy, r)


def draw():
    draw_room()
    draw_sofa()
    draw_dog()
    draw_bubble_and_sign()


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as handle:
            handle.write(data)
    except OSError:
        with open("entry.png", "wb") as handle:
            handle.write(data)


if __name__ == "__main__":
    main()
