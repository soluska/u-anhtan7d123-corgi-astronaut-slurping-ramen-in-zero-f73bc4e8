#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Pure Python 3 standard library. Draws a deterministic 1024x1024 flat
illustration with procedural rasterisation (2x supersampling + box
downscale for anti-aliasing) and encodes the PNG by hand with zlib+struct.
No external packages, no network, no image assets.
"""

import math
import os
import struct
import zlib

SIZE = 1024          # final image size
SS = 2               # supersampling factor
N = SIZE * SS        # internal canvas size

# ---------------------------------------------------------------- canvas ---
_buf = bytearray(N * N * 3)


def _span(y, x0, x1, color, alpha=255):
    """Fill one horizontal span on internal row y (already scaled)."""
    if y < 0 or y >= N:
        return
    if x0 < 0:
        x0 = 0
    if x1 >= N:
        x1 = N - 1
    if x1 < x0:
        return
    i = (y * N + x0) * 3
    count = x1 - x0 + 1
    if alpha >= 255:
        _buf[i:i + count * 3] = bytes(color) * count
    else:
        r, g, b = color
        inv = 255 - alpha
        for k in range(i, i + count * 3, 3):
            _buf[k] = (r * alpha + _buf[k] * inv) // 255
            _buf[k + 1] = (g * alpha + _buf[k + 1] * inv) // 255
            _buf[k + 2] = (b * alpha + _buf[k + 2] * inv) // 255


def rect(x, y, w, h, color, alpha=255):
    x0, x1 = int(x * SS), int((x + w) * SS) - 1
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, x0, x1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for yy in range(y0, y1 + 1):
        t = (yy - cy) / ry
        if -1.0 <= t <= 1.0:
            dx = rx * math.sqrt(1.0 - t * t)
            _span(yy, int(cx - dx), int(cx + dx), color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=255):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    m = len(pts)
    for yy in range(y0, y1 + 1):
        nodes = []
        for i in range(m):
            x1, y1e = pts[i]
            x2, y2e = pts[(i + 1) % m]
            if (y1e <= yy < y2e) or (y2e <= yy < y1e):
                nodes.append(x1 + (yy - y1e) * (x2 - x1) / (y2e - y1e))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(yy, int(nodes[i]), int(nodes[i + 1]), color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=255):
    """Thick line with round caps, drawn by stamping circles."""
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(2.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color, alpha)


def polyline(points, r, color, alpha=255):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1],
                points[i + 1][0], points[i + 1][1], r, color, alpha)


def ring(cx, cy, r, width, color, alpha=255, a0=0.0, a1=2 * math.pi):
    """Circular arc/ring outline by stamping along the circumference."""
    steps = max(8, int(abs(a1 - a0) * r / max(2.0, width * 0.4)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a),
               width / 2.0, color, alpha)


def ellipse_ring(cx, cy, rx, ry, width, color, alpha=255,
                 a0=0.0, a1=2 * math.pi):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(2.0, width * 0.4)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
               width / 2.0, color, alpha)


def star4(cx, cy, r, color, alpha=255):
    """Four-point sparkle."""
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
             (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
             (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
             (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], color, alpha)


# ---------------------------------------------------------------- palette --
INK = (43, 42, 74)          # soft dark outline
CREAM = (255, 243, 219)
PEACH = (255, 205, 158)
WALL_LINE = (232, 168, 120)
SPACE = (16, 22, 58)
SPACE2 = (28, 36, 92)
EARTH = (52, 140, 235)
EARTH_D = (32, 104, 205)
LAND = (86, 196, 120)
LAND_D = (58, 168, 96)
WHITE = (255, 255, 255)
SUIT = (250, 250, 252)
SUIT_SH = (214, 222, 240)
SUIT_D = (168, 182, 214)
GLASS = (178, 226, 248)
TEAL = (32, 178, 170)
TEAL_D = (20, 138, 134)
CORGI = (242, 150, 62)
CORGI_D = (219, 118, 40)
CORGI_L = (255, 186, 104)
PINK = (255, 150, 168)
PINK_D = (240, 104, 132)
MOUTH = (128, 42, 56)
RED = (232, 62, 62)
RED_D = (196, 40, 48)
NOODLE = (255, 205, 84)
NOODLE_D = (238, 172, 52)
BROTH = (255, 150, 60)
WOOD = (146, 92, 52)
GOLD = (255, 196, 64)


def outlined_ellipse(cx, cy, rx, ry, color, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, color)


def outlined_capsule(x1, y1, x2, y2, r, color, ow=5):
    capsule(x1, y1, x2, y2, r + ow, INK)
    capsule(x1, y1, x2, y2, r, color)


# ------------------------------------------------------------------ scene --
def draw():
    # ---- cabin wall: warm vertical gradient ------------------------------
    top, bot = (255, 238, 205), (255, 196, 146)
    for y in range(SIZE):
        t = y / SIZE
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, y, SIZE, 1, c)
    # wall panel seams + rivets
    for x in (92, 250):
        rect(x, 0, 5, SIZE, WALL_LINE, 150)
    rect(0, 880, SIZE, 5, WALL_LINE, 150)
    for x in (60, 170, 60, 170):
        pass
    for (x, y) in [(60, 70), (170, 70), (60, 820), (170, 820),
                   (955, 70), (955, 820), (60, 950), (955, 950)]:
        circle(x, y, 9, WALL_LINE)
        circle(x - 3, y - 3, 3, CREAM)
    # soft floor shadow under the floating corgi
    ellipse(400, 935, 300, 42, (226, 150, 96), 110)

    # ---- big round window with Earth (right / background) ----------------
    wx, wy, wr = 722, 372, 278
    circle(wx, wy, wr + 26, INK)                 # frame outline
    circle(wx, wy, wr + 18, (196, 208, 230))     # metal frame
    circle(wx, wy, wr + 4, INK)
    circle(wx, wy, wr, SPACE)                    # deep space
    # nebula washes
    ellipse(wx - 120, wy - 150, 150, 80, SPACE2, 160)
    ellipse(wx + 150, wy + 170, 130, 70, (52, 44, 110), 140)
    # stars (deterministic pseudo-random, clipped to the window disc)
    seed = 1234567
    for _ in range(150):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sx = wx - wr + (seed % (2 * wr))
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sy = wy - wr + (seed % (2 * wr))
        if math.hypot(sx - wx, sy - wy) < wr - 14:
            r = 2 + (seed >> 8) % 3
            circle(sx, sy, r, WHITE, 200)
    for (sx, sy, r) in [(560, 190, 16), (905, 215, 13), (620, 520, 11),
                        (880, 560, 10)]:
        star4(sx, sy, r, (255, 240, 180))
    # Earth
    ex, ey, er = 806, 452, 158
    circle(ex, ey, er + 7, (140, 205, 255))      # atmosphere glow rim
    circle(ex, ey, er, EARTH)
    # continents (blobs clipped by overpainting is avoided: keep inside)
    for (cx, cy, rx, ry, c) in [
            (752, 392, 62, 40, LAND), (716, 430, 40, 30, LAND_D),
            (800, 360, 34, 22, LAND), (862, 470, 48, 58, LAND),
            (826, 540, 40, 26, LAND_D), (742, 512, 30, 20, LAND),
            (888, 396, 26, 18, LAND_D)]:
        ellipse(cx, cy, rx, ry, c)
    # polar cap + cloud swirls
    ellipse(ex - 6, ey - er + 18, 44, 17, WHITE, 235)
    for (cx, cy, rx, ry) in [(758, 452, 52, 12), (852, 424, 40, 10),
                              (800, 512, 56, 11), (724, 376, 32, 9),
                              (880, 520, 34, 9)]:
        ellipse(cx, cy, rx, ry, WHITE, 185)
    # night-side shading crescent
    ellipse_ring(ex, ey, er - 16, er - 16, 30, EARTH_D, 90,
                 math.radians(38), math.radians(150))
    circle(ex - 58, ey - 66, 34, WHITE, 70)      # specular sheen
    # window glass diagonal shine
    polygon([(560, 640), (700, 130), (770, 130), (640, 640)], WHITE, 22)
    polygon([(660, 640), (790, 130), (820, 130), (700, 640)], WHITE, 16)
    # frame bolts
    for i in range(10):
        a = i * 2 * math.pi / 10 + 0.31
        bx, by = wx + (wr + 11) * math.cos(a), wy + (wr + 11) * math.sin(a)
        circle(bx, by, 8, SUIT_D)
        circle(bx - 2, by - 2, 3, WHITE)
    # little control panel bottom-right of the cabin
    polygon([(838, 742), (972, 742), (972, 856), (838, 856)], INK)
    polygon([(846, 750), (964, 750), (964, 848), (846, 848)], (90, 104, 150))
    rect(860, 764, 90, 34, (140, 235, 220))
    rect(866, 772, 52, 6, TEAL_D)
    rect(866, 784, 34, 6, TEAL_D)
    for i, c in enumerate([RED, GOLD, TEAL]):
        circle(868 + i * 34, 826, 11, c)
        circle(864 + i * 34, 822, 4, WHITE, 220)

    # ---- oxygen hose (behind body, looping in zero gravity) -------------
    hose_pts = [(212, 600), (140, 676), (126, 778), (196, 856), (322, 864),
                (424, 802)]
    hose = []
    for i in range(len(hose_pts) - 1):
        p0 = hose_pts[max(0, i - 1)]
        p1, p2 = hose_pts[i], hose_pts[i + 1]
        p3 = hose_pts[min(len(hose_pts) - 1, i + 2)]
        for j in range(10):
            t = j / 10
            hose.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                for k in (0, 1)))
    hose.append(hose_pts[-1])
    polyline(hose, 21, INK)
    polyline(hose, 15, TEAL)
    for i in range(6, len(hose) - 4, 9):
        circle(hose[i][0], hose[i][1], 16, TEAL_D, 110)

    # ---- far leg paddling --------------------------------------------------
    outlined_capsule(470, 760, 540, 842, 42, SUIT)
    outlined_ellipse(552, 852, 46, 34, CORGI)
    ellipse(566, 858, 26, 20, WHITE)
    for dx in (-14, 2, 18):
        capsule(552 + dx, 832, 552 + dx, 846, 3, INK)

    # ---- suit body (long corgi torso, tilted, floating) -------------------
    outlined_capsule(300, 560, 492, 672, 148, SUIT, 6)
    # belly shading + chest panel
    ellipse(410, 668, 118, 96, SUIT_SH, 110)
    ellipse(398, 648, 86, 74, WHITE, 150)
    # chest control box with buttons
    polygon([(448, 586), (522, 612), (506, 682), (434, 656)], INK)
    polygon([(454, 594), (514, 616), (500, 672), (442, 650)], SUIT_D)
    for i, c in enumerate([RED, GOLD, TEAL]):
        circle(468 + i * 4, 618 + i * 18, 10, c)
        circle(465 + i * 4, 615 + i * 18, 3, WHITE, 230)
    rect(486, 610, 20, 8, WHITE, 220)
    # mission patch: little planet with a ring
    circle(352, 612, 40, INK)
    circle(352, 612, 34, (38, 64, 140))
    circle(352, 612, 19, EARTH)
    ellipse(344, 604, 9, 6, LAND)
    ellipse_ring(352, 612, 30, 10, 6, GOLD, 255,
                 math.radians(160), math.radians(380))
    star4(376, 588, 8, GOLD)
    # belt
    capsule(330, 742, 520, 800, 17, RED_D)
    capsule(330, 738, 520, 796, 13, RED)
    circle(430, 772, 17, GOLD)
    circle(430, 772, 10, (255, 226, 140))

    # ---- backpack peeking out behind the shoulder -------------------------
    polygon([(118, 486), (226, 452), (256, 700), (140, 732)], INK)
    polygon([(128, 496), (218, 466), (244, 688), (150, 714)], TEAL)
    polygon([(128, 496), (218, 466), (228, 552), (138, 578)], TEAL_D)
    circle(182, 632, 24, GOLD)
    circle(182, 632, 15, (255, 222, 130))
    rect(152, 506, 48, 13, WHITE, 200)
    # short corgi tail stub wagging below the backpack
    outlined_capsule(238, 758, 172, 736, 24, CORGI)
    circle(176, 738, 17, WHITE)

    # ---- near leg paddling the other way ----------------------------------
    outlined_capsule(356, 756, 300, 852, 44, SUIT)
    outlined_ellipse(292, 866, 50, 36, CORGI)
    ellipse(278, 872, 28, 21, WHITE)
    for dx in (-16, 0, 16):
        capsule(292 + dx, 844, 292 + dx, 858, 3, INK)
    # suit cuff stripes
    capsule(322, 812, 352, 828, 10, TEAL)

    # ---- far arm reaching toward the cup ----------------------------------
    outlined_capsule(500, 600, 586, 646, 36, SUIT)

    # ---- helmet + corgi head ----------------------------------------------
    hx, hy, hr = 368, 348, 196
    circle(hx, hy, hr, GLASS, 90)                # faint glass tint
    # ears first (tall corgi triangles) so the head overlaps their bases
    for (pts, inner) in [
            ([(252, 330), (272, 168), (362, 268)],
             [(282, 306), (292, 214), (336, 272)]),
            ([(484, 330), (464, 168), (374, 268)],
             [(454, 306), (444, 214), (400, 272)])]:
        polygon([(x, y) for x, y in pts], INK)
        cx = sum(p[0] for p in pts) / 3
        cy = sum(p[1] for p in pts) / 3
        polygon([(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88)
                 for x, y in pts], CORGI)
        polygon(inner, PINK)
    # head: wide orange skull, white blaze and muzzle
    outlined_ellipse(hx, hy + 26, 138, 118, CORGI, 6)
    ellipse(hx - 96, hy + 62, 52, 66, CORGI_L, 160)
    ellipse(hx + 96, hy + 62, 52, 66, CORGI_L, 160)
    polygon([(hx - 34, hy - 88), (hx + 34, hy - 88),
             (hx + 58, hy + 60), (hx - 58, hy + 60)], WHITE)   # blaze
    outlined_ellipse(hx, hy + 84, 88, 62, WHITE, 4)             # muzzle
    # happy closed-eye arcs (delighted slurp face)
    ellipse_ring(hx - 72, hy + 8, 30, 24, 9, INK, 255,
                 math.radians(195), math.radians(345))
    ellipse_ring(hx + 72, hy + 8, 30, 24, 9, INK, 255,
                 math.radians(195), math.radians(345))
    # raised brows
    capsule(hx - 100, hy - 42, hx - 48, hy - 56, 7, CORGI_D)
    capsule(hx + 100, hy - 42, hx + 48, hy - 56, 7, CORGI_D)
    # blush
    ellipse(hx - 104, hy + 66, 26, 15, PINK, 170)
    ellipse(hx + 104, hy + 66, 26, 15, PINK, 170)
    # nose
    outlined_ellipse(hx, hy + 52, 30, 21, INK, 2)
    ellipse(hx - 10, hy + 45, 10, 6, WHITE, 200)
    # wide-open happy mouth with tongue lolling out
    outlined_ellipse(hx, hy + 108, 46, 36, MOUTH, 4)
    ellipse(hx, hy + 122, 34, 22, PINK_D)
    ellipse(hx + 26, hy + 140, 24, 30, PINK)     # tongue flopping out
    capsule(hx + 26, hy + 122, hx + 26, hy + 152, 3, PINK_D)
    # helmet ring + collar + glass shine (open-front cartoon helmet)
    ring(hx, hy, hr, 17, INK)
    ring(hx, hy, hr, 10, (206, 220, 242))
    ellipse_ring(hx, hy, hr - 26, hr - 26, 13, WHITE, 150,
                 math.radians(140), math.radians(215))
    ellipse_ring(hx, hy, hr - 40, hr - 40, 8, WHITE, 110,
                 math.radians(150), math.radians(200))
    capsule(hx - 108, hy + hr - 6, hx + 108, hy + hr - 6, 20, INK)
    capsule(hx - 108, hy + hr - 10, hx + 108, hy + hr - 10, 14, TEAL)
    circle(hx - 128, hy + 118, 17, INK)          # helmet side lamp
    circle(hx - 128, hy + 118, 11, GOLD)
    circle(hx + 128, hy + 118, 17, INK)
    circle(hx + 128, hy + 118, 11, RED)

    # ---- ramen cup ---------------------------------------------------------
    cxp, cyp = 668, 668                          # cup centre
    # cup body (tapered) with outline
    polygon([(cxp - 104, cyp - 66), (cxp + 104, cyp - 66),
             (cxp + 78, cyp + 118), (cxp - 78, cyp + 118)], INK)
    polygon([(cxp - 96, cyp - 60), (cxp + 96, cyp - 60),
             (cxp + 71, cyp + 110), (cxp - 71, cyp + 110)], WHITE)
    # red band + wave pattern
    polygon([(cxp - 90, cyp + 6), (cxp + 90, cyp + 6),
             (cxp + 84, cyp + 52), (cxp - 84, cyp + 52)], RED)
    for i in range(5):
        wxv = cxp - 64 + i * 32
        ellipse_ring(wxv, cyp + 30, 15, 9, 5, WHITE, 230,
                     math.radians(180), math.radians(360))
    # broth surface + noodle swirls + toppings
    outlined_ellipse(cxp, cyp - 62, 104, 30, BROTH, 5)
    ellipse(cxp, cyp - 64, 92, 24, (255, 178, 92))
    for (ox, oy, rx) in [(-48, -66, 30), (6, -58, 36), (52, -68, 26)]:
        ellipse_ring(cxp + ox, cyp + oy, rx, rx * 0.34, 7, NOODLE)
        ellipse_ring(cxp + ox, cyp + oy, rx * 0.55, rx * 0.2, 6, NOODLE_D)
    circle(cxp + 72, cyp - 68, 15, WHITE)        # egg
    circle(cxp + 72, cyp - 68, 8, GOLD)
    for (ox, oy) in [(28, -76), (-64, -62), (-18, -78)]:
        ring(cxp + ox, cyp + oy, 7, 5, LAND_D)   # spring onion rings
    # "RAMEN" pixel text on the cup
    draw_text("RAMEN", cxp, cyp + 84, 4, RED_D)
    # steam curls (they drift sideways in zero gravity)
    for (sx, sy) in [(cxp - 56, cyp - 118), (cxp + 44, cyp - 128)]:
        pts = [(sx + 16 * math.sin(t * 2.4), sy - t * 62)
               for t in [i / 12 for i in range(13)]]
        polyline(pts, 5, (255, 255, 255), 165)

    # ---- noodles flying from cup to mouth ----------------------------------
    mouth = (hx + 6, hy + 104)
    for strand, (off, col, r) in enumerate(
            [(-16, NOODLE_D, 8), (0, NOODLE, 9), (16, NOODLE, 7)]):
        pts = []
        for i in range(25):
            t = i / 24
            x = (cxp - 30) + (mouth[0] - (cxp - 30)) * t
            y = (cyp - 84) + (mouth[1] - (cyp - 84)) * t
            y += math.sin(t * math.pi * 3.2 + strand * 1.3) * 30 * math.sin(t * math.pi)
            x += off * math.sin(t * math.pi)
            pts.append((x, y))
        polyline(pts, r + 3, INK)
        polyline(pts, r, col)
    # (noodle strands above already carry the flying-food gag)

    # ---- chopsticks: one held, one escaping --------------------------------
    # held chopsticks: long ends stick up past the paw, tips in the noodles
    capsule(528, 492, cxp - 24, cyp - 78, 8, INK)
    capsule(528, 492, cxp - 24, cyp - 78, 5, WOOD)
    capsule(560, 496, cxp - 4, cyp - 80, 8, INK)
    capsule(560, 496, cxp - 4, cyp - 80, 5, (172, 116, 70))
    # near arm + paw gripping them
    outlined_capsule(478, 646, 588, 574, 38, SUIT)
    capsule(540, 612, 566, 592, 11, TEAL)        # cuff stripe
    outlined_ellipse(600, 568, 40, 34, CORGI)
    ellipse(612, 578, 22, 17, WHITE)
    for dx in (-12, 4):
        capsule(600 + dx, 542, 600 + dx, 556, 3, INK)
    # escaping chopstick, tumbling away across the window with motion arcs
    capsule(782, 216, 884, 142, 8, INK)
    capsule(782, 216, 884, 142, 5, WOOD)
    ellipse_ring(832, 214, 58, 36, 5, WHITE, 180,
                 math.radians(200), math.radians(320))
    ellipse_ring(832, 214, 80, 50, 5, WHITE, 120,
                 math.radians(210), math.radians(310))
    star4(902, 130, 13, GOLD)

    # ---- floating broth droplets + noodle bits ------------------------------
    for (x, y, r) in [(566, 402, 13), (612, 452, 9), (492, 540, 10),
                      (700, 500, 11), (760, 560, 8), (448, 430, 8),
                      (640, 356, 9), (540, 640, 8)]:
        circle(x, y, r + 3, INK)
        circle(x, y, r, BROTH)
        circle(x - r // 3, y - r // 3, max(2, r // 3), WHITE, 220)
    for (x, y) in [(586, 330), (648, 282), (470, 610)]:
        ring(x, y, 12, 8, INK)
        ring(x, y, 12, 5, NOODLE)
    # sparkles of joy around the corgi
    for (x, y, r, c) in [(150, 250, 20, GOLD), (196, 420, 14, PINK),
                         (120, 560, 13, TEAL), (872, 700, 15, GOLD),
                         (250, 120, 15, GOLD)]:
        star4(x, y, r, c)
    # tiny floating heart
    hx2, hy2 = 176, 330
    circle(hx2 - 13, hy2, 15, PINK_D)
    circle(hx2 + 13, hy2, 15, PINK_D)
    polygon([(hx2 - 27, hy2 + 6), (hx2 + 27, hy2 + 6), (hx2, hy2 + 40)],
            PINK_D)

    # ---- frame border --------------------------------------------------------
    for i, c in enumerate([INK, GOLD]):
        w = 10 - i * 5
        rect(0, 0, SIZE, w, c)
        rect(0, SIZE - w, SIZE, w, c)
        rect(0, 0, w, SIZE, c)
        rect(SIZE - w, 0, w, SIZE, c)


# ------------------------------------------------------------- pixel text --
_FONT = {
    "R": ["1110", "1001", "1110", "1010", "1001"],
    "A": ["0110", "1001", "1111", "1001", "1001"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "E": ["1111", "1000", "1110", "1000", "1111"],
    "N": ["1001", "1101", "1011", "1001", "1001"],
}


def draw_text(text, cx, cy, scale, color):
    widths = [len(_FONT[ch][0]) for ch in text]
    total = (sum(widths) + len(text) - 1) * scale
    x = cx - total / 2
    for ch, w in zip(text, widths):
        for row, line in enumerate(_FONT[ch]):
            for col, bit in enumerate(line):
                if bit == "1":
                    rect(x + col * scale, cy + (row - 2) * scale,
                         scale, scale, color)
        x += (w + 1) * scale


# ------------------------------------------------------------------- PNG ---
def downscale():
    """Box-downscale the SS canvas to SIZE x SIZE raw RGB scanlines."""
    rows = []
    src = _buf
    stride = N * 3
    for y in range(SIZE):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        row = bytearray(SIZE * 3)
        j = 0
        for x in range(SIZE):
            i = r0 + x * 6
            k = r1 + x * 6
            row[j] = (src[i] + src[i + 3] + src[k] + src[k + 3] + 2) // 4
            row[j + 1] = (src[i + 1] + src[i + 4] + src[k + 1] + src[k + 4] + 2) // 4
            row[j + 2] = (src[i + 2] + src[i + 5] + src[k + 2] + src[k + 5] + 2) // 4
            j += 3
        rows.append(b"\x00" + bytes(row))
    return b"".join(rows)


def write_png(path):
    raw = downscale()
    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    os.chmod(path, 0o644)  # grader must read it regardless of umask
    print(f"wrote {path} ({SIZE}x{SIZE}, {size} bytes)")


if __name__ == "__main__":
    main()
