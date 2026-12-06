"""07 安防与门禁: cameras, recorders, access control, safes and barriers."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def ip_camera(p):
    K.shadow(p, 0)
    p.poly([(470, 420), (700, 560), (700, 664)], close=True, f="acc", op=0.16)
    p.rect(146, 290, 26, 230, r=8, f="ink2")
    p.line(172, 400, 236, 400, sw=W2)
    with p.at(236, 400, rot=20):
        p.rect(0, -48, 196, 96, r=30, f="white")
        p.rrect(186, -54, 46, 108, r=26, f="acc")
        p.circle(209, 0, 24, f="ink")
        p.circle(202, -9, 7, f="white")
        K.led(p, 30, -28, r=5)
        p.line(60, 30, 150, 30, s="ink2", sw=W3)


def nvr(p):
    K.shadow(p, 450)
    for x in (150, 630):
        p.rect(x, 360, 20, 120, r=4, f="accL")
    p.rect(168, 350, 464, 140, r=12, f="white")
    p.rect(192, 374, 220, 60, r=8, f="accXL")
    p.rect(206, 396, 40, 16, r=5, f="ink2")
    K.led(p, 390, 390)
    K.led(p, 390, 416, f="ink2")
    K.led(p, 390, 442, f="ink2")
    p.circle(478, 390, 14, f="acc")
    p.circle(478, 440, 18, f="accL")
    for i in range(4):
        p.rect(536 + i * 18, 428, 10, 14, r=2, s="ink2", sw=3)
    K.hlines(p, 192, 466, 300, 1, s="ink2")


def surveillance_hdd(p):
    K.shadow(p, 410)
    p.rrect(186, 300, 428, 300, r=18, f="white")
    p.circle(486, 450, 100, f="accL")
    p.circle(486, 450, 26, f="white")
    p.circle(486, 450, 100)
    p.rect(208, 322, 180, 256, r=10, f="accXL")
    K.shield(p, 298, 348, 60, 76, f="acc")
    K.check(p, 298, 380, 34)
    K.hlines(p, 226, 462, 144, 4, gap=22)
    for x, y in ((574, 326), (574, 574), (390, 574), (390, 326)):
        p.circle(x, y, 7, s="ink2", sw=W3)


def access_controller(p):
    K.shadow(p, 0)
    with p.at(606, 480, rot=-14):
        p.rect(-72, -46, 144, 92, r=12, f="acc")
        p.rect(-54, -26, 46, 16, r=5, f="white")
        p.line(-54, 10, 30, 10, s="white", sw=W3)
    K.wifi(p, 524, 480, count=3, r0=12, step=13, rot=-90)
    p.rect(226, 210, 288, 400, r=28, f="white")
    p.rect(250, 236, 240, 116, r=14, f="accL")
    K.wifi(p, 370, 330, count=3, r0=10, step=11)
    K.keys(p, 258, 386, 3, 4, 56, 36, gap=10)


def attendance_machine(p):
    K.shadow(p, 270)
    p.rect(296, 534, 208, 20, r=10, f="ink2")
    p.rect(236, 186, 328, 350, r=28, f="white")
    p.rect(258, 208, 284, 206, r=12, f="accL")
    p.rrect(318, 240, 164, 140, r=20, s="white", sw=W3)
    p.circle(400, 290, 27, f="white")
    p.curve([(354, 366), (400, 334), (446, 366)], s="white", sw=W3)
    for r in (34, 23, 12):
        p.arc(400, 470, r, a0=200, a1=340, s="ink2", sw=W3)
    p.arc(400, 470, 34, a0=20, a1=120, s="ink2", sw=W3)
    K.led(p, 532, 486)


def visitor_kiosk(p):
    K.shadow(p, 320)
    p.rrect(244, 568, 312, 22, r=11, f="ink")
    p.poly([(326, 568), (358, 436), (442, 436), (474, 568)], close=True, f="white")
    p.rect(244, 196, 312, 256, r=22, f="white")
    p.rect(266, 218, 268, 212, r=12, f="accL")
    p.rect(288, 250, 116, 76, r=8, f="white")
    p.circle(320, 286, 15, f="accL")
    K.hlines(p, 346, 274, 46, 1, s="ink2")
    K.hlines(p, 346, 294, 30, 1, s="ink2")
    p.circle(478, 244, 7, f="white")
    p.rect(298, 400, 204, 12, r=6, f="ink")
    p.rect(500, 366, 96, 50, r=6, f="acc")
    p.rect(514, 380, 26, 20, r=4, f="white")


def alarm_host(p):
    K.shadow(p, 0)
    for r in (36, 60):
        p.arc(300, 236, r, a0=212, a1=328, s="acc", sw=W2)
    p.rect(196, 300, 208, 204, r=22, f="white")
    p.rrect(260, 232, 80, 74, r=(40, 40, 0, 0), f="acc")
    K.led(p, 232, 344)
    K.buttons(p, 300, 344, 3, r=8, gap=24)
    K.slots(p, 222, 394, 156, 4, gap=16)
    p.line(404, 386, 462, 386, s="ink2", sw=W3, dash="6 10")
    p.rrect(466, 300, 154, 172, r=(44, 44, 16, 16), f="white")
    p.circle(543, 366, 36, f="accL")
    for dx, dy in ((-13, -9), (13, -9), (0, 11)):
        p.circle(543 + dx, 366 + dy, 5, f="white")
    K.led(p, 543, 444, r=5)


def safe(p):
    K.shadow(p, 410)
    p.rect(236, 226, 328, 378, r=18, f="white")
    p.rect(260, 250, 280, 330, r=10, s="ink2")
    p.circle(444, 400, 58, f="accL")
    for ang in (0, 60, 120):
        with p.at(444, 400, rot=ang):
            p.line(-58, 0, 58, 0, sw=W3)
    p.circle(444, 400, 20, f="white")
    p.rect(290, 326, 86, 128, r=10, f="ink")
    K.keys(p, 300, 338, 2, 4, 28, 20, gap=7, s="white", sw=3)
    K.led(p, 333, 476, r=5)
    for y in (270, 540):
        p.rect(236, y - 16, 20, 32, r=6, f="ink2")


def barrier_gate(p):
    K.shadow(p, 480)
    p.rect(166, 296, 94, 306, r=14, f="white")
    p.line(184, 400, 242, 400, s="ink2", sw=W3)
    K.led(p, 213, 334, r=6)
    with p.at(213, 340, rot=-26):
        for i in range(4):
            p.rect(44 + i * 76, -11, 44, 22, r=5, f="acc" if i % 2 == 0 else "white")
        p.rrect(34, -13, 336, 26, r=9)
    p.rect(540, 300, 22, 294, r=8, f="ink2")
    with p.at(551, 300, rot=44):
        p.rect(-17, -64, 34, 66, r=10, f="white")
        p.circle(0, -52, 8, f="ink")
    p.poly([(424, 556), (446, 492), (560, 492), (628, 556)], close=True, r=30, f="accL")   # car
    p.rrect(404, 546, 244, 42, r=14, f="accL")
    p.line(470, 500, 470, 540, sw=W3)
    for x in (462, 590):
        p.circle(x, 596, 25, f="white")
        p.circle(x, 596, 8, f="ink2")
