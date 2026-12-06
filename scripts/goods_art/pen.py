"""Tiny line-art DSL on an 800x800 canvas.

Primitives are appended in draw order and emitted as one SVG group, so the order of
calls is the z-order. Colours are resolved through the per-image palette; anything that
is not a palette key is used as a literal colour.

Every primitive also feeds a bounding box, which render.draw() uses to frame the subject.
"""
from __future__ import annotations

import math
import re
from contextlib import contextmanager

SIZE = 800
# Line widths in canvas units: contour / detail / fine. 10 reads as ~2px on a 165px card.
W1, W2, W3 = 10, 7, 5.5
_DEFAULT_WIDTH = {"ink": W1, "ink2": W2, "acc": W2, "white": W2}
_ARGC = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
_TOKEN = re.compile(r"-?\d*\.?\d+(?:e-?\d+)?|[MLHVCQSTAZmlhvcqstaz]")


def n(v: float) -> str:
    """Number formatted for SVG output (one decimal, no trailing .0)."""
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def xy(p: tuple[float, float]) -> str:
    return f"{n(p[0])} {n(p[1])}"


def _pts(pts) -> str:
    return " ".join(f"{n(x)},{n(y)}" for x, y in pts)


def rrect_path(x, y, w, h, r=0) -> str:
    """Rounded rectangle path. r is one radius or (top-left, top-right, bottom-right, bottom-left)."""
    tl, tr, br, bl = (r, r, r, r) if isinstance(r, (int, float)) else r
    d = [f"M{n(x + tl)} {n(y)}H{n(x + w - tr)}"]
    if tr:
        d.append(f"A{n(tr)} {n(tr)} 0 0 1 {n(x + w)} {n(y + tr)}")
    d.append(f"V{n(y + h - br)}")
    if br:
        d.append(f"A{n(br)} {n(br)} 0 0 1 {n(x + w - br)} {n(y + h)}")
    d.append(f"H{n(x + bl)}")
    if bl:
        d.append(f"A{n(bl)} {n(bl)} 0 0 1 {n(x)} {n(y + h - bl)}")
    d.append(f"V{n(y + tl)}")
    if tl:
        d.append(f"A{n(tl)} {n(tl)} 0 0 1 {n(x + tl)} {n(y)}")
    return "".join(d) + "Z"


def arc_path(cx, cy, rx, ry, a0, a1) -> str:
    """Elliptical arc. Angles in degrees: 0 = +x, 90 = +y (down), growing clockwise on screen."""
    d = a1 - a0
    if abs(d) >= 360:
        return arc_path(cx, cy, rx, ry, 0, 180) + arc_path(cx, cy, rx, ry, 180, 360)
    x0, y0 = cx + rx * math.cos(math.radians(a0)), cy + ry * math.sin(math.radians(a0))
    x1, y1 = cx + rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1))
    return f"M{n(x0)} {n(y0)}A{n(rx)} {n(ry)} 0 {1 if abs(d) > 180 else 0} {1 if d > 0 else 0} {n(x1)} {n(y1)}"


def round_path(pts, r=0, close=False) -> str:
    """Path through pts with every corner rounded to radius r (halved where edges are short)."""
    count = len(pts)
    if r <= 0 or count < 3:
        return f"M{_pts(pts).replace(' ', ' L')}" + ("Z" if close else "")

    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1.0
        return dx / length, dy / length, length

    d = ""
    for i, (x, y) in enumerate(pts):
        has_prev, has_next = (close or i > 0), (close or i < count - 1)
        if not has_prev:
            d += f"M{n(x)} {n(y)}"
            continue
        ux, uy, lp = unit(pts[i - 1], (x, y))
        rin = min(r, lp / 2)
        d += f"{'M' if (close and i == 0) else 'L'}{xy((x - ux * rin, y - uy * rin))}"
        if has_next:
            vx, vy, ln = unit((x, y), pts[(i + 1) % count])
            rout = min(r, ln / 2)
            d += f"Q{n(x)} {n(y)} {xy((x + vx * rout, y + vy * rout))}"
        else:
            d += f"L{n(x)} {n(y)}"
    return d + ("Z" if close else "")


def smooth_path(pts, close=False) -> str:
    """Smooth curve through every point (uniform Catmull-Rom converted to cubic Beziers)."""
    count = len(pts)
    if count < 3:
        return f"M{_pts(pts).replace(' ', ' L')}" + ("Z" if close else "")

    def pt(i):
        return pts[i % count] if close else pts[max(0, min(count - 1, i))]

    d = f"M{xy(pts[0])}"
    for i in range(count if close else count - 1):
        p0, p1, p2, p3 = pt(i - 1), pt(i), pt(i + 1), pt(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{xy(c1)} {xy(c2)} {xy(p2)}"
    return d + ("Z" if close else "")


def _path_points(d: str) -> list[tuple[float, float]]:
    """Anchor, control and end points of a path, in path coordinates (relative commands resolved)."""
    tokens = _TOKEN.findall(d)
    cx = cy = sx = sy = 0.0
    points: list[tuple[float, float]] = []
    cmd, i = None, 0
    while i < len(tokens):
        token = tokens[i]
        if token.isalpha():
            cmd, i = token, i + 1
            if cmd.upper() == "Z":
                cx, cy = sx, sy
            continue
        argc = _ARGC.get((cmd or "").upper(), 0)
        if not argc or i + argc > len(tokens):
            break
        args = [float(v) for v in tokens[i:i + argc]]
        i += argc
        ox, oy = (cx, cy) if cmd.islower() else (0.0, 0.0)      # lowercase commands are relative
        upper = cmd.upper()
        if upper == "H":
            cx = args[0] + ox
            points.append((cx, cy))
        elif upper == "V":
            cy = args[0] + oy
            points.append((cx, cy))
        elif upper == "A":
            cx, cy = args[5] + ox, args[6] + oy
            points.append((cx, cy))
        else:
            pairs = [(args[k] + ox, args[k + 1] + oy) for k in range(0, argc, 2)]
            points.extend(pairs)
            cx, cy = pairs[-1]
            if upper == "M":
                sx, sy = cx, cy
    return points


class Pen:
    """Collects SVG primitives for one illustration and the bounding box they cover."""

    def __init__(self, pal: dict, tf: tuple = (1, 0, 0, 1, 0, 0), measure: bool = False):
        self.pal = pal
        self.out: list[str] = []
        self.measure = measure            # True: only track the bounding box, build no markup
        self.tf = tf                      # (a, b, c, d, e, f): canvas = tf @ local
        self.ks = math.hypot(tf[0], tf[1])  # uniform scale, used to keep line weight constant
        self.bb = [math.inf, math.inf, -math.inf, -math.inf]
        self.shadow_w: float | None = None  # optional ground-shadow width in subject coordinates

    def color(self, key):
        return self.pal.get(key, key)

    def _touch(self, x: float, y: float) -> None:
        a, b, c, d, e, f = self.tf
        X, Y = a * x + c * y + e, b * x + d * y + f
        bb = self.bb
        if X < bb[0]:
            bb[0] = X
        if Y < bb[1]:
            bb[1] = Y
        if X > bb[2]:
            bb[2] = X
        if Y > bb[3]:
            bb[3] = Y

    def mark(self, x: float, y: float) -> None:
        """Include a point in the bounding box (for curve bulges the primitives cannot see)."""
        self._touch(x, y)

    def _ring(self, cx, cy, rx, ry, a0=0, a1=360) -> None:
        for i in range(9):
            ang = math.radians(a0 + (a1 - a0) * i / 8)
            self._touch(cx + rx * math.cos(ang), cy + ry * math.sin(ang))

    def _emit(self, tag: str, f, s, sw, dash, op) -> None:
        if not self.measure:
            self.out.append(f"{tag} {self._attrs(f, s, sw, dash, op)}/>")

    def _attrs(self, f, s, sw, dash, op) -> str:
        a = [f'fill="{self.color(f) if f else "none"}"']
        if f and op is not None:
            a.append(f'fill-opacity="{n(op)}"')
        if s and s != "none":
            a.append(f'stroke="{self.color(s)}" stroke-width="{n((sw or _DEFAULT_WIDTH.get(s, W2)) / self.ks)}"')
            if dash:
                a.append(f'stroke-dasharray="{" ".join(n(float(v) / self.ks) for v in dash.split())}"')
        return " ".join(a)

    def rect(self, x, y, w, h, r=0, f=None, s="ink", sw=0, dash=None, op=None):
        if isinstance(r, tuple):          # per-corner radii
            self.rrect(x, y, w, h, r, f=f, s=s, sw=sw, dash=dash, op=op)
            return
        self._ring(x + w / 2, y + h / 2, w / 2, h / 2)
        radii = f' rx="{n(r)}"' if r else ""
        self._emit(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{radii}', f, s, sw, dash, op)

    def rrect(self, x, y, w, h, r=(0, 0, 0, 0), f=None, s="ink", sw=0, dash=None, op=None):
        self.path(rrect_path(x, y, w, h, r), f=f, s=s, sw=sw, dash=dash, op=op)

    def circle(self, cx, cy, r, f=None, s="ink", sw=0, dash=None, op=None):
        self._ring(cx, cy, r, r)
        self._emit(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"', f, s, sw, dash, op)

    def ellipse(self, cx, cy, rx, ry, f=None, s="ink", sw=0, dash=None, op=None):
        self._ring(cx, cy, rx, ry)
        self._emit(f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(rx)}" ry="{n(ry)}"', f, s, sw, dash, op)

    def line(self, x1, y1, x2, y2, f=None, s="ink", sw=0, dash=None, op=None):
        self._touch(x1, y1)
        self._touch(x2, y2)
        self._emit(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"', f, s, sw, dash, op)

    def poly(self, pts, close=False, r=0, f=None, s="ink", sw=0, dash=None, op=None):
        if r:
            self.path(round_path(pts, r, close), f=f, s=s, sw=sw, dash=dash, op=op)
            return
        for x, y in pts:
            self._touch(x, y)
        tag = "polygon" if close else "polyline"
        self._emit(f'<{tag} points="{_pts(pts)}"', f, s, sw, dash, op)

    def curve(self, pts, close=False, f=None, s="ink", sw=0, dash=None, op=None):
        self.path(smooth_path(pts, close), f=f, s=s, sw=sw, dash=dash, op=op)

    def arc(self, cx, cy, rx, ry=None, a0=0, a1=90, f=None, s="ink", sw=0, dash=None, op=None):
        ry = rx if ry is None else ry
        self._ring(cx, cy, rx, ry, a0, a1)
        self.path(arc_path(cx, cy, rx, ry, a0, a1), f=f, s=s, sw=sw, dash=dash, op=op)

    def path(self, d, f=None, s="ink", sw=0, dash=None, op=None):
        for x, y in _path_points(d):
            self._touch(x, y)
        self._emit(f'<path d="{d}"', f, s, sw, dash, op)

    @contextmanager
    def at(self, x=0, y=0, rot=0.0, s=1.0):
        """Draw inside a translated / rotated / scaled group (for parts authored around the origin)."""
        a, b, c, d, e, f = self.tf
        ang = math.radians(rot)
        sc, ss = s * math.cos(ang), s * math.sin(ang)
        self.tf = (
            a * sc + c * ss, b * sc + d * ss,
            -a * ss + c * sc, -b * ss + d * sc,
            a * x + c * y + e, b * x + d * y + f,
        )
        self.ks *= s
        if not self.measure:
            t = []
            if x or y:
                t.append(f"translate({n(x)} {n(y)})")
            if rot:
                t.append(f"rotate({n(rot)})")
            if s != 1:
                t.append(f"scale({n(s)})")
            self.out.append(f'<g transform="{" ".join(t)}">')
        try:
            yield self
        finally:
            self.tf = (a, b, c, d, e, f)
            self.ks /= s
            if not self.measure:
                self.out.append("</g>")

    def bounds(self) -> tuple[float, float, float, float]:
        """(x0, y0, x1, y1) of everything drawn so far, in canvas units."""
        if self.bb[0] > self.bb[2]:
            return 300.0, 300.0, 500.0, 500.0
        return tuple(self.bb)

    def svg(self) -> str:
        return "".join(self.out)
