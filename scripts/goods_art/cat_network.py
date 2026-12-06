"""05 网络与通信: routing, switching, wireless, cabling and phones."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def _rack_unit(p, y, h):
    """1U appliance face with its rack ears; returns the (x, y, w, h) of the face."""
    for x in (150, 630):
        p.rect(x, y + 10, 20, h - 20, r=4, f="accL")
    p.rect(168, y, 464, h, r=12, f="white")
    return 168, y, 464, h


def router(p):
    K.shadow(p, 410)
    for x, rot in ((270, -18), (356, -6), (444, 6), (530, 18)):
        with p.at(x, 326, rot=rot):
            p.rect(-9, -156, 18, 170, r=9, f="white")
    K.box3(p, 206, 322, 388, 110, d=40, dy=28, r=16)
    for i in range(5):
        K.led(p, 546, 352 + i * 14, r=3.5)
    K.hlines(p, 238, 356, 110, 2, gap=16)
    for i in range(4):
        K.rj45_port(p, 238 + i * 46, 398, 30, 16, f="ink2")


def switch_24(p):
    K.shadow(p, 470)
    x, y, w, h = _rack_unit(p, 352, 146)
    for row in range(2):
        for col in range(12):
            K.rj45_port(p, 194 + col * 30, 384 + row * 40, 22, 26, f="ink2")
    K.led(p, 592, 394)
    p.rect(566, 440, 52, 22, r=11, f="acc")
    K.hlines(p, 194, 468, 300, 1, s="ink2")


def switch_poe(p):
    K.shadow(p, 470)
    _rack_unit(p, 352, 146)
    for col in range(8):
        K.rj45_port(p, 196 + col * 40, 390, 30, 36, f="ink2")
        K.led(p, 211 + col * 40, 446, r=3.5, f="acc")
    # lightning bolt: power over ethernet
    p.poly([(548, 376), (520, 420), (540, 420), (522, 466), (566, 412), (544, 412), (564, 376)], close=True, f="acc")
    K.hlines(p, 196, 474, 300, 1, s="ink2")


def ap_ceiling(p):
    K.shadow(p, 0)
    K.wifi(p, 400, 610, count=3, r0=30, step=26, rot=180)
    p.ellipse(400, 400, 210, 150, f="white")
    p.ellipse(400, 376, 210, 150, f="white")
    p.ellipse(400, 376, 132, 92, s="ink2", sw=W3)
    p.circle(400, 376, 24, f="acc")
    K.led(p, 400, 470, r=5)


def ac_controller(p):
    K.shadow(p, 440)
    _rack_unit(p, 360, 140)
    for x in (250, 400, 550):
        K.wifi(p, x, 348, count=2, r0=11, step=10)
    K.slots(p, 196, 388, 110, 6, gap=14)
    for i in range(6):
        p.rect(336 + i * 34, 390, 24, 30, r=3, s="ink2", sw=W3)
    p.circle(590, 406, 17, f="accL")
    p.circle(590, 406, 5, f="ink2")
    p.rect(564, 444, 46, 14, r=7, f="acc")
    K.hlines(p, 196, 464, 300, 1, s="ink2")


def firewall(p):
    K.shadow(p, 440)
    _rack_unit(p, 360, 140)
    K.shield(p, 252, 388, 66, 84, f="acc")
    p.line(228, 414, 276, 414, s="white", sw=W3)
    p.line(252, 398, 252, 440, s="white", sw=W3)
    p.line(240, 438, 264, 438, s="white", sw=W3)
    for i in range(6):
        p.rect(338 + i * 34, 390, 24, 30, r=3, s="ink2", sw=W3)
    K.slots(p, 562, 390, 48, 6, gap=14)
    K.led(p, 586, 468)


def rack_cabinet(p):
    K.shadow(p, 330)
    p.rect(278, 146, 244, 474, r=14, f="white")
    p.rect(296, 164, 208, 438, r=8, f="ink", op=0.05)
    for y in (184, 220):
        p.rect(306, y, 188, 26, r=4, f="accL")
    p.rect(306, 258, 188, 40, r=4, f="acc")
    for i in range(6):
        K.led(p, 322 + i * 14, 300, r=3, f="white")
    for y in (310, 360):
        p.rect(306, y, 188, 42, r=4, f="white")
        K.led(p, 474, y + 21, r=4)
    p.rect(306, 418, 188, 82, r=4, f="accXL")
    K.slots(p, 330, 536, 140, 5, gap=13)
    p.circle(480, 392, 5, f="ink2")


def cable_box(p):
    K.shadow(p, 480)
    K.box3(p, 190, 384, 270, 216, d=44, dy=30, r=10)
    p.rect(214, 420, 150, 44, r=6, f="accL")
    p.rect(214, 486, 110, 12, r=6, f="ink2")
    p.circle(596, 400, 78, f="accL")
    p.circle(596, 400, 40, f="white")
    p.circle(596, 400, 78)
    p.curve([(596, 322), (596, 280), (566, 252)])
    K.rj45(p, 560, 246, rot=200)


def wall_plate(p):
    K.shadow(p, 0)
    p.rect(268, 226, 264, 348, r=26, f="white")
    for x in (296, 504):
        K.led(p, x, 254, r=6, f="ink2")
        K.led(p, x, 546, r=6, f="ink2")
    for y in (298, 424):
        p.rect(326, y, 148, 90, r=10, f="accXL")
        K.rj45_port(p, 364, y + 20, 72, 50, f="ink")


def rj45_plug(p):
    K.shadow(p, 340)
    p.curve([(430, 500), (350, 590), (230, 570), (196, 470)])
    with p.at(430, 500, rot=-36, s=3.1):
        K.rj45(p, 0, 0)
    p.curve([(300, 236), (240, 214), (214, 160)])
    with p.at(300, 236, rot=28, s=2.0):
        K.rj45(p, 0, 0)


def sfp_module(p):
    K.shadow(p, 0)
    p.curve([(492, 380), (606, 286), (656, 430), (560, 520), (492, 416)], s="acc", sw=W2)
    p.rect(196, 336, 264, 128, r=10, f="acc")
    p.rect(212, 296, 170, 46, r=8, f="ink2")
    p.rect(460, 354, 40, 92, r=6, f="white")
    for y in (380, 416):
        p.circle(486, y, 11, f="white")
    K.hlines(p, 222, 376, 90, 2, gap=20, s="white")
    K.led(p, 432, 372, r=5, f="white")


def desk_phone(p):
    K.shadow(p, 410)
    p.rect(198, 376, 404, 224, r=22, f="white")
    p.rect(418, 398, 156, 50, r=8, f="accL")
    K.hlines(p, 434, 424, 90, 1, s="white")
    K.keys(p, 422, 464, 3, 3, 40, 28, gap=10)
    p.rrect(212, 388, 186, 96, r=42, f="white")
    for x in (252, 358):
        p.line(x, 408, x, 464, s="ink2", sw=W3)
    p.line(214, 560, 586, 560, s="ink2", sw=W3)


def walkie_talkie(p):
    K.shadow(p, 210)
    p.rect(386, 146, 28, 94, r=14, f="ink2")
    p.rect(286, 280, 16, 94, r=8, f="acc")
    p.rect(300, 228, 200, 372, r=30, f="white")
    p.rect(322, 296, 156, 72, r=8, f="accL")
    K.hlines(p, 340, 320, 70, 2, gap=20, s="white")
    K.dots(p, 340, 414, 12, 6, gap=11, r=3)
    K.wifi(p, 570, 300, count=3, r0=14, step=13, rot=40)
