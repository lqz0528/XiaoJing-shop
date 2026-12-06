"""Code-drawn line art for the 办公宝 goods images (no image files or fonts are read).

goods_svg(row) returns an 800x800 SVG for one goods row (keys: goods_id, name, point, top_cat);
banner_svg(row) returns the 750x360 home-carousel banner for it.
"""
from __future__ import annotations

from . import catalog
from . import categories
from .render import CARD, TILE, banner_svg as compose_banner, draw, palette

GOODS_ID_BASE = 1020000000000000000

# Home carousel, one banner per goods (XJ number), each from another top-level category:
# 打印复印 / 电脑与数码 / 会议视听 / 办公文具
BANNER_GOODS = (1, 21, 83, 175)

# Two-character label on each home menu icon and under it
SHORT_LABEL = categories.short_label()

# Top category id -> (colour, name, short line). The colours are the ones the home menu icons use.
CATEGORY = categories.category()


def goods_no(goods_id: str) -> int:
    """XJ number of a goods id: 1020000000000000019 -> 19."""
    return int(goods_id) - GOODS_ID_BASE


def has_own_art(no: int) -> bool:
    return no in catalog.ART


def goods_svg(row: dict) -> str:
    no = goods_no(row["goods_id"])
    fn = catalog.art_for(no, row["name"])
    return draw(fn, palette(CATEGORY[row["top_cat"]][0]), variant=no, mode=TILE)


def banner_svg(row: dict) -> str:
    no = goods_no(row["goods_id"])
    color, category, _ = CATEGORY[row["top_cat"]]
    art = draw(catalog.art_for(no, row["name"]), palette(color), variant=no, mode=CARD)
    return compose_banner(art, category, row["name"], row.get("point", ""), color)


__all__ = ["BANNER_GOODS", "CATEGORY", "SHORT_LABEL", "goods_no", "goods_svg", "has_own_art", "palette"]
