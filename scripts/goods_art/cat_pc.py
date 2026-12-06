"""02 电脑与终端: desktops, laptops, displays, servers."""
from __future__ import annotations

from . import parts as K
from .pen import W3


def desktop_pc(p, glass=False):
    K.shadow(p, 470)
    p.rect(214, 250, 150, 360, r=16, f="white")              # tower
    p.circle(289, 286, 11, f="acc")
    p.rect(236, 316, 106, 20, r=5, s="ink2")
    p.rect(238, 352, 26, 12, r=3, s="ink2", sw=W3)
    p.rect(272, 352, 26, 12, r=3, s="ink2", sw=W3)
    if glass:
        p.rect(232, 392, 114, 200, r=10, f="accL")
        for y in (444, 536):
            p.circle(289, y, 34, f="white")
            p.circle(289, y, 8, f="ink2")
    else:
        K.slots(p, 238, 404, 102, 9, gap=20)
    p.rect(396, 322, 228, 154, r=14, f="white")             # monitor
    p.rect(408, 334, 204, 130, r=6, f="accL")
    K.hlines(p, 428, 372, 110, 3, gap=26, s="white")
    p.circle(560, 422, 16, f="acc")
    p.rect(498, 476, 24, 46, f="white")
    p.rect(448, 522, 124, 12, r=6, f="white")
    p.rect(404, 572, 212, 38, r=9, f="white")               # keyboard
    K.keys(p, 416, 582, 14, 2, 10, 8, gap=4)


def aio_pc(p):
    K.shadow(p, 460)
    p.rect(186, 246, 428, 280, r=22, f="white")
    p.rect(202, 262, 396, 222, r=10, f="accL")
    K.hlines(p, 236, 316, 190, 4, gap=34, s="white")
    p.circle(540, 344, 40, f="white")
    p.circle(540, 344, 12, f="acc")
    p.rect(394, 251, 12, 7, r=3, f="ink2")                  # camera
    p.circle(400, 509, 6, f="acc")                          # logo on the chin
    p.poly([(376, 526), (424, 526), (444, 566), (356, 566)], close=True, f="white")
    p.rect(296, 566, 208, 14, r=7, f="white")
    p.rect(250, 600, 300, 34, r=10, f="white")              # keyboard
    K.keys(p, 264, 609, 22, 2, 10, 7, gap=3)


def mini_pc(p):
    K.shadow(p, 320)
    p.rect(258, 346, 284, 196, r=26, f="white")
    p.rect(258, 346, 284, 36, r=(26, 26, 0, 0), f="accL")
    p.circle(510, 384, 10, f="acc")
    p.rect(284, 478, 30, 14, r=3, s="ink2", sw=W3)
    p.rect(326, 478, 30, 14, r=3, s="ink2", sw=W3)
    p.circle(392, 485, 7, s="ink2", sw=W3)
    p.line(440, 485, 516, 485, s="ink2", sw=W3)
    p.rect(330, 542, 140, 14, r=7, f="ink2")
    p.curve([(542, 520), (606, 536), (596, 600), (520, 608)])


def workstation_tower(p):
    K.shadow(p, 310)
    p.rect(270, 190, 260, 422, r=20, f="white")
    p.rect(286, 216, 20, 370, r=10, f="accL")               # grab handles
    p.rect(494, 216, 20, 370, r=10, f="accL")
    for y in (222, 260):
        p.rect(320, y, 160, 28, r=6, s="ink2")
    K.slots(p, 320, 314, 160, 11, gap=17)
    p.circle(400, 544, 14, f="acc")
    p.rect(330, 570, 28, 10, r=3, s="ink2", sw=W3)
    p.rect(370, 570, 28, 10, r=3, s="ink2", sw=W3)


def laptop(p, build="standard"):
    K.shadow(p, 470)
    thick = {"thin": 34, "standard": 48, "rugged": 76}[build]
    top = 496
    p.rect(214, 250 - thick // 4, 372, 246 + thick // 4, r=16, f="white")   # lid
    p.rect(228, 264 - thick // 4, 344, 218 + thick // 4, r=8, f="accL")
    K.hlines(p, 258, 330 - thick // 4, 170, 3, gap=30, s="white")
    p.circle(516, 392, 34, f="white")
    p.circle(516, 392, 10, f="acc")
    p.poly([(196, top), (604, top), (626, top + thick), (174, top + thick)], close=True, f="white")
    p.rect(262, top + thick * 0.24, 276, thick * 0.5, r=6, s="ink2", sw=W3)  # keyboard well
    if build == "rugged":
        for x in (160, 606):
            p.rect(x, top - 8, 34, thick + 16, r=12, f="ink")                 # bumpers
    p.rect(384, 244 - thick // 4, 32, 10, r=5, f="ink2")                      # camera notch


def monitor(p, w=320, show="doc"):
    h = round(w * 0.58)
    top, left = 610 - 62 - h, 400 - w / 2
    K.shadow(p, 200)
    p.rect(left, top, w, h, r=14, f="white")
    p.rect(left + 12, top + 12, w - 24, h - 24, r=6, f="accL")
    if show == "doc":
        K.hlines(p, left + 40, top + 50, w * 0.5, 4, gap=28, s="white")
    elif show == "chart":
        base = top + h - 36
        for i, bar in enumerate((40, 66, 28, 80, 52)):
            p.rect(left + 40 + i * (w - 80) / 5.2, base - bar, (w - 80) / 8.5, bar, r=4, f="white")
    else:
        for dx, dy, color in ((-26, -8, K.CMY[0]), (26, -8, K.CMY[1]), (0, 14, K.CMY[2])):
            p.circle(400 + dx, top + h / 2 + dy, 34, f=color)
    p.rect(386, top + h, 28, 50, f="white")
    p.rect(330, top + h + 50, 140, 12, r=6, f="white")


def server_tower(p):
    K.shadow(p, 310)
    p.rect(272, 196, 256, 416, r=18, f="white")
    for y in (220, 266, 312):
        p.rect(294, y, 212, 34, r=6, f="accXL")             # hot-swap bays
        p.rect(478, y + 13, 16, 8, r=4, f="acc")
        K.led(p, 306, y + 17, r=4)
    p.circle(400, 398, 20, f="accL")
    p.circle(400, 398, 8, f="acc")
    K.slots(p, 300, 444, 200, 8, gap=17)
    p.rect(318, 574, 28, 12, r=3, s="ink2", sw=W3)
    p.rect(356, 574, 28, 12, r=3, s="ink2", sw=W3)


def server_rack(p):
    K.shadow(p, 470)
    for x in (152, 628):
        p.rect(x, 342, 20, 156, r=4, f="accL")              # rack ears
    p.rect(170, 332, 460, 176, r=14, f="white")
    for i in range(4):
        x = 194 + i * 92
        p.rect(x, 354, 80, 132, r=8, f="accXL")             # drive caddies
        p.rect(x + 30, 366, 20, 9, r=4, f="ink2")
        K.led(p, x + 66, 470, r=4)
    p.circle(590, 372, 9, f="acc")
    K.slots(p, 574, 396, 32, 6, gap=12)


def nas(p):
    K.shadow(p, 320)
    p.rect(244, 300, 312, 312, r=20, f="white")
    for i in range(4):
        x = 266 + i * 68
        p.rect(x, 322, 56, 268, r=8, f="accXL")             # vertical drive bays
        p.rect(x + 14, 338, 28, 10, r=5, f="ink2")
        K.led(p, x + 42, 566, r=4)


def thin_client(p):
    K.shadow(p, 400)
    p.rect(402, 300, 190, 122, r=12, f="white")             # monitor
    p.rect(412, 310, 170, 102, r=6, f="accL")
    K.hlines(p, 434, 340, 80, 3, gap=24, s="white")
    p.rect(485, 422, 24, 40, f="white")
    p.rect(444, 462, 106, 12, r=6, f="white")
    p.rect(250, 446, 24, 116, f="white")                    # stand post
    p.rect(180, 560, 164, 12, r=6, f="white")
    p.rect(196, 330, 190, 112, r=18, f="white")             # the thin client itself
    p.circle(236, 358, 8, f="acc")
    K.slots(p, 222, 386, 138, 3, gap=12)
    p.rect(222, 418, 30, 12, r=3, s="ink2", sw=W3)
    p.rect(262, 418, 30, 12, r=3, s="ink2", sw=W3)
    p.curve([(386, 386), (430, 330), (470, 296)])
