#!/usr/bin/env python3
"""Render the code-drawn goods illustrations (see goods_art/).

  render_goods_art.py check                      list goods that have no drawing of their own
  render_goods_art.py sheet  --out sheet.html    review sheet (open it, or screenshot it) [--cat 01]
  render_goods_art.py svg    --out DIR           write goods/<goods_id>.svg into DIR [--cat 01]
  render_goods_art.py banner --out DIR           write banner/h5-1..4.svg into DIR

Nothing here touches the database; goods rows are only read.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import goods_art  # noqa: E402
from goods_art.render import sheet_html  # noqa: E402

BANNERS = goods_art.BANNER_GOODS  # the four goods the home carousel shows, one per top-level category


def load_rows() -> list[dict]:
    from setup_h5_home import load_goods  # same directory; keeps the goods query in one place

    return load_goods()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    b = sub.add_parser("banner")
    b.add_argument("--out", required=True, help="directory for h5-N.svg")
    for name in ("sheet", "svg"):
        s = sub.add_parser(name)
        s.add_argument("--out", required=True, help="output .html, or a directory for svg")
        s.add_argument("--cat", help="only this top-level category, by the last two digits of its id (see goods_art/categories.py)")
        s.add_argument("--range", help="only goods numbers in this range, e.g. 119-151")
        if name == "sheet":
            s.add_argument("--cell", type=int, default=250, help="cell size in px")
            s.add_argument("--cols", type=int, default=6)
    args = ap.parse_args()

    rows = load_rows()
    if getattr(args, "cat", None):
        rows = [r for r in rows if r["top_cat"][-2:] == args.cat.zfill(2)]
    if getattr(args, "range", None):
        first, last = (int(v) for v in args.range.split("-"))
        rows = [r for r in rows if first <= goods_art.goods_no(r["goods_id"]) <= last]
    if not rows:
        sys.exit("no goods matched")

    if args.cmd == "check":
        missing = [f"{goods_art.goods_no(r['goods_id']):03d} {r['name']}" for r in rows if not goods_art.has_own_art(goods_art.goods_no(r["goods_id"]))]
        own = len(rows) - len(missing)
        print(f"{own}/{len(rows)} goods have a drawing of their own")
        if missing:
            print("missing:\n  " + "\n  ".join(missing))
        sys.exit(1 if missing else 0)

    if args.cmd == "sheet":
        cells = []
        for r in rows:
            no = goods_art.goods_no(r["goods_id"])
            state = "" if goods_art.has_own_art(no) else "  [fallback]"
            cells.append((f"{no:03d} {r['name']}{state}", goods_art.goods_svg(r)))
        Path(args.out).write_text(sheet_html(cells, args.cols, args.cell), encoding="utf-8")
        print(f"{len(cells)} cells -> {args.out}")
    elif args.cmd == "svg":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for r in rows:
            (out / f"{r['goods_id']}.svg").write_text(goods_art.goods_svg(r), encoding="utf-8")
        print(f"{len(rows)} svg -> {out}")
    elif args.cmd == "banner":
        by_no = {goods_art.goods_no(r["goods_id"]): r for r in rows}
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for i, no in enumerate(BANNERS, 1):
            (out / f"h5-{i}.svg").write_text(goods_art.banner_svg(by_no[no]), encoding="utf-8")
        print(f"{len(BANNERS)} banners -> {out}")


if __name__ == "__main__":
    main()
