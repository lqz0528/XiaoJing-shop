"""06 会议与显示: projectors, displays, conference gear and whiteboards."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def projector(p, laser=False):
    K.shadow(p, 370)
    p.rect(686, 214, 20, 372, r=10, f="white")
    p.poly([(520, 404), (686, 236), (686, 566)], close=True, f="acc", op=0.22 if laser else 0.14)
    p.line(520, 404, 686, 236, s="ink2", sw=W3, dash="6 12")
    p.line(520, 404, 686, 566, s="ink2", sw=W3, dash="6 12")
    if laser:
        p.line(534, 404, 680, 404, s="acc", sw=W2)
        p.line(528, 372, 672, 318, s="acc", sw=W2)
        p.line(528, 436, 672, 490, s="acc", sw=W2)
    p.rect(236, 336, 292, 136, r=24, f="white")
    p.circle(490, 404, 38, f="accL")
    p.circle(490, 404, 20, f="ink")
    K.slots(p, 266, 364, 120, 4, gap=17)
    K.buttons(p, 286, 440, 3, r=7, gap=26)
    for x in (216, 508):
        p.rect(x, 472, 44, 12, r=6, f="ink")


def projection_screen(p):
    K.shadow(p, 280)
    p.line(400, 526, 400, 584, sw=W2)
    p.line(400, 566, 316, 610, sw=W2)
    p.line(400, 566, 484, 610, sw=W2)
    p.rect(178, 196, 444, 36, r=17, f="white")
    p.rect(194, 226, 412, 304, r=6, f="ink")
    p.rect(212, 244, 376, 268, r=4, f="white")
    p.poly([(268, 446), (330, 366), (384, 410), (466, 312)], s="acc", sw=W2)
    for x, y in ((268, 446), (330, 366), (384, 410), (466, 312)):
        p.circle(x, y, 7, f="acc")
    K.hlines(p, 240, 284, 150, 2, gap=22)


def flat_panel(p, w=470):
    h = round(w * 0.58)
    top, left = 520 - h, 400 - w / 2
    K.shadow(p, w * 0.95)
    p.rect(384, 520, 32, 72, r=8, f="white")
    p.rrect(226, 586, 348, 20, r=10, f="white")
    K.casters(p, 258, 542, 616, r=12)
    p.rrect(330, top - 20, 140, 28, r=13, f="ink2")
    p.rect(left, top, w, h, r=18, f="white")
    p.rect(left + 12, top + 30, w - 24, h - 44, r=6, f="accL")
    K.hlines(p, left + 52, top + 110, w * 0.3, 3, gap=32, s="white")
    right, base = left + w * 0.56, top + h - 74
    p.poly([(right, base), (right + w * 0.1, base - 54), (right + w * 0.2, base - 24), (right + w * 0.34, base - 104)], s="acc", sw=W2)
    p.line(right, base + 12, right + w * 0.36, base + 12, sw=W2)


def tv(p):
    K.shadow(p, 420)
    p.poly([(248, 518), (206, 572), (224, 572), (266, 518)], close=True, f="white")
    p.poly([(552, 518), (594, 572), (576, 572), (534, 518)], close=True, f="white")
    p.rect(146, 228, 508, 292, r=16, f="white")
    p.rect(158, 240, 484, 268, r=6, f="accL")
    p.circle(400, 374, 48, f="white")
    p.poly([(386, 350), (426, 374), (386, 398)], close=True, f="acc")


def led_wall(p):
    K.shadow(p, 0)
    p.rect(162, 212, 484, 364, r=10, f="white")
    lit = {(0, 0): "accL", (1, 1): "acc", (2, 1): "accL", (3, 2): "accXL", (1, 0): "accXL", (2, 2): "accXL"}
    for row in range(3):
        for col in range(4):
            x, y = 172 + col * 117, 222 + row * 117
            p.rect(x, y, 108, 108, r=4, f=lit.get((col, row), "ink"), op=None if (col, row) in lit else 0.10)
    for row in range(6):
        for col in range(6):
            p.circle(299 + col * 18, 349 + row * 18, 4, f="white")
    K.dots(p, 184, 234, 9, 9, gap=12, r=1.8, f="ink2")


def audio_system(p):
    K.shadow(p, 410)
    p.curve([(300, 322), (300, 384), (356, 404)], s="ink2", sw=W3, dash="6 10")
    p.curve([(540, 300), (540, 384), (480, 404)], s="ink2", sw=W3, dash="6 10")
    p.circle(300, 236, 88, f="white")
    K.dots(p, 264, 200, 8, 8, gap=17, r=3.2)
    p.circle(300, 236, 13, f="acc")
    K.box3(p, 474, 176, 142, 116, d=24, dy=18, r=10)
    p.circle(545, 234, 30, f="accL")
    p.circle(545, 202, 9, f="accL")
    p.rect(188, 420, 424, 150, r=16, f="white")
    for x in (238, 300):
        p.circle(x, 495, 24, f="accL")
        p.line(x, 495, x + 15, 481, sw=W2)
    for i in range(5):
        p.rect(360 + i * 22, 468, 12, 42, r=3, s="ink2", sw=3)
    K.led(p, 584, 446)


def vc_terminal(p):
    K.shadow(p, 430)
    p.rect(298, 580, 204, 20, r=10, f="white")
    p.rect(148, 300, 504, 282, r=16, f="white")
    p.rect(160, 312, 480, 258, r=6, f="accL")
    for x in (188, 338, 488):
        p.rect(x, 338, 104, 88, r=8, f="white")
        p.circle(x + 52, 372, 17, f="accL")
    K.hlines(p, 190, 474, 400, 2, gap=24, s="white")
    p.rrect(228, 244, 344, 58, r=28, f="ink")
    p.circle(400, 273, 19, f="white")
    p.circle(400, 273, 9, f="acc")
    for x in (268, 298, 328, 472, 502, 532):
        p.circle(x, 273, 3, f="white")


def eink_nameplate(p):
    K.shadow(p, 440)
    p.poly([(176, 560), (400, 470), (400, 266), (176, 356)], close=True, f="white")
    p.poly([(400, 470), (624, 560), (624, 356), (400, 266)], close=True, f="accL")
    slope = 90 / 224                                  # the e-ink face is a parallelogram: follow its top edge
    for dy in (34, 62):
        p.line(224, 356 - slope * 48 + dy, 352, 356 - slope * 176 + dy, s="ink2", sw=W3)
    p.line(240, 356 - slope * 64 + 96, 330, 356 - slope * 154 + 96, s="ink2", sw=W3)
    p.rect(300, 536, 200, 14, r=7, f="ink2")


def presenter_pen(p):
    K.shadow(p, 0)
    with p.at(340, 590, rot=8):
        p.rect(-70, -15, 140, 30, r=8, f="ink2")
        p.rect(-70, -8, 30, 16, f="white")
    with p.at(400, 430, rot=-30):
        p.rrect(-120, -30, 240, 60, r=28, f="white")
        p.rect(-120, -30, 74, 60, r=(28, 0, 0, 28), f="acc")
        p.circle(34, -11, 8, f="acc")
        p.circle(74, 0, 8, f="acc")
        p.circle(34, 12, 8, f="ink2")
    p.line(506, 366, 650, 284, s="#E5484D", sw=W2)
    p.circle(656, 281, 8, f="#E5484D")


def whiteboard(p, mobile=True):
    K.shadow(p, 440)
    if mobile:
        for x in (268, 532):
            p.rect(x - 8, 476, 16, 128, r=6, f="ink2")
        for x in (196, 464):
            p.rect(x, 598, 140, 16, r=8, f="ink2")
        K.casters(p, 214, 586, 620, r=12)
    p.rect(156, 186, 488, 296, r=14, f="white")
    p.rect(170, 200, 460, 268, r=6, f="accXL")
    p.rect(300, 478, 200, 12, r=6, f="ink2")
    p.rect(330, 466, 58, 12, r=6, f="acc")
    p.rect(404, 466, 58, 12, r=6, f="ink2")
    K.hlines(p, 206, 254, 170, 3, gap=32)
    p.poly([(430, 430), (494, 356), (548, 394), (604, 294)], s="acc", sw=W2)
    for x, y in ((430, 430), (494, 356), (548, 394), (604, 294)):
        p.circle(x, y, 7, f="acc")
