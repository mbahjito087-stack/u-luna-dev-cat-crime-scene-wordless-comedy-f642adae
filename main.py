#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy.

A single square illustration drawn entirely with the Python standard
library: an orange cat sits proudly beside an overturned flower pot,
wearing its most innocent face, while a trail of muddy paw prints
leads straight back to its dusty paw. No words anywhere - the joke
has to read in one glance.

The PNG is encoded by hand (zlib + struct) so the entry needs no
third-party packages and is fully deterministic.
"""

import math
import os
import struct
import zlib

W = H = 1024


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def blend(self, x, y, color, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(color)
            else:
                for c in range(3):
                    self.px[i + c] = int(self.px[i + c] * (1 - alpha)
                                         + color[c] * alpha)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                self.blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
        ca, sa = math.cos(rot), math.sin(rot)
        ext = int(math.hypot(rx, ry)) + 2
        for y in range(int(cy - ext), int(cy + ext) + 1):
            for x in range(int(cx - ext), int(cx + ext) + 1):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                d = u * u + v * v
                if d <= 1.0:
                    # one-pixel soft rim
                    a = alpha if d < 0.94 else alpha * (1.0 - d) / 0.06
                    self.blend(x, y, color, max(0.0, min(1.0, a)))

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    self.blend(x, y, color, alpha)

    def line(self, x1, y1, x2, y2, width, color, alpha=1.0):
        r = width / 2.0
        ext = int(r) + 2
        for y in range(int(min(y1, y2)) - ext, int(max(y1, y2)) + ext + 1):
            for x in range(int(min(x1, x2)) - ext, int(max(x1, x2)) + ext + 1):
                vx, vy = x2 - x1, y2 - y1
                t = max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy)
                                 / (vx * vx + vy * vy or 1)))
                d = math.hypot(x - (x1 + t * vx), y - (y1 + t * vy))
                if d <= r:
                    a = alpha if d < r - 1 else alpha * (r - d)
                    self.blend(x, y, color, max(0.0, min(1.0, a)))

    def polyline(self, pts, width, color, alpha=1.0):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], width, color, alpha)
        for x, y in pts:
            self.circle(x, y, width / 2.0, color, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
        steps = 90
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
                cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
               for i in range(steps + 1)]
        self.polyline(pts, width, color, alpha)


def save_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                        8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- palette
WALL = (246, 231, 205)
WALL_SHADE = (238, 217, 184)
FLOOR = (196, 141, 92)
FLOOR_DARK = (172, 118, 72)
RUG = (154, 178, 168)
RUG_RING = (128, 156, 146)
INK = (74, 48, 38)
FUR = (240, 150, 66)
FUR_DARK = (214, 116, 44)
FUR_LIGHT = (252, 190, 116)
CREAM = (255, 244, 224)
PINK = (244, 150, 150)
TERRA = (196, 96, 62)
TERRA_DARK = (164, 74, 46)
TERRA_LIGHT = (220, 128, 88)
SOIL = (96, 66, 44)
SOIL_DARK = (74, 50, 34)
LEAF = (86, 156, 92)
LEAF_DARK = (58, 122, 68)
SHADOW = (120, 84, 52)


def paw_print(c, cx, cy, scale, rot, color, alpha=0.85):
    """One muddy paw print: main pad plus four toe beans."""
    ca, sa = math.cos(rot), math.sin(rot)

    def place(dx, dy):
        return cx + (dx * ca - dy * sa) * scale, cy + (dx * sa + dy * ca) * scale

    x, y = place(0, 6)
    c.ellipse(x, y, 17 * scale, 13 * scale, color, alpha, rot)
    for dx, dy in ((-20, -8), (-7, -15), (7, -15), (20, -8)):
        x, y = place(dx, dy)
        c.ellipse(x, y, 7.5 * scale, 9.5 * scale, color, alpha, rot)


def leaf(c, cx, cy, length, width, rot, color):
    ca, sa = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(21):
        t = i / 20
        wdt = math.sin(math.pi * t) * width
        pts.append((cx + (t * length * ca - wdt * sa),
                    cy + (t * length * sa + wdt * ca)))
    for i in range(20, -1, -1):
        t = i / 20
        wdt = math.sin(math.pi * t) * width
        pts.append((cx + (t * length * ca + wdt * sa),
                    cy + (t * length * sa - wdt * ca)))
    c.polygon(pts, color)
    tip = (cx + length * ca, cy + length * sa)
    c.line(cx, cy, tip[0], tip[1], 4, LEAF_DARK, 0.55)


def draw():
    c = Canvas(W, H, WALL)

    # ---- room: wall, skirting, plank floor, rug
    c.rect(0, 640, W, H, FLOOR)
    for i, y in enumerate(range(640, H, 64)):
        c.rect(0, y, W, y + 5, FLOOR_DARK, 0.55)
        for x in range((i * 173) % 340, W, 340):
            c.rect(x, y, x + 5, y + 64, FLOOR_DARK, 0.4)
    c.rect(0, 612, W, 644, WALL_SHADE)
    c.rect(0, 612, W, 620, (255, 248, 232))
    # soft sun patch on the wall
    c.ellipse(180, 210, 300, 210, (252, 240, 214), 0.8)
    # a picture frame knocked crooked by the chaos (simple flower, no text)
    fx, fy, fr = 792, 262, 0.16
    def rot_pt(x, y):
        return (fx + x * math.cos(fr) - y * math.sin(fr),
                fy + x * math.sin(fr) + y * math.cos(fr))
    c.polygon([rot_pt(-118, -142), rot_pt(118, -142),
               rot_pt(118, 142), rot_pt(-118, 142)], (150, 102, 66))
    c.polygon([rot_pt(-96, -120), rot_pt(96, -120),
               rot_pt(96, 120), rot_pt(-96, 120)], (238, 246, 238))
    sx, sy = rot_pt(0, 96)
    tx, ty = rot_pt(0, -6)
    c.line(sx, sy, tx, ty, 9, LEAF_DARK)
    for dx, dy in ((-34, 40), (34, 62)):
        lx, ly = rot_pt(dx, dy)
        leaf(c, lx, ly, 52, 16, fr + (2.6 if dx < 0 else 0.5), LEAF)
    for k in range(6):
        px, py = rot_pt(38 * math.cos(k * math.pi / 3),
                        -34 + 38 * math.sin(k * math.pi / 3))
        c.circle(px, py, 27, (244, 150, 170))
    px, py = rot_pt(0, -34)
    c.circle(px, py, 24, (250, 204, 84))
    # round rug under the whole crime scene
    c.ellipse(512, 856, 470, 138, RUG)
    c.ellipse(512, 856, 420, 118, RUG_RING)
    c.ellipse(512, 856, 372, 100, RUG)

    # ---- ground shadows
    c.ellipse(360, 902, 250, 42, SHADOW, 0.35)
    c.ellipse(748, 880, 240, 40, SHADOW, 0.35)

    # ============================================================ the pot
    # spilled soil fan first, so the pot sits on top of it
    c.ellipse(716, 884, 230, 46, SOIL)
    c.ellipse(640, 872, 150, 38, SOIL_DARK, 0.8)
    c.ellipse(820, 896, 140, 32, SOIL_DARK, 0.7)
    for x, y, r in ((560, 896, 12), (610, 912, 9), (905, 872, 10),
                    (872, 916, 8), (668, 922, 8), (760, 924, 10)):
        c.circle(x, y, r, SOIL_DARK, 0.9)

    # the plant, sprawled out of the pot mouth (mouth faces lower-left):
    # back leaves first, fanning up and to the left where they can be seen
    for rot, ln, col in ((3.55, 250, LEAF_DARK), (3.85, 215, LEAF),
                         (3.25, 265, LEAF), (4.15, 175, LEAF_DARK),
                         (2.95, 230, LEAF)):
        leaf(c, 648, 792, ln, 40, rot, col)

    # pot body lying on its side: a tapered quad, rim at lower-left
    body = [(618, 726), (842, 668), (884, 806), (660, 884)]
    c.polygon(body, TERRA)
    c.polygon([(618, 726), (700, 706), (726, 862), (660, 884)], TERRA_LIGHT)
    c.polygon([(800, 680), (842, 668), (884, 806), (846, 818)], TERRA_DARK)
    # rim band around the mouth
    c.polygon([(600, 712), (652, 700), (690, 876), (640, 892)], TERRA_DARK)
    c.polygon([(600, 712), (626, 706), (664, 884), (640, 892)], TERRA_LIGHT)
    # dark mouth opening with soil still inside
    c.ellipse(642, 800, 34, 92, SOIL_DARK, 1.0, -0.22)
    c.ellipse(646, 786, 24, 70, SOIL, 1.0, -0.22)
    # base disc peeking at the far end
    c.ellipse(866, 738, 26, 72, TERRA_DARK, 1.0, -0.28)
    c.ellipse(866, 738, 16, 52, TERRA, 1.0, -0.28)
    # a crack zig-zagging down the body
    c.polyline([(742, 700), (726, 744), (756, 772), (738, 818)], 5, INK, 0.55)
    # broken shards on the floor
    c.polygon([(540, 918), (596, 900), (606, 930), (556, 940)], TERRA)
    c.polygon([(556, 940), (606, 930), (590, 950)], TERRA_DARK)
    c.polygon([(918, 828), (962, 846), (940, 874), (906, 858)], TERRA_LIGHT)
    # front leaves bursting out of the mouth and flopping every which
    # way - up against the wall, across the pot, down over the soil -
    # so the plant reads instantly even though the pot is on its side
    for rot, ln, col in ((-2.35, 235, LEAF), (-2.0, 255, LEAF_DARK),
                         (-1.65, 220, LEAF), (-2.7, 190, LEAF_DARK),
                         (-0.55, 215, LEAF), (2.6, 175, LEAF_DARK)):
        leaf(c, 640, 806, ln, 42, rot, col)
    # one brave little sprout still standing in the spilled soil
    c.line(812, 884, 812, 838, 7, LEAF_DARK)
    leaf(c, 812, 842, 56, 18, -2.5, LEAF)
    leaf(c, 812, 842, 56, 18, -0.65, LEAF)

    # ============================================================ the cat
    # haunches and sitting body
    c.ellipse(232, 796, 104, 128, FUR)
    c.ellipse(492, 796, 104, 128, FUR)
    c.ellipse(362, 690, 196, 246, FUR)
    # belly / chest cream patch
    c.ellipse(362, 716, 118, 196, CREAM)
    # short tabby stripes on the shoulders and haunches
    for x, y, dx in ((212, 600, 44), (202, 664, 48), (512, 600, -44),
                     (522, 664, -48), (176, 788, 52), (548, 788, -52)):
        c.line(x, y, x + dx, y + 16, 13, FUR_DARK, 0.8)

    # front legs standing tall and proper, like a statue of innocence
    for x in (300, 424):
        c.ellipse(x, 806, 40, 108, FUR)
        c.ellipse(x, 906, 48, 30, FUR_LIGHT)
        for dx in (-18, 0, 18):
            c.line(x + dx, 892, x + dx, 916, 5, FUR_DARK, 0.7)
    # one front paw is caked in soil - the smoking gun
    c.ellipse(424, 908, 48, 30, SOIL, 0.92)
    c.ellipse(404, 894, 26, 16, SOIL_DARK, 0.9)
    for dx in (-18, 0, 18):
        c.line(424 + dx, 892, 424 + dx, 916, 5, SOIL_DARK, 0.8)

    # tail curled around the front paws, outlined so it reads against
    # the body, striped, with the tip flicked up proudly at the side
    tail_pts = [(168, 838), (172, 896), (252, 936), (404, 944),
                (516, 928), (576, 884), (588, 828)]
    c.polyline(tail_pts, 62, FUR_DARK)
    c.polyline(tail_pts, 48, FUR)
    for x, y in ((238, 926), (348, 938), (458, 930), (552, 896)):
        c.line(x, y - 20, x + 12, y + 20, 12, FUR_DARK, 0.85)
    c.circle(588, 828, 27, FUR_LIGHT)
    # front paws rest on top of the tail; the right one stays muddy
    c.ellipse(300, 900, 48, 30, FUR_LIGHT)
    c.ellipse(424, 900, 48, 30, SOIL)
    c.ellipse(404, 888, 26, 15, SOIL_DARK, 0.9)
    for dx in (-18, 0, 18):
        c.line(300 + dx, 886, 300 + dx, 912, 5, FUR_DARK, 0.7)
        c.line(424 + dx, 886, 424 + dx, 912, 5, SOIL_DARK, 0.8)

    # ears, tall and alert
    c.polygon([(228, 404), (252, 250), (348, 356)], FUR)
    c.polygon([(496, 404), (472, 250), (376, 356)], FUR)
    c.polygon([(256, 378), (268, 292), (322, 352)], PINK)
    c.polygon([(468, 378), (456, 292), (402, 352)], PINK)

    # head
    c.ellipse(362, 442, 168, 148, FUR)
    c.ellipse(362, 512, 104, 78, CREAM)          # muzzle area
    # forehead stripes
    for dx in (-52, 0, 52):
        c.line(362 + dx, 306, 362 + dx, 356, 13, FUR_DARK, 0.85)
    # cheek stripes
    c.line(208, 470, 262, 482, 11, FUR_DARK, 0.75)
    c.line(516, 470, 462, 482, 11, FUR_DARK, 0.75)

    # eyes: huge, round, glancing sideways AWAY from the pot - pure innocence
    for x in (296, 428):
        c.ellipse(x, 440, 40, 46, (255, 255, 255))
        c.ellipse(x - 13, 432, 24, 30, (86, 140, 92))   # iris shifted left
        c.ellipse(x - 13, 432, 11, 20, INK)              # pupil
        c.circle(x - 20, 418, 8, (255, 255, 255))        # sparkle
        c.arc(x, 440, 40, 46, math.pi * 1.08, math.pi * 1.92, 7, INK)
    # raised brows sell the act
    c.arc(296, 384, 42, 26, math.pi * 1.15, math.pi * 1.85, 8, FUR_DARK)
    c.arc(428, 384, 42, 26, math.pi * 1.15, math.pi * 1.85, 8, FUR_DARK)

    # nose and a tiny, virtuous mouth
    c.polygon([(344, 500), (380, 500), (362, 520)], PINK)
    c.arc(344, 522, 20, 16, 0.15, math.pi * 0.95, 6, INK)
    c.arc(380, 522, 20, 16, 0.05, math.pi * 0.85, 6, INK)
    # blush
    c.ellipse(246, 512, 34, 18, PINK, 0.45)
    c.ellipse(478, 512, 34, 18, PINK, 0.45)
    # whiskers
    for sx, sy, ex, ey in ((262, 500, 150, 478), (262, 522, 156, 530),
                           (462, 500, 574, 478), (462, 522, 568, 530)):
        c.line(sx, sy, ex, ey, 5, (214, 196, 176), 0.95)
    # a smudge of soil on one cheek - more evidence
    c.ellipse(492, 548, 20, 12, SOIL, 0.55, 0.5)
    c.circle(472, 562, 7, SOIL, 0.5)

    # one leaf from the plant is stuck on its head, unnoticed
    leaf(c, 330, 322, 104, 30, -0.55, LEAF)
    leaf(c, 330, 322, 78, 24, -1.15, LEAF_DARK)

    # a small halo of innocence hovering over the ears
    c.arc(362, 222, 96, 24, 0, math.pi * 2, 13, (250, 204, 84))
    c.arc(362, 222, 96, 24, 0, math.pi * 2, 5, (255, 228, 140))

    # ---- the evidence: muddy paw prints trailing from pot to cat
    paw_print(c, 624, 928, 1.35, -1.3, SOIL_DARK)
    paw_print(c, 552, 956, 1.35, -1.05, SOIL_DARK)
    paw_print(c, 492, 930, 1.35, -1.4, SOIL_DARK)

    return c


def main():
    canvas = draw()
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = save_png(canvas, path)
    print(f"wrote {path} ({canvas.w}x{canvas.h}, {size} bytes)")


if __name__ == "__main__":
    main()
