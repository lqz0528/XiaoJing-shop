"""10c 耗材: cleaning, pantry, safety and packing supplies (XJ0204-0228)."""
from __future__ import annotations

from . import parts as K
from .cat_paper import RED
from .pen import W2, W3

YELLOW = "#F2C230"


def tissue_box(p):
    K.shadow(p, 380)
    K.box3(p, 230, 392, 340, 180, d=40, dy=28, r=14)
    p.ellipse(400, 378, 84, 18, f="ink", op=0.24)
    p.path("M348 376c-22 -62 40 -84 30 -144c-6 -42 32 -74 74 -62c-32 32 -10 64 -32 106c-14 32 12 64 -22 100Z", f="white")


def jumbo_roll(p):
    K.shadow(p, 0)
    p.rect(640, 196, 22, 340, r=9, f="ink2")
    p.line(590, 360, 640, 360, sw=W2)
    p.rect(566, 386, 64, 246, r=6, f="white")
    K.roll(p, 466, 360, 152, f="white", core="accXL")


def paper_towel(p):
    K.shadow(p, 310)
    with p.at(400, 392, rot=-6):
        p.rect(-120, -164, 240, 168, r=10, f="white")
    for i in range(4):
        y = 462 - i * 26
        p.rect(246 + i * 4, y, 308, 40, r=8, f="white" if i % 2 == 0 else "accXL")


def hand_soap(p):
    K.shadow(p, 300)
    K.bottle(p, 324, 336, 150, 276, cap="pump")
    p.rect(344, 430, 110, 100, r=12, f="accL")
    for x, y, r in ((560, 300, 16), (604, 372, 11), (566, 430, 8)):
        p.circle(x, y, r, s="acc", sw=W2)


def sanitizer(p):
    K.shadow(p, 310)
    K.bottle(p, 324, 322, 150, 290, cap="flip")
    p.rect(344, 410, 110, 130, r=12, f="accL")
    p.rect(386, 446, 28, 58, f="white")
    p.rect(371, 461, 58, 28, f="white")


def trash_bag(p):
    K.shadow(p, 330)
    p.path("M300 292C228 362 208 472 250 572Q400 622 550 572C592 472 572 362 500 292Z", f="accL")
    p.path("M300 292Q400 250 500 292Q400 332 300 292Z", f="white")
    p.line(300, 292, 382, 322, sw=W2)
    p.line(500, 292, 418, 322, sw=W2)
    for x, y, r in ((332, 450, 8), (382, 520, 6), (470, 440, 7)):
        p.circle(x, y, r, s="white", sw=W3)


def cleaner_spray(p):
    K.shadow(p, 320)
    K.bottle(p, 306, 352, 156, 262, cap="spray")
    p.rect(326, 440, 116, 104, r=12, f="accL")
    for x, y, r in ((580, 300, 8), (626, 336, 6), (596, 384, 5), (640, 420, 7)):
        K.drop(p, x, y, r)


def cleaning_tools(p):
    K.shadow(p, 480)
    p.line(250, 186, 300, 462, sw=W2)                           # broom
    p.poly([(262, 450), (340, 464), (358, 592), (250, 582)], close=True, f="acc")
    for x in range(268, 352, 16):
        p.line(x, 472, x + 4, 584, s="white", sw=3)
    p.line(520, 186, 470, 418, sw=W2)                            # mop
    p.rect(430, 408, 80, 36, r=10, f="acc")
    for dx in range(-60, 61, 20):
        p.line(470, 440, 470 + dx, 606, sw=W2)
    p.line(640, 520, 690, 462, sw=W2)                            # dustpan
    p.poly([(540, 520), (660, 520), (640, 594), (560, 594)], close=True, r=6, f="accL")


def sponge_cloth(p):
    K.shadow(p, 390)
    K.box3(p, 214, 400, 226, 104, d=30, dy=22, r=14, f="accXL")
    p.rect(214, 460, 226, 44, r=(0, 0, 8, 8), f="ink")
    p.poly([(474, 418), (642, 398), (658, 560), (490, 582)], close=True, r=16, f="accL")
    p.line(506, 470, 632, 454, s="white", sw=W3)
    p.line(502, 514, 636, 498, s="white", sw=W3)


def air_freshener(p):
    K.shadow(p, 300)
    K.aerosol(p, 360, 600, w=160, h=320)
    K.sparkle(p, 590, 300, 20)
    K.sparkle(p, 620, 420, 12)
    K.sparkle(p, 570, 500, 9)


def paper_cups(p):
    K.shadow(p, 360)
    for i in range(4, -1, -1):
        K.cup(p, 400, 296 + i * 20, 190, 226, handle=False)
    p.poly([(309, 420), (491, 420), (484, 500), (316, 500)], close=True, f="accL")


def tea_coffee(p):
    K.shadow(p, 400)
    K.box3(p, 190, 296, 230, 270, d=40, dy=28, r=10)
    p.rect(190, 296, 230, 56, r=(10, 10, 0, 0), f="acc")
    p.circle(305, 432, 48, f="accXL")
    p.path("M282 446q18 -46 56 -36q-8 46 -56 36Z", f="acc")
    K.cup(p, 560, 372, 156, 150)
    p.ellipse(560, 372, 78, 20, f="ink")
    for x, y, rot in ((610, 596, 20), (666, 540, -30), (566, 626, 60)):
        with p.at(x, y, rot=rot):
            p.ellipse(0, 0, 23, 15, f="acc")
            p.line(0, -13, 0, 13, sw=W3)


def water_bottle(p):
    K.shadow(p, 350)
    p.rect(366, 134, 68, 60, r=8, f="ink2")
    p.path(
        "M366 188v22c-90 20-126 92-126 182v130q0 50 50 50h220q50 0 50-50v-130c0-90-36-162-126-182v-22Z",
        f="accXL",
    )
    for y in (340, 410, 480):
        p.line(244, y, 556, y, s="ink2", sw=W3)
    p.rrect(330, 246, 140, 48, r=24, f="white")


def filter_cartridge(p):
    K.shadow(p, 310)
    K.cylinder(p, 310, 256, 180, 320)
    p.rect(310, 256, 180, 40, f="acc")
    p.ellipse(400, 256, 90, 30, f="acc")
    p.rect(310, 540, 180, 50, f="acc")
    p.path("M310 590a90 30 0 0 0 180 0Z", f="acc")
    K.dots(p, 340, 336, 9, 8, gap=15, r=3, f="ink2")
    K.drop(p, 574, 400, 32)


def face_mask(p):
    K.shadow(p, 0)
    p.curve([(222, 334), (150, 334), (150, 458), (222, 458)], sw=W2)
    p.curve([(578, 334), (650, 334), (650, 458), (578, 458)], sw=W2)
    p.path("M220 320Q400 250 580 320V470Q400 562 220 470Z", f="white")
    for y in (372, 412, 452):
        p.curve([(238, y), (400, y - 12), (562, y)], s="ink2", sw=W3)
    p.rect(386, 304, 28, 20, r=6, f="acc")


def _glove(p, f):
    with p.at(444, 440, rot=38):
        p.rrect(-16, -10, 62, 126, r=28, f=f)
    p.path(
        "M300 580V322a18 18 0 0 1 36 0V400a18 18 0 0 1 36 0V292a18 18 0 0 1 36 0V400"
        "a18 18 0 0 1 36 0V324a18 18 0 0 1 36 0V470c0 50-18 84-36 110Z",
        f=f,
    )
    p.rect(292, 560, 160, 44, r=8, f="acc")


def gloves(p):
    K.shadow(p, 0)
    with p.at(110, -70, s=0.82):
        _glove(p, "white")
    _glove(p, "accL")


def first_aid_kit(p):
    K.shadow(p, 390)
    p.rrect(328, 246, 144, 64, r=24, f="acc")
    p.rrect(210, 300, 380, 302, r=28, f="white")
    p.line(210, 566, 590, 566, sw=W2)
    p.rect(358, 386, 84, 156, f="acc")
    p.rect(322, 422, 156, 84, f="acc")


def fire_extinguisher(p):
    K.shadow(p, 270)
    p.rect(374, 164, 52, 66, r=8, f="ink2")
    p.line(356, 182, 444, 182, sw=W2)
    p.rect(386, 140, 28, 28, r=6, f="acc")
    p.circle(322, 194, 22, f="white")
    p.line(322, 194, 332, 184, sw=W3)
    p.path("M322 216C286 262 320 330 338 384", s="ink", sw=W2)
    p.rrect(334, 384, 46, 64, r=12, f="ink")
    p.path("M340 246Q300 278 300 340V552q0 40 40 40h120q40 0 40-40V340q0-62-40-94Z", f="acc")
    p.rect(320, 418, 160, 96, r=8, f="white")
    K.hlines(p, 338, 450, 120, 1, s="ink2")
    K.hlines(p, 338, 474, 86, 1, s="ink2")
    p.rrect(288, 586, 224, 20, r=10, f="ink2")


def safety_signs(p):
    K.shadow(p, 0)
    p.poly([(400, 186), (594, 522), (206, 522)], close=True, r=30, f=YELLOW)
    p.line(400, 300, 400, 420, s="ink", sw=W2)
    p.circle(400, 462, 11, f="ink")
    p.circle(238, 596, 64, f="white")
    p.circle(238, 596, 64, s=RED, sw=W2)
    p.line(193, 596, 283, 596, s=RED, sw=W2)
    p.rrect(520, 538, 160, 110, r=12, f="acc")
    p.circle(600, 570, 13, f="white")
    p.line(600, 588, 600, 622, s="white", sw=W2)
    p.line(600, 598, 580, 610, s="white", sw=W2)
    p.line(600, 598, 620, 610, s="white", sw=W2)


def esd_gear(p):
    K.shadow(p, 390)
    p.poly([(394, 546), (660, 502), (690, 596), (424, 640)], close=True, r=10, f="accL")
    K.coil(p, 330, 426, 170, 112, count=3)
    p.rrect(176, 296, 156, 116, r=52, f="acc")
    p.rect(194, 332, 120, 44, r=18, f="accXL")
    p.curve([(490, 392), (570, 356), (600, 300)])
    for y, half in ((326, 32), (346, 20), (366, 8)):
        p.line(600 - half, y, 600 + half, y, sw=W2)


def courier_bag(p):
    K.shadow(p, 0)
    with p.at(400, 420, rot=-8):
        p.rect(-220, -250, 440, 500, r=18, f="accL")
        p.poly([(-220, -250), (220, -250), (220, -164), (-220, -164)], f="acc")
        p.line(-220, -164, 220, -164, s="ink2", sw=W3, dash="8 8")
        p.rect(-150, -92, 300, 196, r=6, f="white")
        K.barcode(p, -130, -70, 150, 30)
        K.hlines(p, -130, 8, 220, 3, gap=28)


def bubble_wrap(p):
    K.shadow(p, 390)
    p.poly([(292, 548), (566, 548), (546, 644), (272, 644)], close=True, r=6, f="accXL")
    K.dots(p, 304, 580, 11, 2, gap=22, r=6, f="white")
    p.rect(250, 290, 270, 260, f="accXL")
    p.ellipse(520, 420, 70, 130, f="accXL")
    p.ellipse(520, 420, 70, 130)
    p.ellipse(520, 420, 22, 40, f="white")
    p.line(250, 290, 520, 290)
    p.line(250, 550, 520, 550)
    p.ellipse(250, 420, 70, 130, f="accXL")
    p.ellipse(250, 420, 70, 130)


def carton_box(p):
    K.shadow(p, 450)
    K.carton(p, 400, 624, w=380, h=250)


def thermal_label(p):
    K.shadow(p, 310)
    for i in (2, 1):
        p.rect(230 + i * 6, 254 - i * 26, 340, 300, r=8, f="accXL", s="ink2", sw=W3)
    p.rect(242, 228, 340, 300, r=8, f="white")
    K.barcode(p, 272, 266, 210, 76)
    K.hlines(p, 272, 392, 240, 3, gap=32)
    K.hlines(p, 272, 482, 150, 1)


def cable_ties(p):
    K.shadow(p, 0)
    K.roll(p, 610, 470, 112, f="accXL", core="white")
    for x, y, rot, length, w in ((170, 340, -34, 360, 28), (230, 610, -22, 300, 22)):
        with p.at(x, y, rot=rot):
            p.rect(-w * 0.9, -w * 0.95, w * 1.8, w * 1.9, r=6, f="acc")
            p.rect(0, -w / 2, length, w, r=w / 4, f="acc")
            p.rect(length - w * 0.2, -w * 0.2, w * 0.7, w * 0.4, r=3, f="acc")
            for xx in range(24, length - 10, 22):
                p.line(xx, -w / 2 + 4, xx, w / 2 - 4, s="white", sw=3)
