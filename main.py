"""Proud Little Baker: a flour-dusted robot holding a lopsided loaf.

Brief order: (1) tiny earnest kitchen robot dusted in flour, proudly
holding a hilariously lopsided sourdough loaf, (2) comedic timing --
the loaf is far too big for the robot and bulges to one side while the
robot beams, (3) character charm in face and posture, (4) visual
clarity -- one big silhouette, no clutter, (5) warm family-friendly
finish. Square 1024x1024 PNG, at most 1 MiB.

Stdlib-only renderer (the grader has no Pillow): scanline-span shapes
on a 2048x2048 buffer, box-downsampled to 1024 for clean edges, PNG
written with zlib/struct. Deterministic: fixed seed, byte-identical
on every run.
"""

import math
import os
import random
import struct
import zlib

S = 2            # supersample factor
W = 1024 * S
H = 1024 * S

# Palette: warm bakery cream against teal robot metal and crust browns.
CREAM_TOP = (255, 236, 199)
CREAM_BOT = (255, 205, 150)
WALL_LINE = (246, 205, 155)
WINDOW = (168, 216, 214)
WINDOW_DARK = (94, 150, 152)
WOOD = (166, 106, 62)
WOOD_DARK = (128, 76, 42)
INK = (43, 52, 64)
METAL = (126, 199, 196)
METAL_DARK = (74, 143, 146)
FACE = (32, 54, 66)
EYE = (190, 245, 240)
CHEEK = (255, 150, 140)
APRON = (255, 248, 232)
HAT = (255, 252, 244)
CRUST = (214, 138, 62)
CRUST_LIGHT = (238, 176, 96)
CRUST_DARK = (168, 94, 38)
SCORE = (255, 228, 178)
FLOUR = (255, 255, 250)
RED = (224, 84, 72)
YELLOW = (250, 196, 72)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * S), int(y1 * S) + 1):
            self.span(y, int(x0 * S), int(x1 * S), color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, int(cx - dx), int(cx + dx), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys) * S), int(max(ys) * S) + 1):
            yy = y / S
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, int(nodes[i] * S), int(nodes[i + 1] * S), color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * r * S / 4))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2, color)

    def splat(self, cx, cy, r, color, rng):
        self.circle(cx, cy, r, color)
        for _ in range(7):
            a = rng.uniform(0, 6.283)
            d = rng.uniform(r * 0.7, r * 1.7)
            self.circle(cx + d * math.cos(a), cy + d * math.sin(a),
                        rng.uniform(r * 0.18, r * 0.42), color)


def gradient(cv, top, bottom, y0=0, y1=1024):
    for y in range(int(y0 * S), int(y1 * S)):
        t = (y / S - y0) / max(1, y1 - y0)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                      for i in range(3))
        cv.span(y, 0, W - 1, color)


def draw():
    rng = random.Random(20261217)
    cv = Canvas()
    gradient(cv, CREAM_TOP, CREAM_BOT)

    # Kitchen wall tiles, kept faint so the silhouette stays clean.
    for x in range(0, 1025, 128):
        cv.rect(x, 0, x + 3, 780, WALL_LINE)
    for y in range(0, 781, 128):
        cv.rect(0, y, 1024, y + 3, WALL_LINE)

    # Arched window, upper left, with a morning sun.
    cv.rrect(56, 66, 300, 430, 110, WINDOW_DARK)
    cv.rrect(72, 82, 284, 414, 96, WINDOW)
    cv.circle(226, 168, 44, YELLOW)
    cv.rect(172, 82, 184, 414, WINDOW_DARK)
    cv.rect(72, 240, 284, 252, WINDOW_DARK)
    # Shelf with jars, upper right.
    cv.rect(724, 300, 976, 318, WOOD_DARK)
    for x, h, c in ((748, 92, RED), (824, 122, METAL), (902, 80, YELLOW)):
        cv.rrect(x, 300 - h, x + 56, 300, 12, INK)
        cv.rrect(x + 6, 300 - h + 6, x + 50, 294, 9, c)
        cv.rect(x + 10, 300 - h - 16, x + 46, 300 - h, WOOD_DARK)

    # Counter.
    cv.rect(0, 788, 1024, 1024, WOOD)
    cv.rect(0, 788, 1024, 824, WOOD_DARK)
    for x in range(60, 1024, 170):
        cv.rect(x, 840, x + 5, 1024, WOOD_DARK)

    # --- Robot body (behind the loaf) ---
    # Legs and shoes peeking under the counter line of the body.
    cv.rrect(428, 742, 478, 836, 20, METAL_DARK)
    cv.rrect(546, 742, 596, 836, 20, METAL_DARK)
    cv.ellipse(448, 848, 58, 26, INK)
    cv.ellipse(448, 840, 54, 24, RED)
    cv.ellipse(576, 848, 58, 26, INK)
    cv.ellipse(576, 840, 54, 24, RED)
    # Torso.
    cv.polygon([(392, 540), (632, 540), (664, 780), (360, 780)], INK)
    cv.polygon([(404, 550), (620, 550), (650, 768), (374, 768)], METAL)
    # Apron with a heart pocket.
    cv.polygon([(440, 566), (584, 566), (606, 768), (418, 768)], APRON)
    cv.line(440, 566, 512, 512, 16, APRON)
    cv.line(584, 566, 512, 512, 16, APRON)
    cv.circle(488, 690, 30, RED)
    cv.circle(536, 690, 30, RED)
    cv.polygon([(462, 700), (562, 700), (512, 772)], RED)

    # --- Arms raised, gripping the loaf from underneath ---
    for sx, hx, hy in ((404, 238, 716), (620, 792, 668)):
        cv.line(sx, 586, hx, hy, 74, INK)
        cv.line(sx, 586, hx, hy, 56, METAL)
        cv.circle(hx, hy, 44, INK)
        cv.circle(hx, hy, 36, METAL_DARK)
        for dx in (-24, 0, 24):
            cv.circle(hx + dx, hy - 34, 15, METAL_DARK)

    # --- Head ---
    cv.circle(330, 392, 42, INK)
    cv.circle(330, 392, 33, YELLOW)
    cv.circle(694, 392, 42, INK)
    cv.circle(694, 392, 33, YELLOW)
    cv.rrect(336, 238, 688, 544, 96, INK)
    cv.rrect(350, 252, 674, 530, 84, METAL)
    cv.rrect(386, 296, 638, 486, 70, FACE)
    # Happy closed-arc eyes, open smile, cheeks: earnest and proud.
    cv.arc(462, 392, 40, math.pi * 1.08, math.pi * 1.92, 17, EYE)
    cv.arc(562, 392, 40, math.pi * 1.08, math.pi * 1.92, 17, EYE)
    cv.arc(512, 414, 46, math.pi * 0.12, math.pi * 0.88, 16, EYE)
    cv.ellipse(424, 442, 34, 20, CHEEK)
    cv.ellipse(600, 442, 34, 20, CHEEK)
    # Flour dusted across the head and one ear.
    cv.splat(392, 282, 17, FLOUR, rng)
    cv.splat(648, 300, 14, FLOUR, rng)
    cv.splat(694, 378, 11, FLOUR, rng)
    cv.splat(512, 262, 10, FLOUR, rng)

    # Tilted chef hat, slipping to one side.
    cv.ellipse(512, 226, 196, 62, INK)
    cv.ellipse(512, 218, 188, 56, HAT)
    for cx, cy, r in ((404, 176, 84), (512, 138, 102), (622, 172, 88)):
        cv.circle(cx, cy, r + 9, INK)
    for cx, cy, r in ((404, 176, 84), (512, 138, 102), (622, 172, 88)):
        cv.circle(cx, cy, r, HAT)
    cv.splat(452, 120, 24, FLOUR, rng)
    cv.splat(588, 150, 18, FLOUR, rng)

    # --- The hilariously lopsided loaf, held proudly at belly height ---
    # Main body droops left; a huge bulge balloons up on the right, but
    # the apron, heart pocket and both arms stay visible above it.
    cv.ellipse(462, 706, 282, 162, INK)
    cv.ellipse(728, 634, 150, 142, INK)
    cv.ellipse(462, 698, 272, 154, CRUST)
    cv.ellipse(728, 626, 140, 134, CRUST)
    cv.ellipse(462, 788, 226, 52, CRUST_DARK)
    cv.ellipse(728, 706, 104, 44, CRUST_DARK)
    cv.ellipse(448, 664, 240, 116, CRUST_LIGHT)
    cv.ellipse(722, 592, 110, 100, CRUST_LIGHT)
    # Sourdough scoring: short pale slashes cut into the crust, each
    # with a dark shadow lip so they read as cuts, not baguettes.
    for x0, y0, x1, y1 in ((316, 664, 392, 626), (468, 640, 548, 600),
                           (678, 578, 750, 540)):
        cv.line(x0, y0 + 9, x1, y1 + 9, 22, CRUST_DARK)
        cv.line(x0, y0, x1, y1, 20, SCORE)
    # Flour dusting on the crust, kept small and warm-toned.
    for cx, cy, r in ((336, 624, 15), (580, 612, 12), (812, 566, 14),
                      (648, 668, 10)):
        cv.splat(cx, cy, r, (255, 240, 210), rng)
    # Hands re-grip over the crust so the hold reads clearly.
    for hx, hy in ((238, 716), (792, 668)):
        cv.circle(hx, hy, 40, INK)
        cv.circle(hx, hy, 32, METAL_DARK)
        for dx in (-22, 0, 22):
            cv.circle(hx + dx, hy - 30, 14, METAL_DARK)

    # Steam curls rising off the crust, clear of window and shelf.
    for cx, cy in ((196, 560), (872, 500)):
        cv.arc(cx, cy, 30, math.pi * 0.9, math.pi * 2.1, 10, FLOUR)
        cv.arc(cx + 10, cy - 58, 22, math.pi * 0.9, math.pi * 2.1, 9, FLOUR)
    for cx, cy, r in ((168, 560, 26), (896, 540, 30), (884, 700, 20),
                       (140, 700, 18)):
        cv.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
                    (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
                    (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
                    (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], YELLOW)

    # Flour sack and egg bowl on the counter.
    cv.polygon([(96, 824), (216, 824), (232, 968), (80, 968)], INK)
    cv.polygon([(104, 832), (208, 832), (222, 960), (90, 960)], APRON)
    cv.ellipse(156, 830, 58, 24, FLOUR)
    cv.rrect(118, 884, 194, 928, 10, RED)
    cv.ellipse(884, 922, 104, 40, INK)
    cv.ellipse(884, 914, 96, 34, METAL)
    for cx in (836, 884, 932):
        cv.ellipse(cx, 892, 30, 38, INK)
        cv.ellipse(cx, 890, 25, 33, HAT)
    # Scattered flour on the counter.
    for _ in range(46):
        cv.circle(rng.uniform(30, 994), rng.uniform(836, 1000),
                  rng.uniform(3, 10), FLOUR)
    return cv


def downsample(cv):
    out = bytearray(1024 * 1024 * 3)
    px = cv.px
    stride = W * 3
    for y in range(1024):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            out[o] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[o + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1]
                          + px[i1 + 4]) >> 2
            out[o + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2]
                          + px[i1 + 5]) >> 2
            o += 3
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * 1024 * 3:(y + 1) * 1024 * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(downsample(draw()))
    assert len(data) <= 1024 * 1024
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        path = "entry.png"
        with open(path, "wb") as fh:
            fh.write(data)
    print(f"wrote {path}: {len(data)} bytes, 1024x1024")


if __name__ == "__main__":
    main()
