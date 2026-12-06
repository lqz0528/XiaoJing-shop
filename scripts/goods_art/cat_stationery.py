"""10b 耗材: pens, paper goods, desk accessories and computer consumables (XJ0152-0203)."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def gel_pen(p):
    K.shadow(p, 0)
    with p.at(400, 420, rot=-32):
        p.rect(-312, -26, 124, 52, r=22, f="acc")
        p.rect(-292, -38, 96, 10, r=5, f="acc")
        p.rect(-190, -21, 322, 42, r=14, f="white")
        p.rect(132, -19, 52, 38, r=8, f="accL")
        for x in range(142, 184, 8):
            p.line(x, -15, x, 15, s="ink2", sw=3)
        p.poly([(184, -13), (184, 13), (232, 0)], close=True, f="ink")


def pen_refill(p):
    K.shadow(p, 0)
    for dy, fill in ((150, "accL"), (0, "acc")):
        with p.at(400, 350 + dy, rot=-30):
            p.poly([(170, -8), (170, 8), (214, 0)], close=True, f="ink")
            p.rect(-60, -9, 230, 18, r=6, f="white")
            p.line(-16, 0, 150, 0, s="acc", sw=5)
            p.rect(-150, -11, 96, 22, r=8, f=fill)


def ballpoint_pen(p):
    K.shadow(p, 0)
    with p.at(400, 420, rot=-32):
        p.rrect(-250, -24, 440, 48, r=24, f="acc")
        p.rect(-236, -36, 150, 10, r=5, f="white")
        p.line(-40, -24, -40, 24, sw=W3)
        p.circle(150, 0, 6, f="white")


def whiteboard_marker(p):
    K.shadow(p, 0)
    p.curve([(190, 610), (250, 566), (300, 606), (352, 562)], s="acc", sw=W2)
    with p.at(470, 214, rot=-28):
        p.rect(-110, -36, 220, 72, r=22, f="acc")
        p.rect(-94, -46, 130, 10, r=5, f="acc")
    with p.at(400, 440, rot=-28):
        p.rect(-230, -30, 370, 60, r=18, f="white")
        p.rect(-230, -30, 90, 60, r=(18, 0, 0, 18), f="acc")
        p.poly([(140, -17), (205, -5), (205, 5), (140, 17)], close=True, f="ink")


def marker_dual(p):
    K.shadow(p, 0)
    with p.at(400, 400, rot=-32):
        p.rect(-270, -26, 160, 52, r=22, f="white")
        p.rect(130, -22, 140, 44, r=20, f="white")
        p.rrect(-120, -30, 240, 60, r=16, f="acc")
        K.hlines(p, -70, -8, 140, 1, s="white")


def highlighter(p):
    K.shadow(p, 0)
    p.line(200, 612, 610, 544, s="#F2D24B", sw=46)
    with p.at(420, 170, rot=-32):
        p.rrect(-110, -36, 220, 72, r=22, f="acc")
    with p.at(400, 380, rot=-32):
        p.rrect(-150, -30, 300, 60, r=14, f="white")
        p.rect(-150, -30, 60, 60, r=(14, 0, 0, 14), f="acc")
        p.poly([(150, -22), (230, -6), (230, 6), (150, 22)], close=True, f="#F2D24B")


def pencil(p):
    K.shadow(p, 0)
    with p.at(400, 420, rot=-32):
        p.rect(-262, -24, 102, 48, r=(22, 0, 0, 22), f="accL")
        p.rect(-160, -24, 34, 48, f="ink2")
        p.rect(-126, -24, 306, 48, f="accXL")
        p.line(-126, -8, 180, -8, s="ink2", sw=3)
        p.line(-126, 8, 180, 8, s="ink2", sw=3)
        p.poly([(180, -24), (180, 24), (250, 0)], close=True, f="white")
        p.poly([(232, -5), (232, 5), (250, 0)], close=True, f="ink")


def eraser(p):
    K.shadow(p, 300)
    with p.at(400, 450, rot=-10):
        K.box3(p, -170, -70, 340, 150, d=40, dy=28, r=16)
        p.rect(-170, -70, 200, 150, r=(16, 0, 0, 16), f="acc")
        K.hlines(p, -140, 0, 130, 1, s="white")
    for x, y in ((200, 592), (242, 622), (596, 296)):
        p.rrect(x, y, 20, 11, r=4, f="accL")


def correction_tape(p):
    K.shadow(p, 0)
    K.sheet(p, 170, 420, 460, 200, r=8, text=2)
    p.rect(200, 540, 330, 30, f="white", s="ink2", sw=W3)
    with p.at(430, 436, rot=12):
        p.path("M-110 20C-110 -64 110 -64 110 20Z", f="acc")
        p.circle(62, 8, 24, f="white")
        p.circle(62, 8, 8, f="ink2")


def staples(p):
    K.shadow(p, 0)
    K.box3(p, 226, 356, 260, 140, d=30, dy=22, r=8)
    p.rect(226, 356, 260, 40, r=(8, 8, 0, 0), f="acc")
    for row in range(3):
        y = 412 + row * 28
        p.rect(246, y, 220, 18, r=3, s="ink2", sw=3)
        for x in range(256, 462, 12):
            p.line(x, y, x, y + 18, s="ink2", sw=2)
    for x, y, rot in ((540, 480, -22), (566, 548, 14), (524, 598, -4)):
        with p.at(x, y, rot=rot):
            p.path("M-50 -10v20h100v-20", sw=W2)


def paper_clips(p):
    K.shadow(p, 0)
    for x, y, rot in ((170, 340, -30), (380, 300, -5), (200, 600, 15), (440, 540, -22)):
        K.paperclip(p, x, y, rot=rot)


def binder_clips(p):
    K.shadow(p, 330)
    K.sheet(p, 210, 470, 380, 150, r=6, text=2)
    K.binder_clip(p, 400, 474, 240)
    K.binder_clip(p, 660, 560, 100)


def glue(p):
    K.shadow(p, 320)
    K.bottle(p, 450, 376, 136, 214, cap="tall")
    p.rect(470, 450, 96, 80, r=10, f="accL")
    K.cylinder(p, 276, 300, 134, 292)
    p.rect(276, 376, 134, 80, f="accL")
    p.rect(268, 214, 150, 94, r=24, f="acc")
    p.ellipse(343, 214, 75, 20, f="acc")


def tape_rolls(p):
    K.shadow(p, 400)
    K.roll(p, 300, 420, 150, f="accXL", core="accL")
    K.roll(p, 506, 502, 122, f="white", core="acc")


def packing_tape(p):
    K.shadow(p, 420)
    p.poly([(436, 336), (650, 296), (660, 350), (446, 392)], close=True, r=6, f="accL")
    K.roll(p, 356, 430, 172, f="accL", core="white")


def scissors_knife(p):
    K.shadow(p, 0)
    K.scissors(p, 320, 480, rot=-38, length=340)
    with p.at(560, 520, rot=-50):
        p.rect(-120, -34, 170, 68, r=14, f="acc")
        p.poly([(50, -22), (130, -22), (110, 0), (130, 22), (50, 22)], close=True, f="ink2")
        for x in (-70, -40, -10):
            p.line(x, -34, x, 34, s="white", sw=W3)
        p.circle(-96, 0, 7, f="white")


def sticky_notes(p):
    K.shadow(p, 0)
    p.rect(230, 300, 340, 340, r=6, f="acc")
    K.hlines(p, 270, 380, 240, 4, gap=56, s="white")
    for x, y, rot in ((620, 300, 12), (206, 262, -14)):
        with p.at(x, y, rot=rot):
            p.rect(-90, -90, 180, 180, r=4, f="accL")
            K.hlines(p, -62, -40, 124, 3, gap=36)


def notebook(p):
    K.shadow(p, 380)
    p.rect(262, 200, 276, 400, r=14, f="acc")
    p.rect(282, 220, 236, 360, r=8, s="white", sw=W3)
    K.hlines(p, 322, 318, 156, 3, gap=28, s="white")
    p.rect(492, 200, 18, 400, f="ink")


def loose_leaf(p):
    K.shadow(p, 360)
    K.sheet_stack(p, 250, 230, 300, 400, count=4, dy=12)
    K.hlines(p, 304, 320, 190, 7, gap=40)
    for y in (290, 350, 410, 470, 530, 590):
        p.circle(270, y, 10, f="white")


def zipper_bag(p):
    K.shadow(p, 0)
    with p.at(400, 400, rot=-6):
        p.rect(-190, -250, 380, 500, r=26, f="accXL")
        K.sheet(p, -160, -180, 300, 400, r=4, s="ink2", sw=W3)
        K.hlines(p, -130, -120, 200, 5, gap=40)
        p.rect(-190, -250, 380, 500, r=26)
        p.line(-170, -206, 170, -206, sw=W2)
        p.rect(120, -224, 36, 34, r=6, f="acc")


def kraft_envelope(p):
    K.shadow(p, 360)
    p.rect(220, 260, 360, 310, r=10, f="accL")
    p.poly([(222, 262), (400, 400), (578, 262)], s="ink2", sw=W3)
    p.circle(400, 336, 22, f="white")
    p.curve([(400, 336), (442, 372), (400, 398), (360, 370), (400, 336)], sw=W3)
    K.hlines(p, 272, 470, 150, 3, gap=24)


def display_book(p):
    K.shadow(p, 380)
    for i in (2, 1):                                             # sleeves fanning out on the right
        p.rect(270 + i * 24, 200 + i * 12, 260, 372, r=8, f="accXL", s="ink2", sw=W3)
    p.rect(250, 200, 280, 400, r=14, f="acc")
    p.rect(270, 220, 240, 360, r=8, f="white")
    K.hlines(p, 304, 300, 160, 5, gap=40)
    p.rect(238, 200, 28, 400, r=10, f="ink")


def report_folder(p):
    K.shadow(p, 360)
    p.rect(268, 236, 264, 360, r=6, f="white")
    K.hlines(p, 302, 330, 180, 6, gap=36)
    for y in (204, 568):
        p.rrect(236, y, 328, 60, r=12, f="acc")
        p.circle(400, y + 30, 10, f="white")


def pen_holder(p):
    K.shadow(p, 350)
    with p.at(336, 400, rot=-22):
        p.rect(-9, -190, 18, 200, r=8, f="acc")
    with p.at(384, 400, rot=-6):
        p.rect(-11, -200, 22, 210, r=10, f="ink2")
    with p.at(424, 400, rot=12):
        p.rect(-10, -170, 20, 180, r=9, f="white")
    p.poly([(286, 390), (474, 390), (458, 590), (302, 590)], close=True, r=10, f="white")
    p.poly([(286, 390), (474, 390), (468, 436), (292, 436)], close=True, f="acc")
    p.rect(500, 470, 130, 120, r=14, f="accL")
    for x in (534, 566, 598):
        p.circle(x, 512, 10, f="white")


def whiteboard_eraser(p):
    K.shadow(p, 320)
    p.curve([(214, 252), (288, 216), (360, 254), (436, 214)], s="ink2", sw=W3)
    K.box3(p, 250, 380, 300, 130, d=40, dy=28, r=22, f="acc")
    p.rect(250, 456, 300, 54, r=(0, 0, 12, 12), f="white")


def wireless_mouse(p):
    K.shadow(p, 250)
    K.mouse(p, 400, 262, 184, 304)
    K.wifi(p, 590, 300, count=2, r0=12, step=11, rot=40)
    p.rect(560, 566, 76, 34, r=8, f="acc")
    p.rect(544, 575, 18, 16, r=3, f="ink2")


def keyboard(p):
    K.shadow(p, 500)
    K.keyboard(p, 150, 330, 500, 240)
    p.curve([(650, 450), (690, 470), (676, 570), (600, 600)])


def mousepad(p):
    K.shadow(p, 0)
    p.poly([(230, 320), (570, 320), (530, 570), (190, 570)], close=True, r=30, f="accL")
    K.mouse(p, 380, 352, 134, 176)


def disc(p):
    K.shadow(p, 0)
    p.rect(226, 326, 254, 254, r=16, f="accL")
    K.disc(p, 452, 420, 172)


def patch_cord(p):
    K.shadow(p, 0)
    K.coil(p, 400, 440, 200, 120, count=3)
    p.curve([(580, 400), (640, 340), (612, 300)])
    K.rj45(p, 608, 298, rot=-70, s=1.6)
    p.curve([(240, 500), (180, 560), (202, 604)])
    K.rj45(p, 204, 606, rot=70, s=1.6)


def hdmi_vga(p):
    K.shadow(p, 0)
    p.curve([(300, 560), (300, 440), (420, 380), (540, 440), (540, 560)])
    with p.at(300, 560, rot=90):
        p.rect(0, -46, 70, 92, r=8, f="ink2")
        p.poly([(70, -40), (130, -24), (130, 24), (70, 40)], close=True, f="ink2")
    with p.at(540, 560, rot=90):
        p.rect(0, -64, 70, 128, r=10, f="acc")
        p.poly([(70, -50), (84, -64), (120, -64), (130, -40), (130, 40), (120, 64), (84, 64), (70, 50)], close=True, f="ink2")
        for row in range(3):
            for col in range(5):
                p.circle(88 + col * 9, -22 + row * 22, 3, f="white")


def usb_hub(p):
    K.shadow(p, 340)
    p.curve([(170, 440), (110, 440), (90, 380)])
    p.rect(170, 400, 460, 90, r=24, f="white")
    for i in range(4):
        p.rect(210 + i * 100, 424, 60, 42, r=8, f="accXL")
        p.rect(226 + i * 100, 436, 28, 18, r=3, f="ink2")
    K.led(p, 600, 445)


def data_cable(p):
    K.shadow(p, 0)
    p.curve([(240, 580), (180, 480), (300, 360), (460, 330), (580, 380)], s="acc", sw=W2)
    with p.at(240, 580, rot=90):
        p.rect(0, -24, 60, 48, r=8, f="white")
        p.rect(60, -16, 50, 32, r=3, f="ink2")
    with p.at(580, 380, rot=-90):
        p.rect(0, -22, 70, 44, r=12, f="white")
        p.rrect(70, -14, 40, 28, r=14, f="ink2")


def batteries(p):
    K.shadow(p, 340)
    K.battery(p, 246, 256, 124, 340)
    K.battery(p, 398, 352, 88, 244, stripe="ink2")
    with p.at(560, 556, rot=-64):
        K.battery(p, -52, -170, 104, 340)


def coin_cell(p):
    K.shadow(p, 300)
    p.mark(400, 584)
    p.path("M210 470v54a190 60 0 0 0 380 0v-54Z", f="ink")
    p.ellipse(400, 470, 190, 60, f="accXL")
    p.ellipse(400, 470, 150, 44, s="ink2", sw=W3)
    p.line(364, 470, 436, 470, sw=W2)
    p.line(400, 452, 400, 488, sw=W2)


def power_adapter(p):
    K.shadow(p, 400)
    p.curve([(610, 470), (680, 420), (640, 330), (566, 304)])
    p.rrect(494, 276, 86, 42, r=12, f="ink2")
    K.box3(p, 200, 380, 330, 180, d=40, dy=28, r=22)
    p.line(236, 424, 300, 424, s="ink2", sw=W3)
    p.curve([(200, 470), (130, 470), (110, 560)])
    K.plug(p, 112, 562, rot=60)


def keyboard_cover(p):
    K.shadow(p, 500)
    K.keyboard(p, 150, 330, 500, 240)
    with p.at(400, 400, rot=-3):
        p.rect(-250, -120, 500, 240, r=22, f="accXL", op=0.5)
        p.poly([(160, -120), (250, -120), (250, -30)], close=True, f="white")
        p.line(160, -120, 250, -30)
    K.sparkle(p, 630, 250, 18)
    K.sparkle(p, 180, 252, 12)


def conference_camera(p):
    K.shadow(p, 250)
    p.rect(386, 520, 28, 62, f="white")
    p.rrect(300, 578, 200, 22, r=11, f="white")
    p.rect(300, 300, 200, 226, r=26, f="white")
    p.rrect(316, 232, 168, 84, r=30, f="acc")
    p.circle(400, 276, 30, f="ink")
    p.circle(390, 266, 9, f="white")
    p.rect(322, 356, 156, 62, r=10, f="accL")
    K.buttons(p, 346, 387, 3, r=8, gap=30)


def label_tape(p):
    K.shadow(p, 330)
    p.rect(556, 420, 94, 44, r=6, f="acc")
    p.rect(576, 430, 52, 24, r=4, f="white")
    p.rrect(228, 298, 344, 262, r=28, f="white")
    p.rect(318, 318, 164, 46, r=8, f="acc")
    p.circle(330, 432, 74, f="ink")
    p.circle(330, 432, 20, f="white")
    p.circle(492, 432, 50, f="accL")
    p.circle(492, 432, 14, f="white")


def projector_lamp(p):
    K.shadow(p, 380)
    p.poly([(230, 330), (570, 330), (600, 560), (200, 560)], close=True, r=12, f="white")
    p.poly([(250, 350), (550, 350), (572, 540), (228, 540)], close=True, r=8, f="accXL")
    p.path("M320 514a80 80 0 0 1 160 0Z", f="acc")
    p.circle(400, 478, 30, f="white")
    p.line(400, 478, 400, 440, sw=W2)
    for x in (270, 530):
        p.circle(x, 544, 10, s="ink2", sw=W3)


def screen_parts(p):
    K.shadow(p, 0)
    p.rrect(226, 196, 112, 350, r=24, f="white")
    p.circle(282, 248, 17, f="acc")
    for row in range(4):
        for col in range(2):
            p.circle(260 + col * 44, 322 + row * 50, 11, f="accL")
    p.rrect(390, 436, 270, 84, r=42, f="acc")
    p.ellipse(660, 478, 20, 42, f="white")
    p.circle(660, 478, 10, f="ink2")
    K.slots(p, 410, 462, 160, 3, gap=16, s="white")


def mic_battery(p):
    K.shadow(p, 310)
    K.battery(p, 244, 300, 124, 320)
    for x in (468, 520):
        p.rect(x, 336, 22, 18, r=5, f="ink2")
    p.rect(464, 350, 82, 46, r=8, f="ink2")
    p.rrect(416, 380, 178, 236, r=22, f="white")
    p.rect(416, 424, 178, 62, f="acc")


def desk_card(p):
    K.shadow(p, 380)
    p.poly([(268, 586), (318, 314), (482, 314), (532, 586)], close=True, r=6, f="white")
    K.hlines(p, 352, 404, 96, 2, gap=30)
    p.rect(360, 486, 80, 14, r=7, f="acc")


def table_cloth(p):
    K.shadow(p, 520)
    for x in (190, 580):
        p.rect(x, 470, 30, 124, r=6, f="ink2")
    p.poly([(170, 396), (630, 396), (650, 472), (150, 472)], close=True, f="accL")
    p.line(330, 410, 330, 472, s="white", sw=W3)
    p.line(470, 410, 470, 472, s="white", sw=W3)
    p.rect(146, 380, 508, 26, r=9, f="white")
    K.cup(p, 300, 348, 54, 36)
    p.rect(430, 336, 124, 46, r=6, f="white", s="ink2", sw=W3)
