#!/usr/bin/env python3
"""Tab bar icons of the H5 app, drawn as line icons with PIL. Nothing is read from disk.

  python3 render_tabbar_icons.py      write static/tabbar/{home,category,cart,mine}.png
                                      and the selected variants {..}-s.png

Idle icons are grey and selected ones ink and a little heavier, to go with the line-minimal theme
of the goods detail, category, cart and My pages.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path("/home/bruceleeu/文档/萧靖/bangongbao-mp-build/src/static/tabbar")
SIZE = 96  # px; the tab bar shows an icon at 24 pt
SS = 4  # everything is drawn this many times larger and reduced again, for smooth lines
IDLE = (118, 128, 143, 255)  # #76808f
SELECTED = (27, 36, 48, 255)  # #1b2430
IDLE_WIDTH = 5
SELECTED_WIDTH = 6


def home(line, rect, _circle, _arc, _fill):
    line([(12, 47), (48, 16), (84, 47)])  # roof
    rect((23, 45, 73, 81))  # body
    rect((41, 60, 55, 81))  # door


def category(line, rect, _circle, _arc, _fill):
    for x0, y0 in ((15, 15), (53, 15), (15, 53), (53, 53)):
        rect((x0, y0, x0 + 28, y0 + 28), 7)


def cart(line, _rect, _circle, _arc, fill):
    line([(8, 12), (20, 12), (31, 62)])  # handle
    line([(23, 28), (84, 28), (69, 62), (31, 62)])  # basket
    fill(38, 80, 6)
    fill(62, 80, 6)


def mine(line, _rect, circle, arc, _fill):
    circle(48, 33, 16)  # head
    arc((14, 50, 82, 118), 180, 360)  # shoulders


SHAPES = {"home": home, "category": category, "cart": cart, "mine": mine}


def icon(shape, color: tuple, width: int) -> Image.Image:
    img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = width * SS

    def line(points):
        d.line([(x * SS, y * SS) for x, y in points], fill=color, width=w, joint="curve")

    def rect(box, radius=0):
        box = tuple(v * SS for v in box)
        if radius:
            d.rounded_rectangle(box, radius=radius * SS, outline=color, width=w)
        else:
            d.rectangle(box, outline=color, width=w)

    def circle(cx, cy, r):
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], outline=color, width=w)

    def arc(box, a0, a1):
        d.arc(tuple(v * SS for v in box), start=a0, end=a1, fill=color, width=w)

    def fill(cx, cy, r):
        d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=color)

    shape(line, rect, circle, arc, fill)
    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, shape in SHAPES.items():
        icon(shape, IDLE, IDLE_WIDTH).save(OUT / f"{name}.png", optimize=True)
        icon(shape, SELECTED, SELECTED_WIDTH).save(OUT / f"{name}-s.png", optimize=True)
    print(f"wrote {len(SHAPES) * 2} icons ({SIZE}x{SIZE}) -> {OUT}")


if __name__ == "__main__":
    main()
