"""01 文印设备: printers, scanners, binders, cutters."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def laser_printer(p):
    K.shadow(p, 330)
    with p.at(400, 338, rot=-7):
        K.sheet(p, -108, -52, 216, 104, text=2)
    p.rect(250, 372, 300, 188, r=26, f="white")
    p.line(284, 398, 516, 398, s="ink2", sw=W3)
    K.led(p, 472, 428, r=6)
    p.circle(508, 428, 12, f="acc")
    p.rect(274, 486, 252, 46, r=10, s="ink2")
    p.rect(386, 504, 28, 9, r=4, f="ink2")
    p.rect(280, 560, 46, 12, r=6, f="ink")
    p.rect(474, 560, 46, 12, r=6, f="ink")


def mfp(p, color=False):
    K.shadow(p, 340)
    K.sheet(p, 300, 246, 200, 22, r=4, s="ink2")
    p.rect(262, 264, 276, 42, r=14, f="white")
    p.rect(250, 340, 300, 220, r=24, f="white")
    p.rect(284, 372, 232, 56, r=12, f="ink", op=0.10)
    K.sheet(p, 298, 384, 204, 34, r=5)
    p.rect(478, 446, 46, 42, r=8, f="accL")
    if color:
        K.cmy_dots(p, 392, 467)
    else:
        K.buttons(p, 392, 467, 3)
    p.rect(274, 506, 252, 40, r=10, s="ink2")
    p.rect(386, 522, 28, 8, r=4, f="ink2")
    p.rect(282, 560, 44, 12, r=6, f="ink")
    p.rect(474, 560, 44, 12, r=6, f="ink")


def copier_floor(p, color=False):
    K.shadow(p, 330)
    K.sheet(p, 300, 196, 160, 22, r=4, s="ink2")
    p.rect(262, 212, 276, 66, r=16, f="white")
    p.rect(282, 266, 236, 338, r=18, f="white")
    p.rect(300, 328, 200, 62, r=12, f="ink", op=0.10)
    p.rect(314, 356, 172, 26, r=4, f="white")
    p.rect(518, 306, 78, 48, r=12, f="white")
    p.rect(530, 316, 34, 28, r=5, f="accL")
    K.led(p, 580, 322, r=5)
    K.led(p, 580, 338, r=5, f="ink2")
    if color:
        K.cmy_dots(p, 538, 350, r=5, gap=18)
    for y in (410, 470, 530):
        p.rect(296, y, 208, 50, r=8, s="ink2")
        p.rect(390, y + 21, 20, 8, r=4, f="ink2")
    K.casters(p, 316, 484, 614, r=9)


def printer_dotmatrix(p):
    K.shadow(p, 380)
    p.poly([(250, 392), (272, 320), (528, 320), (550, 392)], close=True, f="accL")
    K.sheet(p, 300, 214, 200, 180, r=4)
    for x in (314, 486):
        p.line(x, 222, x, 384, s="ink2", sw=W3, dash="4 10")
        for yy in range(236, 384, 28):
            p.circle(x, yy, 4, f="ink2")
    p.rect(222, 392, 356, 168, r=22, f="white")
    p.circle(258, 428, 14, f="white")
    p.circle(542, 428, 14, f="white")
    K.slots(p, 300, 470, 200, 1, h=8)
    p.rect(250, 508, 300, 30, r=10, s="ink2")
    p.circle(540, 523, 11, f="ink2")
    p.rect(244, 560, 40, 12, r=6, f="ink")
    p.rect(516, 560, 40, 12, r=6, f="ink")


def printer_portable(p):
    K.shadow(p, 310)
    p.rrect(326, 352, 148, 50, r=(24, 24, 0, 0))
    with p.at(400, 352, rot=-9):
        K.sheet(p, -104, -62, 208, 100, r=6, text=2)
    p.rect(268, 398, 264, 162, r=28, f="white")
    p.rect(292, 476, 216, 50, r=14, f="acc")
    p.circle(486, 501, 10, f="white")
    K.led(p, 312, 430)
    K.wifi(p, 566, 346, count=2, r0=14, step=13, rot=40)


def label_printer(p):
    K.shadow(p, 320)
    p.rect(330, 284, 140, 46, r=6, f="acc")
    p.rect(346, 292, 44, 22, r=4, f="white")
    p.rect(410, 292, 44, 22, r=4, f="white")
    p.rect(276, 322, 248, 70, r=24, f="white")
    p.rect(262, 372, 276, 190, r=26, f="white")
    p.circle(400, 468, 22, f="accL")
    p.line(400, 456, 400, 480, sw=W2)
    K.buttons(p, 326, 406, 2, r=8, gap=28)
    K.led(p, 498, 406)


def label_printer_pro(p):
    K.shadow(p, 360)
    p.rect(268, 548, 264, 56, r=6, f="white")
    K.barcode(p, 330, 580, 140, 16)
    p.rect(236, 300, 328, 270, r=22, f="white")
    p.rect(262, 552, 276, 14, r=7, f="ink", op=0.22)
    p.rect(262, 326, 286, 118, r=14, s="ink2")
    p.circle(405, 385, 44, f="accL")
    p.circle(405, 385, 14, f="white")
    p.rect(262, 470, 96, 56, r=8, f="accL")
    K.hlines(p, 276, 490, 68, 2, gap=16, s="white")
    K.buttons(p, 392, 498, 3, r=10, gap=36)
    K.led(p, 522, 498)


def plotter(p):
    K.shadow(p, 470)
    p.rect(192, 470, 34, 146, r=10, f="white")
    p.rect(574, 470, 34, 146, r=10, f="white")
    p.rect(226, 546, 348, 14, r=7, f="ink2")
    p.poly([(250, 470), (550, 470), (538, 598), (262, 598)], close=True, f="white")
    p.poly([(292, 500), (420, 500), (396, 556), (268, 556)], close=True, f="accL")
    p.line(308, 516, 404, 516, s="white", sw=W3)
    p.line(298, 536, 386, 536, s="white", sw=W3)
    p.rect(204, 318, 392, 30, r=15, f="white")
    p.circle(224, 333, 8, f="ink2")
    p.circle(576, 333, 8, f="ink2")
    p.rect(164, 348, 472, 124, r=20, f="white")
    p.line(182, 394, 548, 394, s="ink2", sw=W3)
    p.rect(560, 366, 52, 40, r=8, f="accL")
    K.hlines(p, 570, 380, 32, 2, gap=12, s="white")


def fax(p):
    K.shadow(p, 400)
    p.rect(344, 548, 176, 12, r=6, f="ink", op=0.22)
    K.sheet(p, 356, 566, 152, 38, r=4, text=1)
    p.rrect(232, 232, 104, 212, r=44, f="white")
    p.rrect(224, 236, 120, 66, r=30, f="white")
    p.rrect(224, 374, 120, 66, r=30, f="white")
    p.rect(222, 376, 360, 190, r=22, f="white")
    p.rect(398, 392, 162, 40, r=8, f="accL")
    K.hlines(p, 412, 414, 100, 1, s="white")
    K.keys(p, 404, 446, 3, 3, 36, 30, gap=10)


def scanner_sheetfed(p):
    K.shadow(p, 360)
    with p.at(400, 392, rot=-16):
        K.sheet(p, -108, -44, 192, 68, r=6, s="ink2")
        K.sheet(p, -96, -30, 192, 68, r=6)
    p.poly([(266, 560), (250, 606), (550, 606), (534, 560)], close=True, f="accL")
    K.sheet(p, 312, 548, 176, 46, r=4, text=2)
    p.rect(244, 416, 312, 146, r=22, f="white")
    p.rect(268, 434, 264, 12, r=6, f="ink", op=0.22)
    K.led(p, 292, 502)
    K.buttons(p, 480, 502, 3, r=9, gap=30)


def scanner_flatbed(p):
    K.shadow(p, 440)
    p.poly([(236, 432), (564, 432), (586, 314), (258, 314)], close=True, f="accL")
    p.poly([(262, 418), (540, 418), (556, 332), (278, 332)], close=True, f="white", s="ink2", sw=W3)
    p.poly([(236, 432), (564, 432), (504, 544), (176, 544)], close=True, f="white")
    p.poly([(564, 432), (504, 544), (504, 582), (564, 470)], close=True, f="accXL")
    p.rect(176, 544, 328, 38, r=(0, 0, 12, 12), f="accL")
    p.poly([(268, 448), (530, 448), (488, 526), (226, 526)], close=True, f="white", s="ink2", sw=W3)
    for y, end in ((470, 518), (490, 507)):
        p.line(268 - 42 * (y - 448) / 78, y, end, y, s="ink2", sw=W3)
    p.line(234, 510, 380, 510, s="ink2", sw=W3)
    K.buttons(p, 440, 563, 3, r=7, gap=22)


def doc_camera(p):
    K.shadow(p, 430)
    p.rect(386, 226, 40, 276, r=14, f="white")
    p.rect(300, 226, 104, 40, r=14, f="white")
    p.poly([(306, 266), (362, 266), (354, 304), (314, 304)], close=True, f="acc")
    p.circle(334, 288, 7, f="white")
    p.poly([(334, 306), (268, 510), (470, 510)], close=True, f="acc", op=0.12)
    p.line(334, 306, 268, 510, s="ink2", sw=W3, dash="6 12")
    p.line(334, 306, 470, 510, s="ink2", sw=W3, dash="6 12")
    p.poly([(238, 500), (562, 500), (502, 592), (178, 592)], close=True, f="white")
    p.rect(178, 592, 324, 26, r=(0, 0, 12, 12), f="accL")
    p.poly([(262, 512), (522, 512), (478, 578), (218, 578)], close=True, f="white", s="ink2", sw=W3)
    p.line(254, 534, 500, 534, s="ink2", sw=W3)
    p.line(244, 554, 490, 554, s="ink2", sw=W3)
    p.line(236, 570, 360, 570, s="ink2", sw=W3)


def shredder(p):
    K.shadow(p, 320)
    with p.at(400, 336, rot=-8):
        K.sheet(p, -92, -104, 184, 112, r=5, text=2)
    p.rect(272, 430, 256, 180, r=22, f="white")
    p.rect(296, 458, 208, 126, r=14, f="ink", op=0.08)
    for i, x in enumerate(range(318, 492, 22)):
        p.line(x, 574, x, (556, 520, 540, 500, 560, 528)[i % 6], s="acc", sw=6)
    p.rect(250, 348, 300, 92, r=20, f="white")
    p.rect(300, 372, 200, 12, r=6, f="ink", op=0.3)
    K.led(p, 468, 416)
    K.buttons(p, 500, 416, 2, r=8, gap=24)


def binder_thermal(p):
    K.shadow(p, 350)
    p.rect(266, 414, 268, 40, r=12, f="white")
    p.path(K.cover(346, 336, 108, 90), f="acc")
    p.rect(346, 336, 48, 90, r=3, s="ink2", sw=W3)
    p.rect(406, 336, 48, 90, r=3, s="ink2", sw=W3)
    K.vlines(p, 358, 340, 82, 3, gap=12)
    K.vlines(p, 418, 340, 82, 3, gap=12)
    p.rect(236, 452, 328, 152, r=22, f="white")
    p.rect(264, 478, 84, 46, r=8, f="accL")
    K.hlines(p, 278, 494, 56, 3, gap=14, s="white")
    K.buttons(p, 386, 501, 3, r=10, gap=36)
    K.led(p, 528, 501)


def binder_rivet(p):
    K.shadow(p, 400)
    p.rect(214, 548, 372, 58, r=16, f="white")
    K.sheet(p, 286, 512, 228, 38, r=4, text=1)
    p.rect(468, 236, 54, 316, r=14, f="white")
    p.rect(470, 196, 50, 40, r=6, f="acc")
    p.rect(330, 236, 192, 96, r=18, f="white")
    p.rect(386, 332, 26, 182, r=6, f="accL")
    p.line(352, 246, 262, 160, sw=16)
    p.circle(256, 154, 18, f="acc")


def laminator(p):
    K.shadow(p, 420)
    for x in (150, 460):
        p.rect(x, 380, 190, 60, r=8, f="accL")
        p.rect(x + 26, 390, 138, 40, r=4, f="white", s="ink2", sw=W3)
    p.rect(222, 424, 356, 126, r=30, f="white")
    p.line(240, 436, 560, 436, s="ink2", sw=W3)
    for x in (300, 440):
        for y in (476, 518):
            p.circle(x, y, 19, f="accL")
    p.circle(522, 497, 14, f="acc")
    p.line(522, 490, 522, 504, s="white", sw=W3)


def paper_cutter(p):
    K.shadow(p, 450)
    p.poly([(232, 470), (600, 470), (540, 582), (172, 582)], close=True, f="white")
    p.poly([(600, 470), (540, 582), (540, 612), (600, 500)], close=True, f="accL")
    p.rect(172, 582, 368, 30, r=(0, 0, 12, 12), f="accL")
    for t in (0.34, 0.67):
        p.line(232 - 60 * t, 470 + 112 * t, 600 - 60 * t, 470 + 112 * t, s="ink2", sw=W3)
        p.line(232 + 368 * t, 470, 232 + 368 * t - 60, 582, s="ink2", sw=W3)
    p.poly([(272, 486), (516, 486), (478, 552), (234, 552)], close=True, f="white")
    for y in (498, 510, 522):
        p.line(272 - 38 * (y - 486) / 66, y, 516 - 38 * (y - 486) / 66, y, s="ink2", sw=W3)
    p.line(262, 474, 212, 562, s="acc", sw=14)
    p.line(262, 470, 404, 256, sw=18)
    p.circle(410, 246, 22, f="acc")


def binder_perfect(p):
    K.shadow(p, 440)
    p.rect(392, 384, 150, 40, r=10, f="accL")
    p.circle(466, 376, 26, f="white")
    p.circle(466, 376, 6, f="ink2")
    p.rect(236, 296, 164, 106, r=16, f="white")
    p.rect(252, 314, 132, 70, r=4, s="ink2", sw=W3)
    K.vlines(p, 264, 316, 66, 11, gap=12)
    p.rect(206, 404, 388, 200, r=22, f="white")
    p.rect(238, 452, 104, 60, r=10, f="accL")
    K.hlines(p, 252, 470, 76, 3, gap=16, s="white")
    K.buttons(p, 384, 482, 3, r=11, gap=40)
    K.led(p, 532, 482)
