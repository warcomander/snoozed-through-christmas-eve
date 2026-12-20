#!/usr/bin/env python3
"""Snoozed Through Christmas Eve.

A wordless PIL picture: a giant reindeer fast asleep in the snow on
Christmas Eve, harness half on (bell collar fitted, chest strap unbuckled
and trailing), reins slack to a waiting gift-laden sleigh, an alarm clock
ringing unheeded by its hoof, and Santa standing hands-on-hips, tapping
his boot. Writes /output/entry.png, 1024x1024.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor, downscaled at the end
W = H = 1024 * S
rng = random.Random(20261220)

# palette -----------------------------------------------------------------
NAVY_TOP = (13, 24, 68)
NAVY_BOT = (38, 64, 128)
MOON = (255, 243, 196)
SNOW = (233, 242, 255)
SNOW_SHADE = (186, 211, 244)
PINE = (18, 84, 66)
PINE_DARK = (12, 62, 52)
FUR = (168, 104, 58)
FUR_DARK = (138, 80, 42)
FUR_LIGHT = (196, 132, 80)
CREAM = (250, 231, 199)
MUZZLE = (244, 205, 155)
NOSE = (226, 30, 44)
CHEEK = (247, 141, 141)
HOOF = (62, 36, 26)
RED = (206, 32, 44)
RED_DARK = (158, 20, 36)
GOLD = (250, 190, 60)
GREEN = (28, 140, 92)
SKIN = (250, 205, 170)
WHITE = (255, 255, 255)
INK = (46, 28, 22)
LIGHTS = [(255, 84, 84), (255, 196, 64), (92, 220, 140),
          (96, 180, 255), (255, 130, 200), (170, 140, 255)]


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(d, x0, y0, x1, y1, **kw):
    d.ellipse(box(x0, y0, x1, y1), **kw)


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), **kw)


def line(d, pts, fill, width, joint="curve"):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=max(1, int(sc(width))), joint=joint)


def arc(d, x0, y0, x1, y1, a0, a1, fill, width):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=max(1, int(sc(width))))


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def bez(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def thick_curve(d, pts, fill, w0, w1):
    """Stroke a polyline tapering from w0 to w1 (antlers, legs, straps)."""
    for i in range(len(pts) - 1):
        t = i / max(1, len(pts) - 2)
        w = w0 + (w1 - w0) * t
        line(d, [pts[i], pts[i + 1]], fill, w)
        ell(d, pts[i][0] - w / 2, pts[i][1] - w / 2,
            pts[i][0] + w / 2, pts[i][1] + w / 2, fill=fill)


def star(d, cx, cy, r, fill):
    line(d, [(cx - r, cy), (cx + r, cy)], fill, 2)
    line(d, [(cx, cy - r), (cx, cy + r)], fill, 2)
    ell(d, cx - 2, cy - 2, cx + 2, cy + 2, fill=fill)


def pine(d, cx, base, h, tone):
    w = h * 0.42
    rrect(d, cx - 7, base - 26, cx + 7, base, 4, fill=(92, 58, 38))
    for i, f in enumerate((1.0, 0.78, 0.54)):
        yb = base - 14 - i * h * 0.27
        yt = yb - h * 0.52
        poly(d, [(cx - w * f / 2, yb), (cx + w * f / 2, yb), (cx, yt)],
             fill=tone)
        # snow resting on each tier's shoulders
        poly(d, [(cx - w * f * 0.30, yb - h * 0.20),
                 (cx - w * f * 0.08, yb - h * 0.20),
                 (cx, yt + h * 0.10)], fill=SNOW)
        poly(d, [(cx + w * f * 0.30, yb - h * 0.20),
                 (cx + w * f * 0.08, yb - h * 0.20),
                 (cx, yt + h * 0.10)], fill=SNOW)


def gift(d, x, y, w, h, body, ribbon):
    rrect(d, x, y, x + w, y + h, 5, fill=body)
    rrect(d, x - 3, y - 9, x + w + 3, y + 5, 4, fill=body)
    d.rectangle(box(x + w / 2 - 6, y - 9, x + w / 2 + 6, y + h), fill=ribbon)
    d.rectangle(box(x, y + h / 2 - 5, x + w, y + h / 2 + 5), fill=ribbon)
    for sgn in (-1, 1):
        arc(d, x + w / 2 + sgn * 20 - 11, y - 30, x + w / 2 + sgn * 20 + 11,
            y - 8, 0, 360, ribbon, 5)


def bell(d, cx, cy, r):
    ell(d, cx - r, cy - r, cx + r, cy + r, fill=GOLD)
    ell(d, cx - r * 0.55, cy - r * 0.7, cx - r * 0.05, cy - r * 0.15,
        fill=(255, 230, 150))
    line(d, [(cx - r * 0.7, cy + r * 0.35), (cx + r * 0.7, cy + r * 0.35)],
         (176, 118, 20), 3)
    ell(d, cx - 3, cy + r * 0.35, cx + 3, cy + r * 0.35 + 6, fill=INK)


def sky():
    """Vertical gradient built small and resized (fast), plus glow."""
    g = Image.linear_gradient("L").resize((1, 256))
    top = Image.new("RGB", (1, 256), NAVY_TOP)
    bot = Image.new("RGB", (1, 256), NAVY_BOT)
    strip = Image.composite(bot, top, g)
    img = strip.resize((W, H)).convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, 700, 8, 1010, 318, fill=(255, 240, 190, 70))
    ell(gd, 430, 180, 1024, 760, fill=(120, 160, 255, 34))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(sc(46))))
    return img


def background(d):
    for _ in range(150):                       # stars
        x, y = rng.uniform(0, 1024), rng.uniform(0, 620)
        r = rng.uniform(1.2, 3.2)
        ell(d, x - r, y - r, x + r, y + r,
            fill=(255, 255, 255, rng.randint(90, 230)))
    for x, y, r in [(120, 90, 9), (520, 60, 7), (660, 150, 8), (60, 300, 7),
                    (430, 210, 6), (960, 380, 7)]:
        star(d, x, y, r, (255, 246, 205, 220))
    # moon with craters and a sleepy crescent shadow
    ell(d, 782, 42, 936, 196, fill=MOON)
    for x, y, r in [(832, 96, 20), (880, 140, 14), (812, 146, 10)]:
        ell(d, x - r, y - r, x + r, y + r, fill=(240, 222, 168))
    arc(d, 800, 92, 852, 118, 15, 165, (196, 172, 120), 5)   # closed moon eye
    arc(d, 838, 138, 878, 162, 20, 160, (196, 172, 120), 5)  # content smile
    # distant pines
    for cx, base, h, tone in [(28, 712, 330, PINE_DARK), (118, 700, 240, PINE),
                               (972, 706, 320, PINE_DARK), (884, 690, 210, PINE),
                               (612, 668, 150, PINE_DARK)]:
        pine(d, cx, base, h, tone)
    # string of lights sagging between the far pines
    pts = bez((40, 470), (300, 560), (700, 560), (965, 452))
    line(d, pts, (30, 40, 70), 3)
    for i in range(4, len(pts) - 3, 4):
        x, y = pts[i]
        c = LIGHTS[(i // 4) % len(LIGHTS)]
        ell(d, x - 10, y + 2, x + 10, y + 22, fill=c + (70,))
        ell(d, x - 5, y + 5, x + 5, y + 17, fill=c)
    # snowfield: two drifts
    poly(d, [(0, 716), (240, 688), (560, 700), (820, 682), (1024, 700),
             (1024, 1024), (0, 1024)], fill=SNOW)
    poly(d, [(0, 820), (300, 786), (640, 806), (1024, 780),
             (1024, 1024), (0, 1024)], fill=(243, 248, 255))
    for _ in range(90):                        # sparkle in the snow
        x, y = rng.uniform(0, 1024), rng.uniform(720, 1010)
        r = rng.uniform(1, 2.6)
        ell(d, x - r, y - r, x + r, y + r, fill=(255, 255, 255, 200))


def sleigh_and_santa(d):
    # runners + struts
    arc(d, 452, 560, 940, 706, 8, 172, GOLD, 11)
    line(d, [(905, 612), (952, 560)], GOLD, 11)
    arc(d, 918, 522, 982, 592, 200, 40, GOLD, 11)
    for x in (540, 660, 790):
        line(d, [(x, 596), (x - 8, 648)], GOLD, 9)
    # sack of toys and gifts piled high
    ell(d, 640, 268, 838, 470, fill=(168, 34, 48))
    ell(d, 676, 300, 800, 430, fill=(190, 46, 58))
    poly(d, [(706, 286), (742, 238), (778, 286)], fill=(150, 28, 42))
    rrect(d, 700, 278, 784, 300, 9, fill=GOLD)
    gift(d, 566, 330, 92, 84, GREEN, GOLD)
    gift(d, 742, 300, 76, 70, (52, 110, 210), WHITE)
    gift(d, 636, 392, 64, 56, (140, 84, 200), (255, 210, 90))
    # candy cane poking out of the sack
    thick_curve(d, bez((812, 330), (816, 268), (852, 240), (884, 262)),
                WHITE, 17, 15)
    for t in (0.15, 0.38, 0.62, 0.85):
        p = bez((812, 330), (816, 268), (852, 240), (884, 262))[int(t * 48)]
        line(d, [(p[0] - 8, p[1] + 5), (p[0] + 8, p[1] - 5)], RED, 7)
    # sleigh body with gold trim and scrollwork
    poly(d, [(472, 452), (876, 452), (838, 596), (520, 596)], fill=RED)
    poly(d, [(472, 452), (876, 452), (866, 500), (484, 500)], fill=RED_DARK)
    rrect(d, 462, 436, 886, 462, 12, fill=GOLD)
    for cx in (560, 660, 760):
        arc(d, cx - 42, 500, cx + 42, 584, 180, 540, GOLD, 7)
        ell(d, cx - 8, 534, cx + 8, 550, fill=GOLD)
    for cx in (516, 616, 716, 816):
        bell(d, cx, 478, 11)
    # lantern hanging off the front curl
    line(d, [(486, 398), (486, 432)], INK, 5)
    rrect(d, 462, 432, 510, 492, 8, fill=(70, 46, 30))
    ell(d, 474, 444, 498, 480, fill=(255, 214, 110))
    ell(d, 480, 452, 492, 472, fill=(255, 246, 200))

    # ---- Santa, hands on hips, one boot tapping ----
    sx = 892
    # legs: one planted, one mid-tap with motion arcs
    rrect(d, sx - 46, 588, sx - 8, 668, 14, fill=RED_DARK)
    rrect(d, sx + 14, 588, sx + 50, 650, 14, fill=RED_DARK)
    ell(d, sx - 62, 652, sx - 2, 684, fill=HOOF)
    ell(d, sx + 16, 632, sx + 76, 664, fill=HOOF)
    for r in (26, 42):
        arc(d, sx + 58 - r, 646 - r, sx + 58 + r, 646 + r, 300, 60,
            (150, 200, 255), 5)
    # coat + belt
    poly(d, [(sx - 78, 470), (sx + 78, 470), (sx + 62, 606), (sx - 62, 606)],
         fill=RED)
    rrect(d, sx - 10, 462, sx + 10, 606, 8, fill=WHITE)
    rrect(d, sx - 66, 540, sx + 66, 574, 8, fill=(52, 36, 30))
    rrect(d, sx - 20, 544, sx + 20, 570, 4, outline=GOLD, width=int(sc(7)))
    # arms akimbo: elbows out, fists on belt
    thick_curve(d, bez((sx - 66, 486), (sx - 118, 520), (sx - 104, 566),
                       (sx - 58, 560)), RED, 34, 30)
    thick_curve(d, bez((sx + 66, 486), (sx + 118, 520), (sx + 104, 566),
                       (sx + 58, 560)), RED, 34, 30)
    ell(d, sx - 76, 542, sx - 40, 578, fill=SKIN)
    ell(d, sx + 40, 542, sx + 76, 578, fill=SKIN)
    # beard, face, hat
    ell(d, sx - 66, 356, sx + 66, 500, fill=WHITE)
    ell(d, sx - 48, 316, sx + 48, 412, fill=SKIN)
    ell(d, sx - 58, 392, sx + 58, 486, fill=WHITE)
    ell(d, sx - 16, 378, sx + 16, 404, fill=(244, 150, 140))     # nose
    ell(d, sx - 38, 344, sx - 18, 366, fill=INK)                  # eyes
    ell(d, sx + 18, 344, sx + 38, 366, fill=INK)
    line(d, [(sx - 44, 332), (sx - 14, 344)], WHITE, 11)          # brows
    line(d, [(sx + 44, 332), (sx + 14, 344)], WHITE, 11)
    arc(d, sx - 20, 408, sx + 20, 436, 200, 340, (150, 90, 80), 6)  # frown
    poly(d, [(sx - 54, 330), (sx + 40, 322), (sx + 86, 262)], fill=RED)
    rrect(d, sx - 58, 314, sx + 58, 342, 13, fill=WHITE)
    ell(d, sx + 66, 240, sx + 106, 280, fill=WHITE)


def antler(d, base, lean, flip):
    """One antler with tines, wrapped in Christmas lights."""
    main = bez(base, (base[0] + lean * 0.4, base[1] - 120),
               (base[0] + lean, base[1] - 210),
               (base[0] + lean * 1.15, base[1] - 300))
    thick_curve(d, main, (122, 78, 44), 21, 9)
    for t, dx, dy in [(0.30, -86 * flip, -58), (0.55, -70 * flip, -84),
                      (0.78, 62 * flip, -66)]:
        p = main[int(t * 48)]
        tine = bez(p, (p[0] + dx * 0.6, p[1] + dy * 0.5),
                   (p[0] + dx, p[1] + dy * 0.8), (p[0] + dx * 1.05, p[1] + dy))
        thick_curve(d, tine, (122, 78, 44), 13, 6)
    for i in range(2, 47, 5):                  # bulbs along the beam
        x, y = main[i]
        c = LIGHTS[(i // 5) % len(LIGHTS)]
        ell(d, x - 13, y - 13, x + 13, y + 13, fill=c + (80,))
        ell(d, x - 8, y - 8, x + 8, y + 8, fill=c)
        ell(d, x - 3, y - 4, x + 1, y, fill=WHITE)


def reindeer(d):
    # soft contact shadow
    ell(d, 90, 856, 880, 968, fill=(168, 198, 238, 150))
    # far-side legs sprawled behind the body
    thick_curve(d, bez((640, 770), (760, 800), (830, 812), (878, 806)),
                FUR_DARK, 52, 40)
    ell(d, 852, 776, 922, 836, fill=HOOF)
    thick_curve(d, bez((520, 800), (600, 852), (640, 876), (676, 880)),
                FUR_DARK, 50, 38)
    ell(d, 646, 850, 716, 910, fill=HOOF)
    # tail
    ell(d, 742, 540, 822, 622, fill=CREAM)
    # body: big rounded barrel lying on its side
    ell(d, 360, 528, 826, 902, fill=FUR)
    ell(d, 438, 656, 772, 888, fill=CREAM)     # pale belly
    # fur shading strokes along the back
    for i in range(16):
        t = i / 15
        x = 430 + t * 330
        y = 556 + 40 * math.sin(t * math.pi)
        line(d, [(x, y), (x - 14, y + 24)], (150, 92, 50), 4)
    for i in range(14):
        x = 470 + i * 22
        line(d, [(x, 852 - 18 * math.sin(i / 13 * math.pi)),
                 (x - 10, 876 - 18 * math.sin(i / 13 * math.pi))],
             (232, 205, 168), 5)
    # near hind leg folded forward, hoof upturned
    thick_curve(d, bez((726, 792), (652, 876), (566, 912), (486, 910)),
                FUR_DARK, 68, 50)
    thick_curve(d, bez((726, 788), (652, 868), (566, 902), (486, 902)),
                FUR, 58, 42)
    ell(d, 420, 872, 516, 936, fill=HOOF)
    line(d, [(468, 878), (468, 930)], (40, 24, 18), 6)
    # near front leg stretched out toward the alarm clock, clearly a leg:
    # shoulder, knee bend, cannon bone, split hoof
    thick_curve(d, bez((430, 730), (360, 800), (300, 838), (238, 856)),
                FUR, 62, 44)
    ell(d, 182, 826, 262, 892, fill=HOOF)
    line(d, [(222, 832), (222, 886)], (40, 24, 18), 6)
    # second front leg tucked under the chin like a pillow
    thick_curve(d, bez((452, 700), (404, 772), (372, 820), (330, 846)),
                FUR_LIGHT, 56, 42)
    ell(d, 282, 820, 356, 880, fill=HOOF)
    line(d, [(319, 826), (319, 874)], (40, 24, 18), 6)

    # ---- half-on harness ----
    # bell collar fitted around the neck
    thick_curve(d, bez((452, 560), (420, 660), (428, 760), (486, 836)),
                RED, 46, 46)
    thick_curve(d, bez((452, 560), (420, 660), (428, 760), (486, 836)),
                RED_DARK, 46, 46)
    thick_curve(d, bez((466, 566), (436, 662), (444, 756), (498, 828)),
                RED, 40, 40)
    for t in (0.18, 0.42, 0.66, 0.88):
        p = bez((466, 566), (436, 662), (444, 756), (498, 828))[int(t * 48)]
        bell(d, p[0] - 6, p[1], 17)
    # chest strap NOT buckled: it dangles from the collar, buckle open
    # in the snow — the "half on" tell
    strap = bez((486, 800), (560, 880), (596, 936), (600, 976))
    thick_curve(d, strap, RED_DARK, 30, 26)
    thick_curve(d, bez((486, 800), (560, 880), (596, 936), (600, 976)),
                RED, 22, 19)
    for t in (0.25, 0.5, 0.75):                # punched holes, none used
        p = strap[int(t * 48)]
        ell(d, p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4, fill=(120, 16, 28))
    rrect(d, 566, 962, 640, 1010, 8, outline=GOLD, width=int(sc(11)))
    line(d, [(603, 968), (603, 1004)], GOLD, 8)   # loose buckle pin
    # slack rein from collar up to the sleigh, sagging in a deep U
    rein = bez((470, 600), (620, 716), (760, 660), (852, 540))
    line(d, rein, (122, 44, 40), 9)
    line(d, bez((470, 616), (620, 738), (762, 682), (856, 560)),
         (150, 60, 52), 7)

    # ---- head: the star, ~40% of frame width ----
    antler(d, (150, 452), -52, 1)
    antler(d, (356, 442), 58, -1)
    # ears, flopped
    ell(d, 44, 452, 152, 566, fill=FUR_DARK)
    ell(d, 70, 478, 132, 544, fill=(247, 170, 170))
    ell(d, 392, 446, 492, 552, fill=FUR_DARK)
    ell(d, 414, 470, 468, 530, fill=(247, 170, 170))
    ell(d, 92, 380, 470, 792, fill=FUR)        # skull
    ell(d, 118, 420, 444, 700, fill=FUR_LIGHT)
    # snow cap melting on top
    ell(d, 150, 356, 420, 452, fill=WHITE)
    ell(d, 196, 336, 372, 420, fill=WHITE)
    for x, y in [(210, 440), (300, 452), (380, 436)]:
        ell(d, x - 9, y - 6, x + 9, y + 20, fill=WHITE)
    # muzzle
    ell(d, 104, 560, 436, 792, fill=MUZZLE)
    ell(d, 150, 592, 392, 772, fill=(248, 219, 178))
    # cheeks
    ell(d, 118, 566, 216, 648, fill=CHEEK + (190,))
    ell(d, 330, 556, 424, 634, fill=CHEEK + (190,))
    # closed happy eyes with lashes
    arc(d, 150, 486, 238, 548, 12, 168, INK, 11)
    arc(d, 300, 480, 388, 542, 12, 168, INK, 11)
    for x, y, dx in [(158, 528, -12), (180, 540, -6), (380, 522, 12),
                     (358, 534, 6)]:
        line(d, [(x, y), (x + dx, y + 16)], INK, 7)
    # brows raised in bliss
    arc(d, 156, 452, 232, 500, 200, 335, FUR_DARK, 9)
    arc(d, 306, 446, 382, 494, 205, 340, FUR_DARK, 9)
    # big red nose with glossy highlight
    ell(d, 196, 598, 330, 716, fill=NOSE)
    ell(d, 222, 616, 276, 656, fill=(255, 120, 120))
    ell(d, 238, 622, 262, 642, fill=(255, 205, 205))
    # sleep bubble: clearly OUTSIDE the muzzle, on a thin stem from the
    # nostril, big and pale so it never reads as a monocle
    line(d, [(324, 632), (414, 584)], (190, 224, 250), 7)
    ell(d, 402, 500, 530, 628, fill=(205, 232, 255, 120),
        outline=(235, 248, 255), width=int(sc(6)))
    arc(d, 428, 522, 504, 598, 120, 250, WHITE, 9)
    ell(d, 436, 532, 460, 556, fill=(255, 255, 255, 220))
    # smiling mouth, tongue lolling, drool strand to the snow
    arc(d, 196, 692, 330, 786, 18, 162, INK, 10)
    ell(d, 286, 742, 340, 792, fill=(247, 130, 155))
    line(d, [(300, 760), (300, 786)], (214, 96, 122), 5)
    thick_curve(d, bez((214, 762), (206, 812), (210, 852), (216, 884)),
                (168, 216, 252), 9, 6)
    ell(d, 196, 878, 240, 906, fill=(168, 216, 252, 190))


def alarm_clock(d):
    cx, cy = 118, 884
    # ringing arcs
    for r in (84,):
        arc(d, cx - r, cy - r, cx + r, cy + r, 205, 335, GOLD, 8)
    # bells + hammer
    ell(d, cx - 78, cy - 96, cx - 22, cy - 52, fill=GOLD)
    ell(d, cx + 22, cy - 96, cx + 78, cy - 52, fill=GOLD)
    line(d, [(cx, cy - 62), (cx, cy - 96)], INK, 8)
    ell(d, cx - 11, cy - 108, cx + 11, cy - 86, fill=RED)
    # body + face
    ell(d, cx - 72, cy - 72, cx + 72, cy + 72, fill=RED)
    ell(d, cx - 58, cy - 58, cx + 58, cy + 58, fill=(255, 250, 238))
    for k in range(12):                        # hour ticks, no numerals
        a = k * math.pi / 6
        r0 = 44 if k % 3 else 40
        line(d, [(cx + r0 * math.sin(a), cy - r0 * math.cos(a)),
                 (cx + 52 * math.sin(a), cy - 52 * math.cos(a))], INK,
             6 if k % 3 == 0 else 4)
    line(d, [(cx, cy), (cx, cy - 46)], INK, 9)          # midnight: on the dot
    line(d, [(cx, cy), (cx + 34, cy + 20)], INK, 9)
    ell(d, cx - 8, cy - 8, cx + 8, cy + 8, fill=RED)
    # legs splayed in the snow
    line(d, [(cx - 40, cy + 62), (cx - 58, cy + 104)], INK, 9)
    line(d, [(cx + 40, cy + 62), (cx + 58, cy + 104)], INK, 9)


def falling_snow(img):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(260):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
        r = rng.uniform(1.6, 5.2)
        ell(d, x - r, y - r, x + r, y + r,
            fill=(255, 255, 255, rng.randint(70, 190)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(0.7))))


def grain(img):
    """Fine photographic grain from random bytes: rich file, fast."""
    raw = rng.randbytes(256 * 256)
    noise = Image.frombytes("L", (256, 256), raw).resize(img.size,
                                                         Image.BILINEAR)
    base = img.convert("RGB")
    return Image.blend(base, Image.merge(
        "RGB", (noise, noise, noise)), 0.03)


def main():
    img = sky()
    d = ImageDraw.Draw(img, "RGBA")
    background(d)
    sleigh_and_santa(d)
    reindeer(d)
    alarm_clock(d)
    falling_snow(img)
    img = img.resize((1024, 1024), Image.LANCZOS)
    img = grain(img)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
