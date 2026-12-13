#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A smug orange cat sits perfectly upright, eyes serenely closed, beside an
overturned fish bowl, a picked-clean fish skeleton, and a trail of wet
pawprints that leads straight to its own tidy paws.  Pure stdlib: the scene
is rasterised by hand at 2x supersampling and written as a PNG with zlib.
"""
import math
import os
import struct
import zlib

W = H = 1024
S = 2                      # supersampling factor
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)


def C(hexstr):
    return (int(hexstr[1:3], 16), int(hexstr[3:5], 16), int(hexstr[5:7], 16))


# ---- palette: bold flat colour, thumbnail-first contrast ------------------
WALL      = C("#16697a")   # deep teal wall
WALL_D    = C("#0f5563")
FLOOR     = C("#f6e7c1")   # warm cream tiles
FLOOR_LN  = C("#ddc391")
ORANGE    = C("#f58a1f")
ORANGE_D  = C("#d96f0e")
ORANGE_XD = C("#b95508")
CREAM     = C("#fff3dd")
PINK      = C("#f49bb4")
INK       = C("#263238")
BOWL      = C("#2e7fd9")
BOWL_D    = C("#1b5ca8")
BOWL_RIM  = C("#bfe3ff")
WATER     = C("#8fd8ef")
WATER_D   = C("#4fb3d9")
WET       = C("#14586b")   # wet pawprint ink on cream floor
BONE      = C("#ffffff")


def put(x, y, col):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = col


def rect(x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(col) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    r = max(rx, ry)
    ca, sa = math.cos(rot), math.sin(rot)
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        if y < 0 or y >= CH:
            continue
        dy = y - cy
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if x < 0 or x >= CW:
                continue
            dx = x - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                put(x, y, col)


def polygon(points, col):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(CW, int(nodes[i + 1]) + 1)):
                put(x, y, col)


def capsule(x1, y1, x2, y2, width, col):
    x1, y1, x2, y2, w = x1 * S, y1 * S, x2 * S, y2 * S, width * S / 2
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for y in range(int(min(y1, y2) - w - 1), int(max(y1, y2) + w + 2)):
        if y < 0 or y >= CH:
            continue
        for x in range(int(min(x1, x2) - w - 1), int(max(x1, x2) + w + 2)):
            if x < 0 or x >= CW:
                continue
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= w * w:
                put(x, y, col)


def arc(cx, cy, r, a0, a1, width, col, ry=None):
    ry = r if ry is None else ry
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], width, col)
        prev = p


def pawprint(cx, cy, scale, rot, col=WET):
    """One wet pawprint: main pad plus four toes, rotated as a group."""
    ca, sa = math.cos(rot), math.sin(rot)

    def place(dx, dy, rx, ry):
        ellipse(cx + (dx * ca - dy * sa) * scale,
                cy + (dx * sa + dy * ca) * scale,
                rx * scale, ry * scale, col, rot)

    place(0, 10, 21, 16)
    for dx, dy in ((-24, -10), (-9, -20), (9, -20), (24, -10)):
        place(dx, dy, 8.5, 11)


def draw():
    # ---- room: teal wall, cream tiled floor -------------------------------
    rect(0, 0, W, H, WALL)
    rect(0, 640, W, H, FLOOR)
    rect(0, 628, W, 644, WALL_D)                      # skirting board
    for x in range(-200, 1200, 170):                  # floor tile seams
        capsule(x, 1024, x + 90, 644, 5, FLOOR_LN)
    capsule(0, 790, 1024, 790, 5, FLOOR_LN)
    capsule(0, 920, 1024, 920, 5, FLOOR_LN)
    # a simple framed picture on the wall, slightly crooked
    polygon([(700, 96), (918, 74), (934, 268), (716, 292)], C("#0d4754"))
    polygon([(722, 116), (898, 98), (910, 248), (734, 268)], C("#fdf6e0"))
    ellipse(815, 168, 46, 30, WATER_D)                # painted fish in frame
    polygon([(858, 168), (892, 142), (892, 196)], WATER_D)
    ellipse(796, 160, 6, 6, INK)
    # window light block, left
    rect(56, 84, 252, 330, C("#1d7d90"))
    rect(70, 98, 238, 316, C("#bfe9ef"))
    capsule(154, 98, 154, 316, 10, C("#1d7d90"))
    capsule(70, 207, 238, 207, 10, C("#1d7d90"))

    # ---- the evidence: spilt water, overturned bowl, fish skeleton -------
    ellipse(800, 822, 228, 72, WATER)                 # puddle
    ellipse(706, 848, 142, 48, WATER)
    ellipse(888, 796, 116, 42, WATER_D)
    ellipse(800, 816, 196, 56, WATER)
    # bowl tipped on its side, mouth facing the cat
    ellipse(858, 684, 126, 116, BOWL_D)
    ellipse(844, 672, 120, 110, BOWL)
    ellipse(754, 684, 42, 102, BOWL_RIM)              # open rim
    ellipse(754, 684, 28, 86, C("#eaf7ff"))
    ellipse(754, 684, 16, 64, WATER_D)
    arc(844, 672, 94, -1.25, 0.65, 13, BOWL_RIM, ry=86)   # glass highlight
    for dx, dy, r in ((692, 606, 11), (664, 668, 9), (710, 738, 8),
                      (646, 756, 7), (934, 590, 8)):
        ellipse(dx, dy, r, r * 1.35, WATER)           # splashes

    # picked-clean fish skeleton lying in the puddle
    capsule(706, 846, 888, 814, 13, BONE)             # spine
    polygon([(888, 814), (944, 776), (950, 852)], BONE)   # tail
    polygon([(706, 846), (654, 814), (646, 880)], BONE)   # skull
    ellipse(678, 846, 10, 10, WATER_D)                # eye socket
    for i in range(6):                               # ribs
        x = 728 + i * 27
        y = 842 - i * 5
        capsule(x, y, x - 12, y - 40, 9, BONE)
        capsule(x, y, x - 10, y + 36, 9, BONE)

    # ---- the cat: huge, upright, far too calm ------------------------------
    ellipse(330, 902, 232, 46, C("#e8d3a2"))          # floor shadow
    # haunches and body
    ellipse(196, 806, 104, 128, ORANGE)
    ellipse(468, 806, 104, 128, ORANGE)
    ellipse(332, 700, 196, 252, ORANGE)
    ellipse(332, 748, 118, 178, CREAM)                # chest / belly
    for sgn in (-1, 1):                               # haunch stripes
        for i in range(2):
            arc(332 + sgn * 196, 736 + i * 62, 62, 0.5, 1.5, 16, ORANGE_D,
                ry=52)
    # front legs pressed neatly together
    capsule(292, 700, 292, 892, 64, ORANGE)
    capsule(372, 700, 372, 892, 64, ORANGE)
    capsule(332, 700, 332, 880, 7, ORANGE_XD)
    # tail wrapped politely around the front, striped tip tucked at right
    arc(332, 838, 212, 0.12, math.pi - 0.12, 50, ORANGE, ry=104)
    arc(332, 838, 212, 0.12, 0.62, 52, ORANGE_D, ry=104)
    arc(332, 838, 212, 0.85, 1.05, 52, ORANGE_D, ry=104)
    arc(332, 813, 212, 0.18, math.pi - 0.18, 7, ORANGE_XD, ry=104)
    # tidy paws resting on the tail
    ellipse(292, 900, 46, 30, CREAM)
    ellipse(372, 900, 46, 30, CREAM)
    for x in (276, 308, 356, 388):                    # toe lines
        capsule(x, 884, x, 912, 6, ORANGE_XD)

    # ---- THE clue: wet pawprints marching from puddle to the cat ----------
    # drawn in the foreground so the trail reads even at thumbnail size;
    # the last print lands right under the cat's own paw.
    pawprint(742, 898, 1.1, 1.45)
    pawprint(668, 922, 1.2, 1.5)
    pawprint(566, 958, 1.2, 1.25)
    pawprint(468, 928, 1.15, 1.55)
    pawprint(382, 962, 1.05, 1.3)

    # head
    polygon([(196, 300), (216, 128), (322, 216)], ORANGE)    # ears
    polygon([(468, 300), (448, 128), (342, 216)], ORANGE)
    polygon([(222, 272), (232, 172), (292, 224)], PINK)
    polygon([(442, 272), (432, 172), (372, 224)], PINK)
    ellipse(332, 356, 196, 168, ORANGE)
    ellipse(332, 436, 118, 82, CREAM)                 # muzzle
    for dx in (-52, 0, 52):                           # forehead stripes
        capsule(332 + dx, 206, 332 + dx, 258, 17, ORANGE_D)
    # eyes serenely shut: two calm downward arcs, brows raised in innocence
    arc(252, 348, 44, 0.25, math.pi - 0.25, 15, INK, ry=34)
    arc(412, 348, 44, 0.25, math.pi - 0.25, 15, INK, ry=34)
    arc(252, 322, 40, math.pi + 0.35, 2 * math.pi - 0.35, 10, ORANGE_XD, ry=26)
    arc(412, 322, 40, math.pi + 0.35, 2 * math.pi - 0.35, 10, ORANGE_XD, ry=26)
    # tiny nose and the smallest, most satisfied mouth
    polygon([(316, 424), (348, 424), (332, 444)], C("#e56b8c"))
    arc(316, 446, 17, 0.15, math.pi - 0.4, 8, INK, ry=14)
    arc(348, 446, 17, 0.4, math.pi - 0.15, 8, INK, ry=14)
    # whiskers, perfectly symmetrical and unbothered
    for sgn in (-1, 1):
        for dy, tilt in ((-16, -26), (2, 0), (20, 26)):
            capsule(332 + sgn * 78, 430 + dy, 332 + sgn * 238,
                    430 + dy + tilt, 7, CREAM)
    # ...except one incriminating droplet on a whisker
    ellipse(524, 466, 13, 19, WATER)
    ellipse(519, 458, 5, 7, BONE)
    ellipse(196, 452, 30, 17, C("#f7a56b"))           # blush of innocence
    ellipse(468, 452, 30, 17, C("#f7a56b"))


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = ((2 * y) * CW + 2 * x) * 3
            j = (y * W + x) * 3
            for k in range(3):
                out[j + k] = (buf[i + k] + buf[i + 3 + k] +
                              buf[i + CW * 3 + k] +
                              buf[i + CW * 3 + 3 + k]) // 4
    return bytes(out)


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + pixels[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    pixels = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png", pixels)
    except OSError:
        write_png(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png"), pixels)


if __name__ == "__main__":
    main()
