"""04 外设与配件: keyboards, mice, headsets, storage gadgets, docks and stands."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def keyboard_mouse_set(p):
    K.shadow(p, 0)
    K.keyboard(p, 140, 300, 430, 200, cols=13)
    K.mouse(p, 648, 430, 116, 170)
    p.rect(166, 548, 76, 36, r=8, f="acc")
    p.rect(148, 556, 20, 20, r=3, f="ink2")
    K.wifi(p, 204, 536, count=2, r0=12, step=11)


def keyboard_mech(p):
    K.shadow(p, 500)
    K.keyboard(p, 150, 300, 500, 240, accent={(0, 0), (2, 1), (3, 2), (4, 1), (5, 1)})
    p.curve([(650, 420), (690, 440), (676, 540), (600, 570)])


def mousepad(p, large=True):
    K.shadow(p, 0)
    p.poly([(190, 330), (610, 330), (560, 590), (140, 590)], close=True, r=30, f="accL")
    p.poly([(214, 352), (586, 352), (542, 568), (170, 568)], close=True, r=22, s="ink2", sw=W3, dash="10 10")
    K.mouse(p, 400, 386, 130, 160)
    if large:
        p.rect(510, 440, 60, 90, r=8, s="ink2", sw=W3)        # stitched logo patch
        p.line(524, 470, 556, 470, s="ink2", sw=W3)
        p.line(524, 488, 548, 488, s="ink2", sw=W3)


def webcam(p):
    K.shadow(p, 0)
    p.rect(246, 330, 308, 250, r=16, f="white")
    p.rect(260, 344, 280, 222, r=8, f="accL")
    p.rect(376, 334, 48, 20, r=4, f="ink2")
    p.rect(336, 266, 128, 72, r=32, f="acc")
    p.circle(400, 302, 25, f="white")
    p.circle(400, 302, 10, f="ink")
    K.led(p, 444, 282, r=4, f="white")


def speakerphone(p):
    K.shadow(p, 280)
    p.curve([(400, 584), (400, 640), (520, 656)])
    p.poly([(400, 254), (628, 420), (400, 586), (172, 420)], close=True, r=56, f="white")
    p.circle(400, 420, 64, f="accL")
    K.dots(p, 376, 396, 5, 5, gap=12, r=3, f="acc")
    for x1, y1, x2, y2 in ((400, 286, 400, 318), (562, 420, 530, 420), (270, 420, 238, 420), (400, 522, 400, 554)):
        p.line(x1, y1, x2, y2, s="ink2", sw=W3)


def headset(p):
    K.shadow(p, 0)
    p.arc(400, 420, 180, a0=180, a1=360, sw=18)
    p.arc(400, 420, 152, a0=192, a1=348, s="ink2", sw=W3)
    for x in (190, 520):
        p.rrect(x, 350, 90, 160, r=40, f="white")
        p.rect(x + 16, 372, 58, 116, r=24, f="accL")
    p.curve([(562, 508), (594, 600), (478, 632)], sw=W2)
    p.circle(462, 634, 16, f="acc")


def usb_drive(p, swivel=False):
    K.shadow(p, 300)
    with p.at(400, 410, rot=-18):
        p.rect(-176, -40, 112, 80, r=8, f="ink2")
        for y in (-19, 0, 19):
            p.rect(-164, y - 3, 74, 6, r=2, f="white")
        if swivel:
            p.rect(-70, -54, 250, 108, r=26, f="acc")
            p.rect(60, -54, 120, 108, r=26, f="white")
            p.rect(-16, -16, 60, 32, r=8, f="white")
        else:
            p.rect(-64, -54, 244, 108, r=26, f="acc")
            p.rect(-14, -16, 60, 32, r=8, f="white")
            p.circle(150, 0, 13, f="white")


def portable_hdd(p):
    K.shadow(p, 340)
    p.curve([(612, 430), (676, 474), (656, 590), (592, 606)])
    p.rrect(560, 590, 74, 36, r=10, f="ink2")
    K.box3(p, 226, 330, 340, 200, d=40, dy=28, r=22)
    K.hlines(p, 258, 432, 130, 2, gap=18)
    K.led(p, 524, 366, r=6)


def portable_ssd(p):
    K.shadow(p, 270)
    p.curve([(530, 470), (606, 520), (668, 468), (646, 376)])
    p.rrect(250, 300, 300, 240, r=54, f="acc")
    p.rect(286, 336, 228, 168, r=30, s="white", sw=W3)
    p.poly(
        [(412, 372), (380, 440), (404, 440), (390, 494), (432, 420), (406, 420), (422, 372)],
        close=True, f="white",
    )


def dock(p):
    K.shadow(p, 390)
    p.poly([(300, 214), (700, 214), (660, 270), (260, 270)], close=True, f="accL")
    p.line(480, 270, 480, 330, sw=W2)
    p.rect(170, 330, 520, 120, r=24, f="white")
    K.led(p, 198, 356)
    K.rj45_port(p, 400, 370, 70, 34)
    p.rect(484, 374, 50, 24, r=6, f="ink2")
    for x in (548, 584):
        p.rect(x, 372, 26, 28, r=5, s="ink2", sw=W3)
    p.rect(620, 375, 42, 22, r=11, f="acc")
    p.line(198, 414, 380, 414, s="ink2", sw=W3)


def kvm_switch(p):
    K.shadow(p, 330)
    p.curve([(214, 420), (150, 420), (130, 330)])
    p.curve([(586, 420), (650, 420), (670, 330)])
    p.rect(210, 360, 380, 150, r=22, f="white")
    for i, x in enumerate((250, 310, 370, 430)):
        p.rect(x, 388, 48, 44, r=8, f="acc" if i == 0 else "accXL")
        p.circle(x + 24, 410, 6, f="white" if i == 0 else "ink2")
        K.led(p, x + 24, 470, r=5)
    p.circle(552, 410, 12, f="accL")


def power_strip(p):
    K.shadow(p, 0)
    p.curve([(670, 410), (724, 410), (724, 524)])
    p.rrect(130, 340, 540, 140, r=40, f="white")
    for x in (236, 356, 476):
        p.rrect(x - 44, 366, 88, 88, r=18, f="accXL")
        for dx in (-14, 14):
            p.rect(x + dx - 3, 388, 6, 20, r=3, f="ink2")
        p.circle(x, 434, 5, f="ink2")
    p.rrect(150, 386, 44, 48, r=10, f="acc")
    K.plug(p, 690, 530, rot=-30)


def monitor_arm(p):
    K.shadow(p, 0)
    p.line(130, 600, 690, 600)
    p.rect(328, 580, 64, 46, r=8, f="ink")
    p.rect(348, 380, 28, 202, r=8, f="white")
    p.line(362, 400, 520, 330, sw=22)
    p.circle(362, 400, 16, f="acc")
    p.circle(520, 330, 16, f="acc")
    p.rect(532, 236, 36, 190, r=10, f="white")
    p.line(576, 252, 576, 412, s="acc", sw=8)


def laptop_stand(p):
    K.shadow(p, 360)
    p.rect(230, 538, 340, 16, r=8, f="ink")
    for x in (270, 504):
        p.rect(x, 554, 26, 42, r=4, f="ink2")
    p.poly([(198, 470), (602, 470), (622, 530), (178, 530)], close=True, f="white")
    p.rect(240, 486, 320, 24, r=7, s="ink2", sw=W3)
    p.rect(226, 258, 348, 212, r=14, f="white")
    p.rect(238, 270, 324, 188, r=8, f="accL")


def cleaning_kit(p):
    K.shadow(p, 440)
    K.bottle(p, 196, 330, 130, 280, cap="spray")
    p.rect(214, 400, 94, 110, r=10, f="accL")
    p.poly([(430, 566), (640, 546), (660, 612), (446, 632)], close=True, r=14, f="accL")
    with p.at(560, 470, rot=-24):
        p.rect(-22, -130, 44, 150, r=12, f="acc")
        for x in range(-16, 17, 8):
            p.line(x, 20, x, 100, sw=4)


def hdd_dock(p):
    K.shadow(p, 350)
    p.rect(244, 286, 126, 210, r=8, f="accXL")
    p.circle(307, 391, 32, s="ink2", sw=W3)
    p.rect(410, 286, 126, 210, r=8, f="accXL")
    p.rect(204, 464, 392, 132, r=20, f="white")
    K.led(p, 244, 562)
    K.led(p, 556, 562)
    p.circle(400, 560, 12, f="acc")
