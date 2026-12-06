"""09 服务与租赁: abstract offerings, drawn as the product they concern plus a symbol."""
from __future__ import annotations

from . import cat_pc as C
from . import cat_print as A
from . import parts as K
from .pen import W2, W3
from .render import place


def _rental(p, fn, width):
    """Product on the left, a month calendar ringed by recycling arrows on the right."""
    K.shadow(p, 400)
    place(p, fn, 290, 420, width=width)
    place(p, K.calendar, 596, 300, width=190)
    K.recycle(p, 596, 300, 146)


def svc_copier_rental(p):
    _rental(p, A.copier_floor, 300)


def svc_pc_rental(p):
    _rental(p, C.laptop, 400)


def svc_print_pay(p):
    K.shadow(p, 400)
    place(p, A.laser_printer, 330, 410, width=380)
    K.sheet(p, 452, 250, 190, 150, r=8, text=3)
    for dy in (0, 22):
        p.circle(610, 560 - dy, 58, f="acc")
    K.yen(p, 610, 538, 30)
    K.sparkle(p, 520, 520, 16)


def svc_maintenance(p):
    K.shadow(p, 340)
    K.gear(p, 330, 430, 150, teeth=10)
    K.wrench(p, 330, 430, rot=-46, length=330)
    K.shield(p, 590, 220, 150, 190, f="acc")
    K.check(p, 590, 300, 70)


def svc_it_ops(p):
    K.shadow(p, 400)
    p.rect(170, 250, 420, 290, r=18, f="white")               # monitor
    p.rect(184, 264, 392, 262, r=8, f="accL")
    p.poly([(216, 316), (250, 340), (216, 364)], s="white", sw=W2)
    p.line(270, 386, 330, 386, s="white", sw=W2)
    p.line(270, 430, 420, 430, s="white", sw=W3)
    p.line(270, 462, 380, 462, s="white", sw=W3)
    p.rect(368, 540, 24, 50, f="white")
    p.rect(300, 590, 160, 12, r=6, f="white")
    K.gear(p, 600, 250, 92, teeth=9)
    K.gear(p, 650, 420, 60, teeth=8, f="accL")


def svc_consumables(p):
    K.shadow(p, 500)
    place(p, K.calendar, 610, 220, width=180)
    K.sheet(p, 236, 236, 150, 190, r=6, text=3, sw=W3)
    p.rect(404, 268, 150, 56, r=14, f="acc")                  # toner cartridge
    p.circle(440, 296, 13, f="white")
    p.rect(500, 278, 36, 10, r=5, f="white")
    with p.at(330, 330, rot=52):                               # pen
        p.rect(-9, -90, 18, 150, r=8, f="white")
        p.poly([(-9, 60), (9, 60), (0, 96)], close=True, f="ink")
    p.poly([(196, 380), (604, 380), (604, 590), (196, 590)], close=True, r=12, f="white")   # carton front
    p.poly([(196, 380), (250, 340), (658, 340), (604, 380)], close=True, f="accXL")          # carton flaps
    p.poly([(604, 380), (658, 340), (658, 550), (604, 590)], close=True, f="accL")
    p.rect(380, 380, 40, 210, f="acc")                         # tape
    K.hlines(p, 236, 460, 110, 2, gap=24)


def svc_cabling(p):
    K.shadow(p, 430)
    K.hard_hat(p, 590, 250, w=250)
    K.cable_drum(p, 300, 430, r=150)
    p.curve([(412, 430), (500, 430), (520, 520), (580, 560)], s="acc", sw=W2)
    K.rj45(p, 578, 560, rot=-50, s=1.5)
    p.curve([(426, 330), (520, 290), (600, 330)], s="acc", sw=W2)
    K.rj45(p, 600, 332, rot=110, s=1.5)


def svc_recycle(p):
    K.shadow(p, 400)
    place(p, A.laser_printer, 400, 470, width=360)
    K.recycle(p, 400, 200, 104)
    K.sparkle(p, 600, 280, 22)
    K.sparkle(p, 214, 330, 14)
