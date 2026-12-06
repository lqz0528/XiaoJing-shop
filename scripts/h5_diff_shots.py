#!/usr/bin/env python3
"""Pixel comparison of two folders of pictures taken with scripts/h5_shot.js (same names, same
emulation), e.g. the H5 bundle before and after a change:

  node scripts/h5_shot.js old category=http://127.0.0.1:8002/#/pages/tabbar/category/category
  node scripts/h5_shot.js new category=http://127.0.0.1:8001/#/pages/tabbar/category/category
  python3 scripts/h5_diff_shots.py old new

A pixel counts as different when it moved by more than 24 (of 255) in any channel, so anti-aliasing
noise is ignored. Exit status 1 when any picture has more than 0.2 % of its pixels changed.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path("/home/bruceleeu/.cache/xj-shots")
NAME_OK = re.compile(r"^[a-z0-9_-]{1,60}$")
TOLERANCE = 0.002


def folder(name: str) -> Path:
    """Only an existing folder directly below ROOT is read."""
    if not NAME_OK.match(name):
        raise SystemExit(f"refused folder name {name!r}")
    path = (ROOT / name).resolve()
    if path.parent != ROOT:
        raise SystemExit(f"refused {path}")
    return path


def main() -> int:
    before, after = folder(sys.argv[1]), folder(sys.argv[2])
    worst = 0.0
    for new in sorted(after.glob("*.png")):
        old = before / new.name
        if not old.is_file():
            print(f"{new.name}: no counterpart in {before.name}/")
            worst = max(worst, TOLERANCE + 1)
            continue
        a, b = Image.open(old).convert("RGB"), Image.open(new).convert("RGB")
        if a.size != b.size:
            print(f"{new.name}: size differs {a.size} vs {b.size}")
            worst = max(worst, TOLERANCE + 1)
            continue
        diff = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
        box = diff.getbbox()
        changed = sum(1 for v in diff.getdata() if v) if box else 0
        share = changed / (a.size[0] * a.size[1])
        print(f"{new.name}: {changed:7d} px differ ({share:.3%})" + (f"  bbox {box}" if box else "  identical"))
        worst = max(worst, share)
    print(f"largest change {worst:.3%} (limit {TOLERANCE:.1%})")
    return 1 if worst > TOLERANCE else 0


if __name__ == "__main__":
    sys.exit(main())
