"""Palette, framing and page composition. Everything here is plain SVG/HTML string building."""
from __future__ import annotations

import html

from .pen import Pen, SIZE

DARK = "#16191F"
# Backdrop modes of draw(): full rounded tile, circle only (for placing on a white card), subject only.
TILE, CARD, BARE = "tile", "card", "bare"
BOX = (520, 440)   # subjects are scaled to fit this, keeping their proportions
BASE = 598         # y of the subject's lowest point when it is tall enough to "stand"


def mix(c1: str, c2: str, t: float) -> str:
    """Blend two #RRGGBB colours; t is the weight of c2."""
    a = tuple(int(c1[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(c2[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def palette(color: str) -> dict:
    """Two-tone palette derived from one category colour."""
    acc = mix(color, "#FFFFFF", 0.14)       # lifted a little so it separates from the ink
    ink = mix(color, DARK, 0.74)            # near-black ink tinted with the category hue
    tile = mix(color, "#FFFFFF", 0.93)
    return {
        "ink": ink,
        "ink2": mix(ink, tile, 0.5),        # secondary lines
        "acc": acc,
        "accL": mix(acc, "#FFFFFF", 0.80),  # soft accent plane (screens, lids, trays)
        "accXL": mix(acc, "#FFFFFF", 0.92),
        "white": "#FFFFFF",
        "tile": tile,
        "ring": mix(color, "#FFFFFF", 0.85),
    }


# Small corner marks so the tile does not look empty around the subject.
_DECO = (
    '<path d="M128 150v28M114 164h28" stroke="{m}" stroke-width="6" stroke-linecap="round"/>'
    '<circle cx="670" cy="206" r="7" fill="{m}"/><circle cx="146" cy="612" r="5" fill="{m}"/>',
    '<circle cx="130" cy="196" r="9" fill="none" stroke="{m}" stroke-width="6"/>'
    '<path d="M668 606v28M654 620h28" stroke="{m}" stroke-width="6" stroke-linecap="round"/>'
    '<circle cx="604" cy="136" r="5" fill="{m}"/>',
    '<path d="M126 596l20 20M146 596l-20 20" stroke="{m}" stroke-width="6" stroke-linecap="round"/>'
    '<circle cx="180" cy="140" r="6" fill="{m}"/>'
    '<circle cx="676" cy="584" r="8" fill="none" stroke="{m}" stroke-width="6"/>',
)


def draw(fn, pal: dict, variant: int = 0, mode: str = TILE) -> str:
    """Draw fn(p) into an 800x800 SVG with the shared backdrop.

    fn is run once to measure its bounding box, then again scaled to fill BOX; line widths
    are divided by that scale so every product is drawn with the same weight.
    """
    probe = Pen(pal, measure=True)
    fn(probe)
    x0, y0, x1, y1 = probe.bounds()
    s = min(BOX[0] / max(x1 - x0 + 14, 1), BOX[1] / max(y1 - y0 + 14, 1), 1.9)
    tx = 400 - s * (x0 + x1) / 2
    ty = BASE - s * y1
    shadow_y = BASE + 24
    if s * (y1 - y0) < 330:
        # Flat or wide subjects would sit too low on their baseline: centre them instead.
        ty, shadow_y = 384 - s * (y0 + y1) / 2, 384 + s * (y1 - y0) / 2 + 34
    pen = Pen(pal, tf=(s, 0, 0, s, tx, ty))
    fn(pen)

    body = ""
    if mode != BARE:
        mark = mix(pal["acc"], pal["tile"] if mode == TILE else pal["white"], 0.38)
        body = _DECO[variant % len(_DECO)].format(m=mark)
        body += f'<circle cx="400" cy="400" r="258" fill="{pal["ring"]}"/>'
        if mode == TILE:
            body = f'<rect x="1" y="1" width="{SIZE - 2}" height="{SIZE - 2}" rx="44" fill="{pal["tile"]}"/>' + body
        if probe.shadow_w:          # 0 means wall-mounted or floating: no ground shadow
            shadow_rx = min(max(probe.shadow_w * s / 2, 96), 250)
            body += f'<ellipse cx="400" cy="{shadow_y:.0f}" rx="{shadow_rx:.0f}" ry="11" fill="{pal["ink"]}" fill-opacity="0.09"/>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">'
        + body
        + f'<g transform="translate({tx:.1f} {ty:.1f}) scale({s:.3f})" stroke-linecap="round" stroke-linejoin="round">'
        + pen.svg()
        + "</g></svg>"
    )


def place(p, fn, cx, cy, width=None, height=None) -> None:
    """Draw another goods drawing fn(p) scaled to `width` or `height` and centred at (cx, cy).

    Used to build service illustrations out of the product drawings they refer to.
    """
    probe = Pen(p.pal, measure=True)
    fn(probe)
    x0, y0, x1, y1 = probe.bounds()
    s = width / (x1 - x0) if width else height / (y1 - y0)
    with p.at(cx - s * (x0 + x1) / 2, cy - s * (y0 + y1) / 2, s=s):
        fn(p)


def sheet_html(cells: list[tuple[str, str]], cols: int, cell: int) -> str:
    """Contact sheet for review. cells is a list of (caption, inline svg markup)."""
    label = 34
    body = "".join(
        f'<figure><div class="art">{svg}</div><figcaption>{html.escape(caption)}</figcaption></figure>'
        for caption, svg in cells
    )
    return f"""<!doctype html><meta charset="utf-8"><title>goods art sheet</title><style>
html,body{{margin:0;background:#e9ecf1;font:{label - 12}px/1 "Noto Sans CJK SC",sans-serif;color:#1f2937}}
.grid{{display:grid;grid-template-columns:repeat({cols},{cell}px);width:{cols * cell}px}}
figure{{margin:0;background:#fff;border:1px solid #d5dae3}}
.art{{width:{cell}px;height:{cell}px}} .art svg{{display:block;width:100%;height:100%}}
figcaption{{height:{label}px;line-height:{label}px;padding:0 6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
</style><div class="grid">{body}</div>"""


def _est_width(text: str, size: float) -> float:
    """Rough rendered width of a line in px (CJK glyph = 1em, Latin/digit = 0.56em, space = 0.3em)."""
    return sum(size * (0.3 if ch == " " else 1.0 if ord(ch) > 0x2E7F else 0.56) for ch in text) * 1.02


def _text(x: float, y: float, s: str, size: int, weight: int = 400, opacity: float = 1.0) -> str:
    op = "" if opacity >= 1 else f' opacity="{opacity}"'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="#FFFFFF"{op}>{html.escape(s)}</text>'


BANNER_FONT = "Noto Sans CJK SC, Noto Sans SC, PingFang SC, Microsoft YaHei, Source Han Sans SC, sans-serif"
# The goods art is an 800x800 drawing; this places it as a 250x250 picture on the banner's white card.
BANNER_ART = '<g transform="translate(445 55) scale(0.3125)">'


def banner_svg(pen_draw: str, category: str, name: str, point: str, color: str) -> str:
    """Home carousel banner, 750x360: category-coloured field, copy on the left, art on a white card.

    pen_draw is draw(..., mode=CARD) output for the goods.
    """
    # Keep the layout the earlier PNG banners used: brand / category / name / selling point at x=44.
    size = 40
    while _est_width(name, size) > 356 and size > 28:
        size -= 2
    lines = [name]
    if _est_width(name, size) > 356:
        cut = max(name.rfind(" ", 2, len(name) - 2), 6)
        lines, size = [name[:cut].strip(), name[cut:].strip()], 34
    name_svg = "".join(_text(44, 214 + i * 42, line, size, 700) for i, line in enumerate(lines))
    point_y = 214 + (len(lines) - 1) * 42 + 98
    art = pen_draw.replace(
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">',
        BANNER_ART,
        1,
    ).replace("</svg>", "</g>", 1)
    soft = mix(color, "#FFFFFF", 0.08)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="750" height="360" viewBox="0 0 750 360" '
        f'font-family="{BANNER_FONT}">'
        f'<rect width="750" height="360" fill="{color}"/>'
        f'<circle cx="250" cy="-60" r="190" fill="{soft}"/><circle cx="70" cy="400" r="150" fill="{soft}"/>'
        + _text(44, 98, "办公宝", 28, 700)
        + _text(44, 144, category, 22, 400, 0.86)
        + name_svg
        + _text(44, point_y, point, 22, 400, 0.86)
        + '<rect x="420" y="30" width="300" height="300" rx="34" fill="#FFFFFF"/>'
        + art
        + "</svg>"
    )
