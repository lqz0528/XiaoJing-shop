#!/usr/bin/env python3
"""Line art of the shop's own interface, drawn the way the goods are drawn (see goods_art/):

  empty cart   shown by the cart page when there is nothing in it
  avatar       shown by the My page before login

  python3 render_ui_art.py                write both into the H5 source tree (src/static/line/)
  python3 render_ui_art.py --sheet FILE   also an HTML sheet for review

Nothing here reads the database or an image file.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from goods_art import parts as K  # noqa: E402
from goods_art.pen import W2, W3, Pen  # noqa: E402
from goods_art.render import CARD, SIZE, draw, palette, sheet_html  # noqa: E402

# Tinted like the print equipment, the first category of the shop
COLOR = "#1D4E89"
OUT = Path("/home/bruceleeu/文档/萧靖/bangongbao-mp-build/src/static/line")


def shopping_cart(p):
    """A wire basket on two wheels, empty."""
    K.shadow(p, 380)
    p.path("M236 306 L172 214 L100 214", sw=W3)                                     # handle
    p.poly([(236, 306), (616, 306), (574, 490), (270, 490)], close=True, f="white")  # basket
    p.line(292, 328, 558, 328, s="acc", sw=W3)                                      # coloured band under the rim
    for x in (326, 392, 458, 524):                                                  # the wires of the basket
        p.line(x, 350, x - 7, 468, s="ink2")
    p.line(338, 490, 332, 534, sw=W2)
    p.line(514, 490, 520, 534, sw=W2)
    for cx in (328, 524):                                                          # wheels
        p.circle(cx, 558, 30, f="white")
        p.circle(cx, 558, 7, f="acc")


def avatar(p):
    """Head and shoulders, for the My page before login."""
    p.circle(400, 286, 98, f="white")
    p.path("M236 560 C240 470 310 424 400 424 C490 424 560 470 564 560", f="white")


def empty_cart_svg() -> str:
    return draw(shopping_cart, palette(COLOR), variant=2, mode=CARD)


def avatar_svg() -> str:
    """The bust is drawn like a product and then framed by hand: the head centred, the shoulders
    running out of the picture at the bottom, so it reads as a portrait once cropped to a circle."""
    s = 1.7
    pen = Pen(palette(COLOR), tf=(s, 0, 0, s, SIZE / 2 - s * 400, 862 - s * 560))
    avatar(pen)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">'
        f'<g transform="translate({SIZE / 2 - s * 400:.1f} {862 - s * 560:.1f}) scale({s})" '
        'stroke-linecap="round" stroke-linejoin="round">' + pen.svg() + "</g></svg>"
    )


def main() -> None:
    art = {"empty-cart": empty_cart_svg(), "avatar": avatar_svg()}
    OUT.mkdir(parents=True, exist_ok=True)
    for name, svg in art.items():
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"wrote {', '.join(sorted(art))} -> {OUT}")

    if sys.argv[1:3] == ["--sheet"]:
        cells = [(name, svg) for name, svg in art.items()]
        cells.append(("avatar cropped to a circle", circle_crop(art["avatar"])))
        Path(sys.argv[3]).write_text(sheet_html(cells, 3, 250), encoding="utf-8")
        print("sheet ->", sys.argv[3])


def circle_crop(svg: str) -> str:
    """The avatar inside a hairline circle on the page's wash colour, as the My page shows it."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">'
        '<defs><clipPath id="c"><circle cx="400" cy="400" r="392"/></clipPath></defs>'
        '<circle cx="400" cy="400" r="392" fill="#f4f5f7"/>'
        f'<g clip-path="url(#c)">{svg.replace("</svg>", "", 1).split(">", 1)[1]}</g>'
        '<circle cx="400" cy="400" r="394" fill="none" stroke="#e3e6ea" stroke-width="4"/></svg>'
    )


if __name__ == "__main__":
    main()
