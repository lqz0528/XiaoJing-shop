"""10a 耗材: print consumables, paper and accounting supplies (XJ0119-0151)."""
from __future__ import annotations

import math
from functools import partial

from . import parts as K
from .pen import W2, W3
from .render import place

RED = "#D64545"
PASTELS = ("#F6C9CC", "#CFE8F7", "#FDF1B8", "#D8F0D0", "#E9DCF5")


def toner_cartridge(p, color=False):
    K.shadow(p, 420)
    p.rect(248, 296, 230, 50, r=22, f="accL")                # top ridge
    p.rect(218, 326, 364, 176, r=36, f="white")
    if color:
        p.rect(250, 370, 150, 88, r=10, f="white")
        for i, c in enumerate(K.CMY + ("#1F2933",)):
            p.rect(256, 376 + i * 19, 138, 19, f=c)
        p.rect(250, 370, 150, 88, r=10)
    else:
        p.rect(250, 370, 150, 88, r=10, f="ink")
        K.hlines(p, 270, 404, 104, 2, gap=18, s="white")
    for x in (436, 476, 516):
        p.circle(x, 414, 17, f="accL")
        p.circle(x, 414, 5, f="ink2")
    p.rect(582, 376, 26, 76, r=8, f="ink2")


def ink_cartridge(p):
    K.shadow(p, 270)
    p.rect(358, 196, 84, 60, r=10, f="ink2")
    p.poly([(300, 244), (500, 244), (500, 462), (438, 556), (300, 556)], close=True, r=22, f="white")
    p.rect(322, 274, 156, 46, r=8, f="acc")
    p.circle(400, 408, 54, f="accL")
    K.drop(p, 400, 410, 24, f="ink")


def toner_bottle(p):
    K.shadow(p, 310)
    p.poly([(366, 108), (434, 108), (428, 192), (372, 192)], close=True, f="acc")
    p.rect(326, 186, 148, 84, r=22, f="acc")
    p.rect(288, 262, 224, 322, r=36, f="white")
    p.rect(312, 356, 176, 128, r=14, f="accL")
    K.dots(p, 340, 392, 9, 5, gap=16, r=4, f="ink2")


def waste_toner_box(p):
    K.shadow(p, 340)
    p.rect(330, 256, 140, 50, r=16, f="acc")
    p.rect(540, 330, 30, 64, r=8, f="ink2")
    p.rrect(258, 298, 284, 264, r=26, f="white")
    p.rect(280, 320, 240, 220, r=14, f="accXL")
    p.poly([(280, 512), (330, 480), (400, 496), (470, 472), (520, 504), (520, 540), (280, 540)], close=True, f="ink")
    p.rect(280, 320, 240, 220, r=14)


def drum_unit(p):
    K.shadow(p, 400)
    p.rect(540, 384, 76, 42, r=10, f="ink2")
    p.rrect(236, 358, 316, 94, r=47, f="accL")
    p.line(270, 382, 530, 382, s="white", sw=W3)
    for ang in range(0, 360, 40):
        a = math.radians(ang)
        p.circle(238 + 56 * math.cos(a), 405 + 56 * math.sin(a), 10, f="white")
    p.circle(238, 405, 56, f="white")
    p.circle(238, 405, 15, f="ink2")


def fuser(p):
    K.shadow(p, 380)
    p.rect(296, 312, 184, 40, r=14, f="ink2")
    p.rect(236, 338, 328, 136, r=22, f="white")
    for x in (304, 480):
        p.circle(x, 406, 46, f="accL")
        p.circle(x, 406, 10, f="white")
    for x in (266, 534):
        p.circle(x, 366, 18, f="accL")
        p.circle(x, 366, 5, f="ink2")
    K.hlines(p, 340, 450, 120, 1, s="ink2")


def pickup_roller(p):
    K.shadow(p, 430)
    p.line(170, 420, 630, 420, sw=W2)
    for x in (290, 400, 510):
        p.circle(x, 420, 64, f="ink")
        p.circle(x, 420, 44, s="white", sw=W3)
        p.circle(x, 420, 22, f="white")


def ribbon_cartridge(p):
    K.shadow(p, 400)
    p.rect(556, 398, 110, 44, r=6, f="ink")
    p.rrect(226, 318, 346, 204, r=26, f="white")
    p.circle(330, 420, 60, f="accL")
    for ang in range(0, 360, 60):
        a = math.radians(ang)
        p.line(330 + 15 * math.cos(a), 420 + 15 * math.sin(a), 330 + 56 * math.cos(a), 420 + 56 * math.sin(a), s="ink2", sw=W3)
    p.circle(330, 420, 15, f="white")
    p.rect(430, 394, 110, 52, r=8, f="ink")
    K.hlines(p, 250, 348, 110, 1, s="ink2")


def paper_ream(p, w=310, ratio=1.414):
    h = round(w / ratio) + 26
    x, y = 400 - w / 2, 460 - h / 2
    K.shadow(p, w + 30)
    K.box3(p, x, y, w, h, d=44, dy=30, r=6)
    for i in range(1, 6):
        p.line(x + 2, y + h - 6 - i * 5, x + w - 2, y + h - 6 - i * 5, s="ink2", sw=2)
    p.rect(x + w * 0.1, y + h * 0.2, w * 0.44, h * 0.52, r=6, f="acc")
    K.hlines(p, x + w * 0.15, y + h * 0.42, w * 0.34, 2, gap=h * 0.16, s="white")


def colored_paper(p):
    K.shadow(p, 380)
    for i, c in enumerate(PASTELS):
        with p.at(400, 420, rot=-20 + i * 10):
            p.rect(-150, -212, 300, 424, r=4, f=c)


def photo_paper(p):
    K.shadow(p, 380)
    place(p, partial(paper_ream, w=270), 300, 530, width=330)
    with p.at(520, 290, rot=10):
        p.rect(-150, -120, 300, 240, r=6, f="white")
        p.rect(-134, -104, 268, 176, r=3, f="accL")
        p.poly([(-134, 72), (-50, -10), (10, 40), (70, -30), (134, 72)], close=True, f="acc")
        p.circle(84, -54, 20, f="acc")


def thermal_roll(p):
    K.shadow(p, 360)
    p.rect(336, 440, 128, 210, r=6, f="white")
    p.line(348, 624, 452, 624, s="ink2", sw=W3, dash="6 8")
    K.roll(p, 400, 330, 170, f="white", core="accXL")


def label_sheet(p):
    K.shadow(p, 0)
    with p.at(400, 400, rot=-5):
        p.rect(-180, -240, 360, 480, r=10, f="white")
        for row in range(5):
            for col in range(2):
                p.rect(-150 + col * 160, -200 + row * 86, 140, 66, r=6, f="accXL")
    with p.at(610, 590, rot=22):
        p.rect(-84, -38, 168, 76, r=8, f="acc")
        K.barcode(p, -64, -18, 100, 34, s="white")


def binding_coil(p):
    K.shadow(p, 380)
    K.sheet_stack(p, 226, 286, 350, 280, count=3, dy=10)
    for i in range(8):
        p.circle(226, 316 + i * 36, 18, f="white")
        p.circle(226, 316 + i * 36, 18)
    with p.at(650, 520, rot=-28):
        for i in range(8):
            p.ellipse(0, -105 + i * 30, 34, 15, f="accL")


def thermal_cover(p):
    K.shadow(p, 360)
    p.path(K.cover(320, 300, 160, 260), f="acc")
    K.hlines(p, 352, 392, 96, 3, gap=30, s="white")


def laminating_pouch(p):
    K.shadow(p, 0)
    with p.at(400, 400, rot=-8):
        p.rect(-200, -260, 400, 520, r=18, f="accXL")
        p.rect(-200, -260, 400, 56, r=(18, 18, 0, 0), f="accL")
        p.rect(-172, -186, 344, 418, r=6, f="white")
        K.hlines(p, -132, -120, 264, 5, gap=36)
        p.line(-180, -232, 180, -232, s="white", sw=W3)


def textured_cover(p):
    K.shadow(p, 370)
    K.sheet_stack(p, 250, 262, 300, 390, count=3, dy=11, f="accXL")
    K.dots(p, 278, 296, 12, 17, gap=21, r=2.2, f="acc")


def cleaning_liquid(p):
    K.shadow(p, 310)
    K.bottle(p, 320, 320, 150, 290, cap="dropper")
    p.rect(340, 400, 110, 120, r=12, f="accL")
    for x, y, r in ((330, 208, 12), (570, 330, 22), (604, 420, 13)):
        K.drop(p, x, y, r)


def invoice_paper(p):
    K.shadow(p, 400)
    for dy in (0, 20):
        p.poly([(236, 600 + dy), (300, 572 + dy), (364, 600 + dy), (428, 572 + dy), (492, 600 + dy), (556, 572 + dy)], sw=W2)
    p.rect(246, 210, 310, 366, r=6, f="white")
    p.rect(262, 228, 278, 36, f="acc")
    for y in (300, 334, 368, 402, 436, 470):
        p.line(264, y, 538, y, s="ink2", sw=3)
    for x in (350, 436, 494):
        p.line(x, 278, x, 500, s="ink2", sw=3)
    p.circle(500, 508, 40, s=RED, sw=W2)
    p.circle(500, 508, 12, f=RED)


def voucher_paper(p):
    K.shadow(p, 360)
    K.sheet_stack(p, 262, 236, 276, 396, count=3, dy=10)
    p.rect(276, 256, 248, 34, r=4, f="acc")
    for y in range(316, 617, 34):
        p.line(276, y, 524, y, s="ink2", sw=3)
    for x in (342, 400, 458):
        p.line(x, 300, x, 622, s="ink2", sw=3)


def voucher_cover(p):
    K.shadow(p, 360)
    p.rect(268, 224, 304, 410, r=12, f="acc")
    p.rect(298, 254, 244, 350, r=6, s="white", sw=W3)
    for y in (320, 400, 480):
        p.rect(276, y - 10, 18, 20, r=9, f="white")
    K.hlines(p, 356, 384, 128, 3, gap=30, s="white")


def bank_slip_paper(p):
    K.shadow(p, 380)
    p.rect(300, 430, 170, 200, r=4, f="white")
    K.hlines(p, 320, 480, 110, 4, gap=30)
    p.rect(230, 300, 200, 150, f="white")
    p.line(230, 300, 230, 450)
    p.ellipse(430, 375, 50, 75, f="white")
    p.ellipse(430, 375, 50, 75)
    p.ellipse(430, 375, 16, 24, f="ink2")


def binding_thread(p):
    K.shadow(p, 300)
    p.rect(296, 512, 208, 46, r=12, f="accL")
    p.rect(316, 356, 168, 164, f="acc")
    for x in range(330, 486, 16):
        p.line(x, 360, x, 556, s="white", sw=3)
    p.rect(296, 318, 208, 46, r=12, f="accL")
    p.curve([(484, 438), (556, 470), (586, 540), (610, 590)], s="acc", sw=W2)
    p.line(610, 590, 664, 656, sw=W2)
    p.line(622, 604, 640, 588, s="ink2", sw=W3)


def rivet_tubes(p):
    K.shadow(p, 360)
    for i, x in enumerate((316, 372, 428, 484)):
        top = 270 + (i % 2) * 22
        K.cylinder(p, x - 25, top, 50, 590 - top)
        p.ellipse(x, top, 12, 5, f="ink2")
    with p.at(620, 560, rot=64):
        K.cylinder(p, -25, -150, 50, 300)


def voucher_box(p):
    K.shadow(p, 400)
    K.box3(p, 214, 316, 372, 262, d=44, dy=30, r=8)
    p.rect(214, 316, 372, 40, r=(8, 8, 0, 0), f="acc")
    p.rect(302, 392, 120, 96, r=6, f="white")
    K.hlines(p, 318, 424, 88, 3, gap=22)
    p.rrect(474, 410, 62, 24, r=12, f="ink")


def bill_clip(p):
    K.shadow(p, 340)
    K.sheet_stack(p, 250, 290, 300, 330, count=5, dy=8)
    K.binder_clip(p, 400, 292, 170, folded=True)


def stamp_pad(p):
    K.shadow(p, 340)
    p.rect(566, 250, 44, 150, r=16, f="acc")
    p.ellipse(588, 400, 60, 24, f="acc")
    p.ellipse(588, 394, 60, 24, f="acc")
    p.rect(210, 410, 380, 80, f="white")
    p.ellipse(400, 490, 190, 58, f="white")
    p.line(210, 410, 210, 490)
    p.line(590, 410, 590, 490)
    p.ellipse(400, 410, 190, 58, f=RED)
    p.ellipse(400, 410, 156, 44, s="white", sw=W3)


def stamp_ink(p):
    K.shadow(p, 250)
    K.bottle(p, 320, 380, 150, 220)
    p.rect(340, 430, 110, 110, r=12, f=RED)
    K.drop(p, 560, 400, 26, f=RED)


def numbering_ribbon(p):
    K.shadow(p, 300)
    p.rect(376, 250, 48, 50, r=8, f="acc")
    p.rrect(250, 290, 300, 300, r=30, f="white")
    p.circle(400, 440, 96, f="ink")
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        p.line(400 + 32 * math.cos(a), 440 + 32 * math.sin(a), 400 + 88 * math.cos(a), 440 + 88 * math.sin(a), s="acc", sw=W2)
    p.circle(400, 440, 32, f="white")
    K.gear(p, 572, 316, 44, teeth=8)


def money_counter_parts(p):
    K.shadow(p, 340)
    p.ellipse(290, 430, 120, 170, f="accL")
    p.ellipse(290, 430, 66, 116, f="white")
    p.ellipse(290, 430, 120, 170)
    p.rrect(470, 384, 210, 54, r=27, f="accXL")
    for dx in (-62, -20, 20, 62):
        p.line(575 + dx, 376, 575 + dx * 1.25, 330, s="acc", sw=W2)


def check_ribbon(p):
    K.shadow(p, 340)
    p.rrect(236, 330, 328, 190, r=22, f="white")
    for x in (320, 480):
        p.circle(x, 425, 52, f="ink")
        p.circle(x, 425, 14, f="white")
    p.line(372, 400, 428, 400, s="ink", sw=W2)
