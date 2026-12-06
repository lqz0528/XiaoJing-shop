"""08 办公家具: desks, seating, storage and shelving."""
from __future__ import annotations

from . import parts as K
from .pen import W2, W3


def desk(p):
    K.shadow(p, 520)
    for x in (194, 576):
        p.rect(x, 392, 22, 200, r=4, f="ink2")
    p.rect(396, 392, 196, 184, r=10, f="white")               # drawer pedestal
    for y in (410, 462, 514):
        p.rect(414, y, 160, 38, r=6, s="ink2")
        p.rect(477, y + 15, 34, 8, r=4, f="ink2")
    p.rect(228, 424, 160, 130, r=6, s="ink2", sw=W3)          # modesty panel
    p.rect(166, 368, 468, 24, r=8, f="white")                 # top
    p.rect(250, 266, 134, 86, r=8, f="white")                 # monitor
    p.rect(259, 275, 118, 68, r=4, f="accL")
    p.rect(305, 352, 24, 16, f="white")
    p.poly([(536, 368), (594, 368), (584, 322), (546, 322)], close=True, f="acc")   # plant pot
    for dx in (-16, 0, 16):
        p.curve([(565 + dx * 0.4, 326), (565 + dx * 2.4, 296), (565 + dx * 1.3, 264)], s="acc", sw=W2)


def office_chair(p):
    K.shadow(p, 330)
    for ang in (18, 90, 162, 234, 306):                       # five-star base
        with p.at(400, 556, rot=ang):
            p.line(0, 0, 116, 0, sw=W2)
            p.circle(124, 0, 16, f="white")
    p.rect(383, 416, 34, 148, r=9, f="ink2")
    p.rrect(288, 366, 224, 58, r=26, f="white")               # seat
    p.rrect(300, 176, 200, 206, r=46, f="white")              # backrest
    for y in (222, 256, 290, 324):
        p.line(326, y, 474, y, s="ink2", sw=W3)
    p.rrect(352, 122, 96, 50, r=22, f="white")                # headrest
    for x in (266, 510):
        p.rrect(x, 340, 24, 110, r=12, f="accL")              # armrests


def filing_cabinet(p):
    K.shadow(p, 350)
    p.rect(270, 190, 260, 420, r=16, f="white")
    for y in (210, 400):
        p.rect(288, y, 224, 184, r=8, s="ink2")
        p.line(400, y + 8, 400, y + 176, s="ink2", sw=W3)
        for x in (382, 418):
            p.rect(x - 5, y + 78, 10, 42, r=5, f="ink2")
        for x in (332, 468):
            p.rect(x - 24, y + 26, 48, 18, r=4, s="ink2", sw=W3)
    p.line(270, 395, 530, 395, sw=W2)


def conference_table(p):
    K.shadow(p, 570)
    for x in (234, 566):
        p.rect(x - 12, 486, 24, 114, r=6, f="ink2")
    p.poly([(166, 326), (634, 326), (664, 408), (634, 490), (166, 490), (136, 408)], close=True, r=28, f="white")
    p.rrect(198, 350, 404, 116, r=14, s="ink2", sw=W3)
    p.rect(296, 364, 116, 74, r=6, f="accL", s="ink2", sw=W3)
    p.line(354, 364, 354, 438, s="ink2", sw=W3)
    K.cup(p, 498, 394, 50, 36)


def cubicle(p):
    K.shadow(p, 570)
    for x in (156, 386, 614):
        p.rect(x, 396, 20, 190, r=4, f="ink2")
    p.rect(158, 246, 484, 126, r=6, f="accL")                 # partition panel
    K.dots(p, 180, 266, 28, 6, gap=17, r=2, f="acc")
    p.rect(144, 222, 512, 24, r=8, f="acc")                   # partition cap
    p.rect(126, 378, 548, 22, r=8, f="white")                 # desk top
    for x in (262, 490):                                      # monitors
        p.rect(x - 62, 282, 124, 80, r=8, f="white")
        p.rect(x - 54, 290, 108, 64, r=4, f="accXL")
        p.rect(x - 10, 362, 20, 16, f="white")


def sofa_set(p):
    K.shadow(p, 570)
    for x in (190, 570):
        p.rect(x, 456, 40, 34, r=6, f="ink2")
    p.rrect(158, 338, 484, 124, r=38, f="white")              # seat and arms
    p.rrect(200, 236, 400, 156, r=44, f="white")              # backrest
    for x in (332, 468):
        p.line(x, 400, x, 450, s="ink2", sw=W3)
    p.rect(238, 520, 324, 18, r=8, f="accL")                  # coffee table
    for x in (262, 520):
        p.rect(x, 538, 16, 62, r=5, f="ink2")
    K.cup(p, 400, 490, 48, 30)


def storage_rack(p):
    K.shadow(p, 540)
    for x in (196, 566):
        p.rect(x, 176, 30, 446, r=4, f="acc")
        K.dots(p, x + 8, 196, 2, 20, gap=21, r=2.2, f="white")
    for y in (286, 418, 550):
        p.rect(226, y, 340, 18, r=4, f="acc")
    for x, y, w, h in ((248, 208, 104, 78), (368, 194, 92, 92), (482, 226, 72, 60),
                       (256, 336, 144, 82), (424, 322, 112, 96),
                       (246, 468, 92, 82), (400, 454, 156, 96)):
        K.box3(p, x, y, w, h, d=20, dy=14, r=4)
