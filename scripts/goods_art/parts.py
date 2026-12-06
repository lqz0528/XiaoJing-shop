"""Shared parts: small objects and surface details that many illustrations are assembled from."""
from __future__ import annotations

import math

from .pen import W2, W3, n, round_path

CMY = ("#27B9E6", "#E6317F", "#FFD23F")


def shadow(p, w) -> None:
    """Ground-shadow width in subject units; the frame draws it under the fitted subject. 0 = none."""
    p.shadow_w = w


# ---------- surface details ----------

def hlines(p, x, y, w, count, gap=24, s="ink2", sw=W3, short_last=True) -> None:
    """count text-like rules starting at (x, y); the last one is shorter unless told otherwise."""
    for i in range(count):
        length = w * (0.62 if short_last and count > 1 and i == count - 1 else 1)
        p.line(x, y + i * gap, x + length, y + i * gap, s=s, sw=sw)


def vlines(p, x, y, h, count, gap=14, s="ink2", sw=3) -> None:
    """count vertical rules (page edges, comb teeth) starting at x."""
    for i in range(count):
        p.line(x + i * gap, y, x + i * gap, y + h, s=s, sw=sw)


def dots(p, x, y, cols, rows, gap=18, r=3.5, f="ink2") -> None:
    for i in range(cols):
        for j in range(rows):
            p.circle(x + i * gap, y + j * gap, r, f=f)


def slots(p, x, y, w, count, gap=14, h=6, s="ink2", sw=W3) -> None:
    """count horizontal vent slots stacked downwards from (x, y)."""
    for i in range(count):
        p.rect(x, y + i * gap, w, h, r=h / 2, s=s, sw=sw)


def keys(p, x, y, cols, rows, kw, kh, gap=8, s="ink2", sw=W3, f=None) -> None:
    for row in range(rows):
        for col in range(cols):
            p.rect(x + col * (kw + gap), y + row * (kh + gap), kw, kh, r=min(5, kh / 2), f=f, s=s, sw=sw)


def buttons(p, x, y, count, r=9, gap=26, s="ink2", f=None) -> None:
    for i in range(count):
        p.circle(x + i * gap, y, r, f=f, s=s)


def led(p, x, y, r=6, f="acc") -> None:
    p.circle(x, y, r, f=f)


def screen(p, x, y, w, h, r=8, count=2, f="accL") -> None:
    p.rect(x, y, w, h, r=r, f=f)
    hlines(p, x + w * 0.12, y + h * 0.32, w * 0.5, count, gap=h * 0.2, s="white", sw=W3)


def barcode(p, x, y, w, h, s="ink") -> None:
    """Deterministic bar pattern filling the box."""
    pattern = (3, 1, 2, 1, 1, 3, 1, 2, 4, 1, 1, 1, 2, 3, 1, 1, 2, 1, 3, 1, 1, 2, 1, 1, 3, 2, 1, 4, 1, 2)
    unit = w / (sum(pattern) + len(pattern))
    cx = x
    for bar in pattern:
        p.rect(cx, y, bar * unit, h, f=s)
        cx += (bar + 1) * unit


# ---------- paper ----------

def sheet(p, x, y, w, h, r=8, f="white", s="ink", sw=0, text=0) -> None:
    p.rect(x, y, w, h, r=r, f=f, s=s, sw=sw)
    if text:
        hlines(p, x + w * 0.14, y + h * 0.28, w * 0.72, text, gap=min(24, h / (text + 0.7)))


def sheet_stack(p, x, y, w, h, count=3, dy=9, r=6, text=0, f="white", back="white") -> None:
    """A loose pile of sheets; the top one (fill f) sits at (x, y), the others (fill back) peek out above."""
    for i in range(count - 1, 0, -1):
        p.rect(x + i * 3, y - i * dy, w, h, r=r, f=back, s="ink2", sw=W3)
    sheet(p, x, y, w, h, r=r, f=f, text=text)


# ---------- symbols ----------

def wifi(p, cx, cy, count=3, r0=16, step=15, rot=0, s="acc", sw=W2) -> None:
    """Signal arcs opening upward from (cx, cy); rot turns them around that point."""
    with p.at(cx, cy, rot=rot):
        p.circle(0, 0, 4.5, f=s)
        for i in range(count):
            p.arc(0, 0, r0 + i * step, a0=218, a1=322, s=s, sw=sw)


def sparkle(p, cx, cy, r, f="acc", s=None) -> None:
    p.path(
        f"M{n(cx)} {n(cy - r)}Q{n(cx)} {n(cy)} {n(cx + r)} {n(cy)}Q{n(cx)} {n(cy)} {n(cx)} {n(cy + r)}"
        f"Q{n(cx)} {n(cy)} {n(cx - r)} {n(cy)}Q{n(cx)} {n(cy)} {n(cx)} {n(cy - r)}Z",
        f=f, s=s,
    )


def drop(p, cx, cy, r, f="acc") -> None:
    p.mark(cx, cy + r * 1.25)
    p.mark(cx, cy - r * 1.5)
    k = n
    p.path(
        f"M{k(cx)} {k(cy - r * 1.5)}C{k(cx + r * 0.25)} {k(cy - r * 0.7)} {k(cx + r)} {k(cy - r * 0.4)} "
        f"{k(cx + r)} {k(cy + r * 0.25)}A{k(r)} {k(r)} 0 0 1 {k(cx - r)} {k(cy + r * 0.25)}",
        f=f,
    )
    p.path(
        f"M{k(cx - r)} {k(cy + r * 0.25)}C{k(cx - r)} {k(cy - r * 0.4)} {k(cx - r * 0.25)} {k(cy - r * 0.7)} "
        f"{k(cx)} {k(cy - r * 1.5)}Z",
        f=f,
    )


def gear(p, cx, cy, r, teeth=9, inner=0.4, f="acc", s="ink", sw=W2) -> None:
    pts = []
    pitch = 360 / teeth
    for i in range(teeth):
        for frac, rr in ((0, 0.8), (0.2, 1.0), (0.5, 1.0), (0.7, 0.8)):
            ang = math.radians(i * pitch + frac * pitch)
            pts.append((cx + r * rr * math.cos(ang), cy + r * rr * math.sin(ang)))
    p.poly(pts, close=True, f=f, s=s, sw=sw)
    p.circle(cx, cy, r * inner, f="white")


def clock(p, cx, cy, r, hour=10, minute=2, f="white") -> None:
    p.circle(cx, cy, r, f=f)
    ha, ma = math.radians(hour * 30), math.radians(minute * 30)
    p.line(cx, cy, cx + r * 0.5 * math.cos(ha), cy + r * 0.5 * math.sin(ha), sw=W2)
    p.line(cx, cy, cx + r * 0.74 * math.cos(ma), cy + r * 0.74 * math.sin(ma), sw=W2)


def shield(p, cx, cy, w, h, f="acc") -> None:
    """Shield with its top edge centred at (cx, cy)."""
    k = n
    p.path(
        f"M{k(cx - w / 2)} {k(cy)}H{k(cx + w / 2)}V{k(cy + h * 0.42)}"
        f"Q{k(cx + w / 2)} {k(cy + h * 0.8)} {k(cx)} {k(cy + h)}"
        f"Q{k(cx - w / 2)} {k(cy + h * 0.8)} {k(cx - w / 2)} {k(cy + h * 0.42)}Z",
        f=f,
    )


def arrow(p, x1, y1, x2, y2, head=18, s="acc", sw=W2) -> None:
    ang = math.atan2(y2 - y1, x2 - x1)
    for side in (1, -1):
        a = ang + math.radians(150 * side)
        p.line(x2, y2, x2 + head * math.cos(a), y2 + head * math.sin(a), s=s, sw=sw)
    p.line(x1, y1, x2, y2, s=s, sw=sw)


# ---------- hardware ----------

def casters(p, x1, x2, y, r=11) -> None:
    for x in (x1, x2):
        p.circle(x, y, r, f="white")
        p.circle(x, y, 3, f="ink2")


def box3(p, x, y, w, h, d=46, dy=30, r=10, f="white", side="accL", top="accXL") -> None:
    """Box in oblique projection: front face (x, y, w, h) plus top and right faces receding by (d, -dy)."""
    p.poly([(x + r, y), (x + d, y - dy), (x + w + d, y - dy), (x + w - r, y)], close=True, f=top)
    p.poly([(x + w, y + r), (x + w + d, y - dy + r), (x + w + d, y + h - dy - r), (x + w, y + h - r)], close=True, f=side)
    p.rect(x, y, w, h, r=r, f=f)


def cylinder(p, x, y, w, h, f="white", top=None) -> None:
    """Upright cylinder with the top rim at (x, y)."""
    rx, ey = w / 2, w * 0.17
    k = n
    p.path(f"M{k(x)} {k(y)}V{k(y + h)}A{k(rx)} {k(ey)} 0 0 0 {k(x + w)} {k(y + h)}V{k(y)}Z", f=f)
    p.ellipse(x + rx, y, rx, ey, f=f if top is None else top)


def battery(p, x, y, w, h, f="white", stripe="acc") -> None:
    """Upright battery with the positive terminal on top; (x, y) is the top-left of the can."""
    p.rrect(x + w * 0.3, y - 12, w * 0.4, 14, r=(5, 5, 0, 0), f="ink2")
    p.rect(x, y, w, h, r=8, f=f)
    p.rect(x, y + h * 0.14, w, h * 0.3, r=0, f=stripe)
    p.line(x + w * 0.5 - 9, y + h * 0.76, x + w * 0.5 + 9, y + h * 0.76, sw=W2)
    p.line(x + w * 0.5, y + h * 0.76 - 9, x + w * 0.5, y + h * 0.76 + 9, sw=W2)


def rj45(p, x, y, rot=0, s=1.0, f="white") -> None:
    """RJ45 plug pointing right from its cable entry at (x, y)."""
    with p.at(x, y, rot=rot, s=s):
        p.poly([(14, -20), (14, -12), (44, -12), (44, -20)], s="ink", sw=W3)
        p.rect(0, -20, 62, 40, r=6, f=f)
        for yy in (-9, -3, 3, 9):
            p.line(48, yy, 58, yy, s="acc", sw=3)


def cup(p, x, y, w, h, handle=True) -> None:
    """Cup with the middle of its rim at (x, y)."""
    k = n
    if handle:
        p.arc(x + w / 2, y + h * 0.5, w * 0.36, h * 0.3, a0=-85, a1=85)
    p.path(
        f"M{k(x - w / 2)} {k(y)}L{k(x - w * 0.38)} {k(y + h)}Q{k(x)} {k(y + h + 16)} {k(x + w * 0.38)} {k(y + h)}"
        f"L{k(x + w / 2)} {k(y)}Z",
        f="white",
    )


def cmy_dots(p, x, y, r=7, gap=26) -> None:
    """Three process-colour dots, the cue for a colour device."""
    for i, color in enumerate(CMY):
        p.circle(x + i * gap, y, r, f=color)


def bottle(p, x, y, w, h, cap="flat", f="white") -> None:
    """Bottle with the top-left of its body at (x, y); the cap sits above it.

    cap: flat | tall | pump | spray | dropper | flip
    """
    neck = w * 0.4
    nx = x + (w - neck) / 2
    mx = x + w / 2
    p.rect(x, y + 18, w, h - 18, r=min(26, w * 0.22), f=f)
    p.rect(nx, y - 8, neck, 34, r=4, f=f)
    if cap == "flat":
        p.rect(nx - 8, y - 38, neck + 16, 34, r=7, f="acc")
    elif cap == "tall":
        p.rect(nx - 10, y - 62, neck + 20, 58, r=11, f="acc")
    elif cap == "flip":
        p.rect(nx - 10, y - 54, neck + 20, 50, r=(14, 14, 5, 5), f="acc")
        p.rect(nx + 6, y - 48, neck - 12, 6, r=3, f="white")
    elif cap == "pump":
        p.rect(nx - 8, y - 34, neck + 16, 30, r=5, f="acc")
        p.rect(mx - 7, y - 70, 14, 42, f="acc")
        p.rect(mx - 7, y - 92, w * 0.62, 26, r=(12, 12, 4, 12), f="acc")
    elif cap == "spray":
        p.rect(nx - 22, y - 66, neck + 44, 62, r=10, f="acc")
        p.rect(nx + neck + 20, y - 60, 32, 22, r=5, f="acc")
        p.poly([(nx - 14, y - 6), (nx + 10, y - 6), (nx - 8, y + 42)], close=True, f="acc")
    elif cap == "dropper":
        p.rect(nx - 6, y - 32, neck + 12, 28, r=4, f="acc")
        p.rrect(mx - 20, y - 84, 40, 58, r=20, f="acc")


def keyboard(p, x, y, w, h, cols=14, rows=4, accent=()) -> None:
    """Keyboard seen from above with its top-left corner at (x, y). accent = {(col, row), ...}."""
    p.rect(x, y, w, h, r=14, f="white")
    kw = (w - 28 - (cols - 1) * 5) / cols
    kh = (h - 24 - (rows - 1) * 5) / rows
    keys(p, x + 14, y + 12, cols, rows, kw, kh, gap=5, sw=3)
    for col, row in accent:
        p.rect(x + 14 + col * (kw + 5), y + 12 + row * (kh + 5), kw, kh, r=5, f="acc")


def mouse(p, cx, cy, w=120, h=180) -> None:
    """Mouse seen from above with its top at (cx, cy)."""
    p.poly(
        [(cx, cy), (cx + w / 2, cy + h * 0.3), (cx + w / 2, cy + h * 0.56), (cx, cy + h),
         (cx - w / 2, cy + h * 0.56), (cx - w / 2, cy + h * 0.3)],
        close=True, r=w * 0.42, f="white",
    )
    p.line(cx, cy + 6, cx, cy + h * 0.3, sw=W3)
    p.line(cx - w * 0.36, cy + h * 0.24, cx + w * 0.36, cy + h * 0.24, s="ink2", sw=W3)
    p.rect(cx - 7, cy + h * 0.05, 14, h * 0.12, r=7, f="acc")


def rj45_port(p, x, y, w, h, f="ink") -> None:
    """RJ45 socket outline (the clipped-corner shape) in the box (x, y, w, h)."""
    p.poly(
        [(x + w * 0.16, y), (x + w * 0.84, y), (x + w, y + h * 0.3), (x + w * 0.84, y + h),
         (x + w * 0.16, y + h), (x, y + h * 0.3)],
        close=True, f=f,
    )
    step = w * 0.13
    for i in range(5):
        p.line(x + w / 2 + (i - 2) * step, y + h * 0.12, x + w / 2 + (i - 2) * step, y + h * 0.34, s="white", sw=3)


def calendar(p, cx=0, cy=0, w=180, h=160) -> None:
    """Month calendar centred at (cx, cy)."""
    x, y = cx - w / 2, cy - h / 2
    p.rect(x, y, w, h, r=18, f="white")
    p.rect(x, y, w, h * 0.3, r=(18, 18, 0, 0), f="acc")
    for dx in (-w * 0.28, w * 0.28):
        p.rect(cx + dx - 5, y - 14, 10, 32, r=5, f="ink")
    dots(p, x + w * 0.2, y + h * 0.5, 4, 2, gap=w * 0.2, r=w * 0.035, f="ink2")


def wrench(p, x, y, rot=0.0, length=300) -> None:
    """Open-end wrench whose jaw opens towards +x, handle running back from (x, y)."""
    with p.at(x, y, rot=rot):
        p.line(-30, 0, -length, 0, sw=26)
        p.arc(0, 0, 50, a0=62, a1=298, sw=26)
        p.circle(-length, 0, 13, f="ink")


def check(p, cx, cy, r, s="white", sw=W2) -> None:
    p.poly([(cx - r * 0.5, cy + r * 0.05), (cx - r * 0.12, cy + r * 0.42), (cx + r * 0.55, cy - r * 0.38)], s=s, sw=sw)


def yen(p, cx, cy, r, s="white", sw=W2) -> None:
    p.line(cx - r * 0.6, cy - r, cx, cy - r * 0.1, s=s, sw=sw)
    p.line(cx + r * 0.6, cy - r, cx, cy - r * 0.1, s=s, sw=sw)
    p.line(cx, cy - r * 0.1, cx, cy + r, s=s, sw=sw)
    for dy in (0.15, 0.5):
        p.line(cx - r * 0.45, cy + r * dy, cx + r * 0.45, cy + r * dy, s=s, sw=sw)


def coin(p, cx, cy, r) -> None:
    p.circle(cx, cy, r, f="acc")
    yen(p, cx, cy, r * 0.5)


def hard_hat(p, cx, cy, w=260) -> None:
    """Hard hat with the middle of its brim at (cx, cy)."""
    k = n
    p.path(f"M{k(cx - w * 0.34)} {k(cy)}a{k(w * 0.34)} {k(w * 0.34)} 0 0 1 {k(w * 0.68)} 0Z", f="acc")
    p.rrect(cx - w / 2, cy - 12, w, 24, r=12, f="acc")
    p.path(f"M{k(cx - w * 0.08)} {k(cy - w * 0.345)}v{k(w * 0.33)}", s="white", sw=W3)


def cable_drum(p, cx, cy, r=140) -> None:
    """Cable drum seen from the side, centred at (cx, cy)."""
    p.rect(cx - 72, cy - r + 16, 144, 2 * r - 32, f="accL")           # wound cable
    for i in range(1, 7):
        yy = cy - r + 16 + i * (2 * r - 32) / 7
        p.line(cx - 72, yy, cx + 72, yy, s="ink2", sw=W3)
    for x in (cx - 114, cx + 70):
        p.rect(x, cy - r - 16, 44, 2 * r + 32, r=16, f="white")
        p.circle(x + 22, cy, 14, f="ink2")
    p.circle(cx, cy, 11, f="ink")


def recycle(p, cx, cy, r, s="acc", sw=12) -> None:
    """Three chasing arrows in a ring."""
    head = r * 0.34
    for a0 in (90, 210, 330):
        p.arc(cx, cy, r, a0=a0 + 26, a1=a0 + 94, s=s, sw=sw)
        tip = math.radians(a0 + 94)
        tx, ty = cx + r * math.cos(tip), cy + r * math.sin(tip)
        for side in (0.62, -0.62):                                # barbs of the arrowhead
            ang = tip + math.pi / 2 + math.pi + side
            p.line(tx, ty, tx + head * math.cos(ang), ty + head * math.sin(ang), s=s, sw=sw)


# ---------- small objects ----------

def roll(p, cx, cy, r, f="white", core="accL", layers=True) -> None:
    """Roll of tape, labels or paper seen end-on, centred at (cx, cy)."""
    p.circle(cx, cy, r, f=f)
    if layers:
        for rr in (0.52, 0.66, 0.80):
            p.circle(cx, cy, r * rr, s="ink2", sw=W3)
    p.circle(cx, cy, r)
    p.circle(cx, cy, r * 0.34, f=core)


def paperclip(p, x, y, rot=0.0, length=220) -> None:
    """Paperclip lying along +x from (x, y)."""
    k = n
    a, b = k(length * 0.62), k(length)
    # Inner loop on y=0/-18 turning on the right, outer loop up to y=-72 turning on the left.
    d = f"M{k(length * 0.32)} 0H{a}A9 9 0 0 0 {a} -18H27A27 27 0 0 1 27 -72H{b}A18 18 0 0 1 {b} -36H{k(length * 0.68)}"
    with p.at(x, y, rot=rot):
        p.path(d, sw=W2)


def binder_clip(p, cx, cy, w, folded=False) -> None:
    """Binder clip gripping a stack whose top edge is at cy; centred at cx."""
    p.poly([(cx - w / 2, cy - 36), (cx + w / 2, cy - 36), (cx + w * 0.39, cy + 46), (cx - w * 0.39, cy + 46)], close=True, f="ink")
    for side in (1, -1):
        px, py = cx + side * w * 0.36, cy - 30
        if folded:
            p.line(px, py, cx + side * w * 0.62, cy + 60, sw=W2)
        else:
            p.line(px, py, cx + side * w * 0.5, cy - 130, sw=W2)
        p.circle(px, py, 6, f="accL")


def carton(p, cx, cy, w=360, h=260) -> None:
    """Open carton centred horizontally at cx, standing on cy."""
    x, y = cx - w / 2, cy - h
    d, dy = 56, 38
    p.poly([(x + d, y - dy - 96), (x + w + d, y - dy - 96), (x + w + d, y - dy), (x + d, y - dy)], close=True, f="accXL")
    p.poly([(x + d, y - dy), (x + w + d, y - dy), (x + w, y), (x, y)], close=True, f="ink", op=0.22)
    p.poly([(x, y), (x + d, y - dy), (x + 2 * d, y - dy - 70), (x + d, y - 70)], close=True, f="accL")
    p.poly([(x + w, y), (x + w + d, y - dy), (x + w + d, y - 70), (x + w - d, y - 70)], close=True, f="accL")
    p.poly([(x + w, y), (x + w + d, y - dy), (x + w + d, y + h - dy - 10), (x + w, y + h - 10)], close=True, f="accL")
    p.rect(x, y, w, h, r=6, f="accXL")
    p.poly([(x + 20, y), (x + w - 20, y), (x + w - 40, y + 54), (x + 40, y + 54)], close=True, f="accL")


def scissors(p, x, y, rot=0.0, length=360) -> None:
    """Scissors pointing along +x from the pivot at (x, y)."""
    with p.at(x, y, rot=rot):
        for side in (1, -1):
            with p.at(0, 0, rot=9 * side):
                p.poly([(0, 0), (length * 0.5, -9 * side), (length * 0.56, 0), (0, 13 * side)], close=True, f="white")
                p.line(-length * 0.12, 8 * side, -length * 0.36, 20 * side, sw=W2)
                p.circle(-length * 0.44, 24 * side, 28)
        p.circle(0, 0, 9, f="ink")


def disc(p, cx, cy, r) -> None:
    """CD/DVD seen from above."""
    p.circle(cx, cy, r, f="accXL")
    p.circle(cx, cy, r * 0.72, s="ink2", sw=W3)
    p.arc(cx, cy, r * 0.86, a0=196, a1=252, s="white", sw=9)
    p.circle(cx, cy, r * 0.3, f="white")


def coil(p, cx, cy, rx, ry, count=3) -> None:
    """A cable or rope coiled up: count overlapping loops."""
    for i in range(count - 1, -1, -1):
        p.ellipse(cx + i * 7, cy - i * 11, rx, ry, f="white")


def aerosol(p, cx, base, w=150, h=310) -> None:
    """Spray can standing on y=base, centred at cx, with a short burst of mist."""
    x = cx - w / 2
    p.rect(x, base - h, w, h - 20, r=(28, 28, 16, 16), f="white")
    p.ellipse(cx, base - h, w / 2, 18, f="white")
    p.rect(cx - 16, base - h - 26, 32, 28, r=5, f="ink2")
    p.rect(cx - w * 0.36, base - h * 0.66, w * 0.72, h * 0.3, r=10, f="accL")
    for i, dy in enumerate((-30, 0, 30)):
        p.line(cx + 46, base - h - 20 + dy * 0.4, cx + 120 + (20 if i == 1 else 0), base - h - 20 + dy, s="acc", sw=W2)


def plug(p, x, y, rot=0) -> None:
    """Two-prong power plug pointing right from its cord entry at (x, y)."""
    with p.at(x, y, rot=rot):
        p.rect(0, -30, 70, 60, r=16, f="acc")
        for yy in (-14, 14):
            p.rect(70, yy - 5, 40, 10, r=4, f="ink2")


def cover(pages_x, pages_y, pages_w, pages_h, radius=16) -> str:
    """Path of an upside-down U binding cover wrapping a block of pages."""
    return round_path(
        [(pages_x - 16, pages_y + pages_h + 10), (pages_x - 16, pages_y), (pages_x + pages_w + 16, pages_y),
         (pages_x + pages_w + 16, pages_y + pages_h + 10)],
        radius,
    )
