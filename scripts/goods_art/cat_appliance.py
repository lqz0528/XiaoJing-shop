"""03 办公电器: air conditioning, water, kitchen and cleaning appliances."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3

BLUE, RED = "#2D8CF0", "#E5484D"


def ac_wall(p):
    K.shadow(p, 0)
    p.rect(170, 292, 460, 170, r=85, f="white")             # wall unit
    p.line(214, 346, 586, 346, s="ink2", sw=W3)
    p.rrect(214, 398, 372, 26, r=(4, 4, 13, 13), f="accL")  # louver flap
    K.led(p, 592, 328, r=5)
    for x in (300, 400, 500):                                # airflow
        p.curve([(x, 462), (x - 26, 512), (x + 10, 562), (x - 14, 610)], s="acc", sw=W2)


def ac_cabinet(p):
    K.shadow(p, 300)
    p.rect(296, 190, 208, 422, r=28, f="white")
    p.rect(322, 216, 156, 98, r=12, f="ink", op=0.10)        # outlet
    K.slots(p, 334, 234, 132, 5, gap=15, s="white")
    p.rect(322, 334, 156, 160, r=12, s="ink2")               # intake grille
    K.dots(p, 338, 350, 10, 9, gap=15, r=2.5)
    p.rect(410, 514, 60, 26, r=6, f="accL")
    p.rect(306, 612, 40, 12, r=6, f="ink")
    p.rect(454, 612, 40, 12, r=6, f="ink")


def ac_outdoor(p):
    K.shadow(p, 460)
    p.curve([(586, 316), (640, 284), (652, 226)], s="ink")
    p.curve([(586, 344), (626, 318), (638, 272)], s="ink")
    p.rect(214, 256, 372, 330, r=18, f="white")             # VRF outdoor unit
    p.circle(350, 414, 118, f="accL")
    for r in (38, 66, 94):
        p.circle(350, 414, r, s="ink2", sw=W3)
    p.circle(350, 414, 12, f="ink")
    p.circle(350, 414, 118)
    K.slots(p, 504, 284, 56, 13, gap=17)
    for x in (240, 494):
        p.rect(x, 586, 70, 14, r=7, f="ink")


def fan(p):
    K.shadow(p, 250)
    p.circle(400, 286, 150, f="white")
    for ang in (0, 120, 240):
        with p.at(400, 286, rot=ang):
            p.path("M0 0C60 -44 122 -34 124 8C92 40 40 30 0 0Z", f="accL")
    for r in (112, 84):
        p.circle(400, 286, r, s="ink2", sw=W3)
    p.circle(400, 286, 150)
    p.circle(400, 286, 26, f="acc")
    p.rect(388, 436, 24, 124, f="white")
    p.rrect(296, 556, 208, 26, r=13, f="white")
    for dy in (0, 44):                                        # breeze
        p.curve([(574, 236 + dy), (612, 258 + dy), (574, 280 + dy)], s="acc", sw=W2)


def heater(p):
    K.shadow(p, 340)
    for i in range(7):                                        # oil-filled fins
        edge = i in (0, 6)
        p.rrect(250 + i * 44, 290 + (26 if edge else 0), 34, 290 - (52 if edge else 0), r=17, f="white")
    p.rect(258, 258, 288, 34, r=14, f="white")
    p.circle(586, 300, 22, f="accL")
    p.line(586, 300, 586, 285, sw=W2)
    K.casters(p, 284, 520, 598, r=12)


def water_dispenser(p):
    K.shadow(p, 290)
    p.rrect(312, 96, 176, 154, r=46, f="white")              # bottle
    p.line(314, 170, 486, 170, s="ink2", sw=W3)
    p.line(314, 138, 486, 138, s="ink2", sw=W3)
    p.path("M352 252v-34a18 18 0 0 1 18-18h60a18 18 0 0 1 18 18v34", f="white")
    p.rect(270, 246, 260, 360, r=24, f="white")
    p.rect(296, 300, 208, 132, r=16, f="ink", op=0.08)
    p.circle(350, 350, 15, f=BLUE)
    p.circle(450, 350, 15, f=RED)
    K.cup(p, 400, 396, 56, 30)
    K.slots(p, 330, 536, 140, 3, gap=12)


def purifier(p):
    K.shadow(p, 290)
    p.rect(290, 176, 220, 430, r=26, f="white")
    p.rrect(310, 300, 180, 150, r=(14, 14, 0, 0), f="ink", op=0.08)
    p.rect(388, 318, 24, 46, r=8, f="acc")
    K.cup(p, 400, 392, 52, 40)
    p.rect(310, 440, 180, 12, r=6, f="ink2")
    K.led(p, 340, 240)
    K.led(p, 372, 240, f="ink2")
    K.led(p, 404, 240, f="ink2")
    K.drop(p, 468, 244, 10)


def water_boiler(p):
    K.shadow(p, 390)
    for dx in (-40, 0):
        p.curve([(400 + dx, 254), (386 + dx, 222), (402 + dx, 192)], s="acc", sw=W2)   # steam
    p.rect(214, 262, 372, 258, r=18, f="white")
    p.line(240, 300, 560, 300, s="ink2", sw=W3)
    p.rect(244, 326, 104, 160, r=10, f="accL")               # water gauge
    p.rect(262, 396, 68, 72, r=4, f="white")
    p.rect(420, 346, 26, 74, r=8, f="acc")                   # tap
    p.rect(392, 468, 82, 10, r=5, f="ink2")
    p.circle(520, 366, 15, f="accL")
    p.line(520, 366, 528, 354, sw=W3)


def microwave(p):
    K.shadow(p, 420)
    p.rect(196, 316, 408, 268, r=22, f="white")
    p.rect(218, 338, 268, 224, r=10, f="ink", op=0.14)       # door window
    p.rect(230, 350, 244, 200, r=6, f="ink", op=0.26)
    p.rect(498, 338, 84, 224, r=10, s="ink2")                # control panel
    p.rect(510, 350, 60, 28, r=5, f="accL")
    p.circle(540, 412, 14, f="accL")
    K.dots(p, 522, 458, 3, 2, gap=16, r=4)
    p.line(476, 352, 476, 548, sw=W2)
    for x in (228, 528):
        p.rect(x, 584, 44, 12, r=6, f="ink")


def fridge(p):
    K.shadow(p, 300)
    p.rect(292, 190, 216, 416, r=24, f="white")
    p.line(292, 330, 508, 330, sw=W2)
    p.rect(312, 232, 12, 70, r=6, f="acc")
    p.rect(312, 352, 12, 150, r=6, f="acc")
    p.line(292, 520, 508, 520, s="ink2", sw=W3)
    K.led(p, 474, 212, r=5)


def kettle(p):
    K.shadow(p, 270)
    p.curve([(420, 268), (404, 238), (420, 208)], s="acc", sw=W2)
    p.poly([(478, 330), (556, 300), (556, 330), (490, 372)], close=True, f="white")   # spout
    p.path("M302 322C250 322 250 474 318 476", s="ink", sw=16)                        # handle
    p.path(
        "M298 320C306 420 322 500 366 528Q400 550 434 528C478 500 494 420 502 320Q400 298 298 320Z",
        f="white",
    )
    p.ellipse(400, 316, 58, 16, f="accL")
    p.rect(386, 292, 28, 16, r=8, f="ink")
    p.rect(330, 438, 150, 46, r=10, f="accL")
    p.rrect(318, 538, 164, 22, r=11, f="white")


def coffee_machine(p):
    K.shadow(p, 390)
    p.rect(240, 214, 320, 330, r=22, f="white")
    p.rect(262, 236, 276, 70, r=10, f="accL")                # bean hopper
    p.rect(262, 338, 276, 152, r=12, f="ink", op=0.08)
    for x in (346, 454):                                      # group heads
        p.rect(x - 26, 350, 52, 30, r=8, f="acc")
        p.rect(x - 34, 382, 68, 10, r=5, f="ink2")
    K.cup(p, 346, 452, 54, 32)
    K.cup(p, 454, 452, 54, 32)
    p.rect(262, 500, 276, 10, r=5, f="ink2")
    p.circle(502, 330, 12, f="acc")
    p.line(502, 330, 502, 319, s="white", sw=W3)


def sterilizer(p):
    K.shadow(p, 370)
    p.rect(228, 200, 344, 410, r=22, f="white")
    p.line(228, 246, 572, 246, sw=W2)
    p.rect(250, 212, 60, 22, r=5, f="accL")
    K.buttons(p, 500, 223, 3, r=6, gap=22)
    p.rect(246, 262, 150, 160, r=8, f="accL")                # doors
    p.rect(404, 262, 150, 160, r=8, f="accL")
    p.rect(246, 432, 308, 160, r=8, f="accL")
    for x in (290, 330):                                      # cups and plates inside
        p.rrect(x, 346, 26, 60, r=13, f="white")
    for x in (440, 480, 520):
        p.rrect(x, 340, 22, 66, r=11, f="white")
    p.line(262, 540, 538, 540, sw=W2)
    for x in (310, 368, 426, 484):
        p.circle(x, 524, 22, f="white")
    p.line(378, 330, 378, 356, sw=W2)
    p.line(422, 330, 422, 356, sw=W2)


def air_purifier(p):
    K.shadow(p, 290)
    for x in (366, 400, 434):
        p.curve([(x, 274), (x - 14, 238), (x + 10, 208), (x - 8, 176)], s="acc", sw=W2)
    p.rect(300, 290, 200, 310, r=70, f="white")
    p.rrect(340, 290, 120, 24, r=(0, 0, 12, 12), f="ink", op=0.16)
    p.circle(400, 372, 10, f="acc")
    K.dots(p, 328, 420, 13, 6, gap=12, r=2.6)


def humidifier(p):
    K.shadow(p, 310)
    for x, h in ((360, 120), (400, 156), (440, 100)):
        p.curve([(x, 318), (x - 26, 318 - h * 0.4), (x + 26, 318 - h * 0.75), (x - 10, 318 - h)], s="acc", sw=W2)
    p.rect(280, 350, 240, 250, r=44, f="white")
    p.rect(304, 422, 192, 128, r=24, f="accL")
    p.rect(340, 320, 120, 32, r=16, f="acc")
    p.circle(400, 572, 9, f="acc")


def fresh_air(p):
    K.shadow(p, 0)
    p.rect(600, 330, 54, 52, r=8, f="accL")                  # duct
    p.rect(200, 280, 400, 220, r=26, f="white")
    K.slots(p, 236, 318, 190, 7, gap=18)
    p.circle(524, 356, 40, f="accL")                         # supply
    p.circle(524, 356, 12, f="white")
    K.dots(p, 496, 428, 6, 5, gap=11, r=2.5)                 # return grille
    for x in (300, 360, 420):
        p.curve([(x, 262), (x - 14, 226), (x + 12, 196), (x - 6, 166)], s="acc", sw=W2)


def vacuum(p):
    K.shadow(p, 320)
    K.casters(p, 306, 494, 600, r=12)
    p.curve([(506, 468), (566, 400), (522, 316), (596, 250), (606, 206)], s="ink", sw=14)
    p.line(606, 210, 606, 124, sw=14)
    p.line(606, 128, 552, 104, sw=14)
    p.rrect(250, 356, 300, 60, r=(40, 40, 0, 0), f="accL")   # dome lid
    p.rect(258, 400, 284, 180, r=30, f="white")              # drum
    p.rect(300, 452, 130, 30, r=8, f="acc")
    p.circle(500, 482, 14, f="ink2")


def hand_dryer(p):
    K.shadow(p, 0)
    for x in (368, 400, 432):
        p.curve([(x, 454), (x - 12, 492), (x + 12, 532), (x - 6, 568)], s="acc", sw=W2)
    for x, y in (316, 520), (298, 558), (486, 530), (506, 566):
        K.drop(p, x, y, 8)
    p.rrect(300, 236, 200, 180, r=(62, 62, 30, 30), f="white")
    p.line(322, 392, 478, 392, s="ink2", sw=W3)
    p.rrect(356, 414, 88, 18, r=9, f="ink", op=0.2)
    K.led(p, 400, 274, r=5)
