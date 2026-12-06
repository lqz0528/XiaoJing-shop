#!/usr/bin/env python3
"""Static checks of the compiled WeChat mini-program package (mp-weixin).

WeChat DevTools is not installed on this machine, so nothing here runs the mini-program. This
checks what can be checked without it, straight on the built files:

  every page has its files, and every used component resolves inside the package
  every "/static/..." reference points at a file that is in the package
  every wxml is balanced, every wxss parses and carries no H5-only selector
  the tab bar icons exist and are under WeChat's 40 KB, and no package is over 2 MB
  the themed pages are built from the theme's classes and colours
  no tool state of this workspace (.mimosa, .v2c) ended up in the package

It checks dist/build/mp-weixin-new when that directory exists (the build-beside-then-swap flow),
otherwise dist/build/mp-weixin, and compares the page list with the other directory when present.

python3 scripts/check_mp_weixin.py        exit status 0 = no problem found
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

BUILD = Path("/home/bruceleeu/文档/萧靖/bangongbao-mp-build/dist/build")
CANDIDATE = BUILD / "mp-weixin-new"
LIVE = BUILD / "mp-weixin"
LIMIT = 2 * 1024 * 1024  # WeChat: no single package (main or sub) may exceed 2 MB

THEMED_PAGES = {
    "pages/tabbar/category/category": r"ln-tab|ln-sec-head|ln-grid|ln-cell",
    "pages/tabbar/cart/cartList": r"empty-art|store-line|total-price|settlement|goods-row",
    "pages/tabbar/user/my": r"ln-head|ln-stats|ln-orders|ln-order-icon",
    "pages/product/goods": r"ln-head|ln-rows|ln-row|ln-bar|ln-links|ln-btns",
}
INK = ("#1b2430", "#76808f", "#e3e6ea")
# References to pictures that the upstream project never shipped (live, bargain, pay pages); not ours.
KNOWN_MISSING = ("/static/live.gif", "/static/help-bargain.png", "/static/pay.png")
# H5-only selectors in pages that were not restyled (the IM pages): harmless there, reported as a note.
KNOWN_H5_ONLY = ("uni-page-head",)

problems: list[str] = []
notes: list[str] = []


def files_under(root: Path) -> list[Path]:
    out = []
    for dirpath, _dirs, names in os.walk(root):
        out += [Path(dirpath) / name for name in names]
    return sorted(out)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def rel(root: Path, p: Path) -> str:
    return p.relative_to(root).as_posix()


TAG = re.compile(r"<(/?)([a-zA-Z][\w:.-]*)")


def split_tags(text: str):
    """Yield (closing, tag, selfclosing, line). An attribute value may hold {{ a > b }}, so a tag
    ends at the first ">" outside quotes."""
    i, n = 0, len(text)
    while True:
        lt = text.find("<", i)
        if lt < 0:
            return
        m = TAG.match(text, lt)
        if not m:  # a "<" inside text or an expression
            i = lt + 1
            continue
        closing, tag = m.group(1) == "/", m.group(2)
        j, quote, selfclosing = m.end(), "", False
        while j < n:
            ch = text[j]
            if quote:
                if ch == quote:
                    quote = ""
            elif ch in "\"'":
                quote = ch
            elif ch == ">":
                selfclosing = text[j - 1] == "/"
                break
            j += 1
        yield closing, tag, selfclosing, text.count("\n", 0, lt) + 1
        i = j + 1


def check_wxml(p: Path, root: Path) -> None:
    stack: list[tuple[str, int]] = []
    for closing, tag, _selfclosing, line in split_tags(read(p)):
        if closing:
            if not stack or stack[-1][0] != tag:
                problems.append(f"{rel(root, p)}:{line}: </{tag}> closes {stack[-1][0] if stack else 'nothing'}")
                for k in range(len(stack) - 1, -1, -1):  # resynchronise on the nearest match
                    if stack[k][0] == tag:
                        del stack[k:]
                        break
            else:
                stack.pop()
        elif not _selfclosing:
            stack.append((tag, line))
    for tag, line in stack:
        problems.append(f"{rel(root, p)}:{line}: <{tag}> never closed")


# Selectors that only exist in the H5 DOM. uni.scss's own ".uni-tabbar .uni-tabbar__icon" is inlined
# into every wxss by uni-app on every platform, so it is expected and left out.
H5_ONLY = re.compile(r"(?:^|[\s,>+~])(?:\*|body|html|:root)(?=[\s.{:#>+~]|$)|(?<![\w.-])uni-[a-z]+(?:-[a-z]+)*|::v-deep|>>>")
EXPECTED = re.compile(r"\.uni-tabbar \.uni-tabbar__icon")


def check_wxss(p: Path, root: Path) -> None:
    text = read(p)
    if text.count("{") != text.count("}"):
        problems.append(f"{rel(root, p)}: unbalanced braces ({text.count('{')} vs {text.count('}')})")
    for raw in re.findall(r"([^{}]*)\{", text):
        sel = EXPECTED.sub(" ", raw.strip())
        if not sel or sel.startswith("@"):
            continue
        hit = H5_ONLY.search(sel)
        if hit and hit.group(0) not in KNOWN_H5_ONLY:
            problems.append(f"{rel(root, p)}: H5-only selector in wxss: {hit.group(0)!r} in {raw.strip()[:90]!r}")
        elif hit:
            notes.append(f"{rel(root, p)}: upstream H5-only selector, does nothing on mp-weixin: {raw.strip()[:60]!r}")
    # a page selector inside a scoped block gets the scope class appended and then matches nothing
    dead = [re.sub(r"\.data-v-[0-9a-f]+", "", d) for d in re.findall(r"(?:^|})(page[^{]*\.data-v-[0-9a-f]+)\{", text)]
    for d in dead:
        notes.append(f"{rel(root, p)}: page rule inside a scoped block does nothing on mp-weixin: {d[:70]!r}")


def check(root: Path, other: Path | None) -> None:
    app = json.loads(read(root / "app.json"))
    pages: list[str] = list(app["pages"])
    sub_roots = [sub["root"] for sub in app.get("subPackages", [])]
    for sub in app.get("subPackages", []):
        pages += [f"{sub['root']}/{name}" for name in sub["pages"]]

    for page in pages:
        for ext in (".js", ".json", ".wxml"):
            if not (root / (page + ext)).is_file():
                problems.append(f"page {page} is missing {ext}")  # a page without styles has no .wxss

    for p in files_under(root):
        if p.suffix != ".json":
            continue
        try:
            data = json.loads(read(p))
        except json.JSONDecodeError as e:
            problems.append(f"{rel(root, p)}: invalid JSON ({e})")
            continue
        for name, target in (data.get("usingComponents") or {}).items():
            if target.startswith("plugin://"):
                continue
            base = root / target.lstrip("/")
            if not base.with_suffix(".js").is_file() or not base.with_suffix(".wxml").is_file():
                problems.append(f"{rel(root, p)}: component {name} -> {target} not found in the package")

    for p in files_under(root):
        if p.suffix not in (".wxml", ".js", ".json", ".wxss"):
            continue
        for ref in sorted(set(re.findall(r"/static/[\w\-./@]+", read(p)))):
            if ref.endswith(("/", ".", "_")) or ref in KNOWN_MISSING or ref.startswith("/static/logo-title"):
                continue  # assembled at run time, never shipped upstream, or found inside another path
            if not (root / ref.lstrip("/")).is_file():
                problems.append(f"{rel(root, p)}: references missing {ref}")
        if p.suffix == ".wxml":
            check_wxml(p, root)
        elif p.suffix == ".wxss":
            check_wxss(p, root)

    stray = [rel(root, p) for p in files_under(root) if "/.mimosa/" in rel(root, p) or "/.v2c/" in rel(root, p)]
    if stray:
        problems.append(f"tool state copied into the package: {stray[:5]}")

    tab = app.get("tabBar") or {}
    print(f"tabBar: color {tab.get('color')}  selectedColor {tab.get('selectedColor')}  borderStyle {tab.get('borderStyle')}")
    for item in tab.get("list", []):
        icons = []
        for key in ("iconPath", "selectedIconPath"):
            f = root / item[key]
            if not f.is_file():
                problems.append(f"tabBar {item.get('text')}: missing {item[key]}")
            elif f.stat().st_size > 40 * 1024:
                problems.append(f"tabBar {item.get('text')}: {item[key]} is over WeChat's 40 KB limit")
            icons.append(f"{item[key]} ({f.stat().st_size // 1024} KB)" if f.is_file() else item[key])
        print(f"   {item['text']}  {item['pagePath']}  {icons[0]}  {icons[1]}")

    for page, marker in THEMED_PAGES.items():
        wxss, wxml = root / (page + ".wxss"), root / (page + ".wxml")
        css = read(wxss) if wxss.is_file() else ""
        markup = read(wxml) if wxml.is_file() else ""
        classes = sorted(set(re.findall(marker, markup)))
        styled = [c for c in classes if re.search(r"\." + re.escape(c) + r"(?![\w-])", css)]
        colours = [c for c in INK if c in css]
        print(f"theme {page}: {len(classes)} theme classes in wxml ({len(styled)} styled), colours {colours}")
        if not classes or len(styled) != len(classes) or len(colours) < 2:
            problems.append(f"{page} does not look themed (classes {classes}, styled {styled}, colours {colours})")

    all_files = files_under(root)
    sizes: dict[str, int] = {}
    for p in all_files:
        r = rel(root, p)
        owner = next((s for s in sub_roots if r.startswith(s + "/")), "(main)")
        sizes[owner] = sizes.get(owner, 0) + p.stat().st_size
    print(f"size: {sum(sizes.values()) / 1024:.0f} KB in {len(all_files)} files, {len(pages)} pages")
    for owner, size in sorted(sizes.items(), key=lambda kv: -kv[1]):
        print(f"   {size / 1024:8.0f} KB  {owner}" + ("  OVER 2 MB" if size > LIMIT else ""))
        if size > LIMIT:
            problems.append(f"package {owner} is over 2 MB ({size} bytes)")

    if other is not None and (other / "app.json").is_file():
        old = json.loads(read(other / "app.json"))
        old_pages = list(old["pages"]) + [f"{s['root']}/{n}" for s in old.get("subPackages", []) for n in s["pages"]]
        if old_pages == pages:
            print(f"page list: identical to {other.name} ({len(pages)} pages)")
        else:
            for gone in sorted(set(old_pages) - set(pages)):
                problems.append(f"page disappeared compared with {other.name}: {gone}")
            for added in sorted(set(pages) - set(old_pages)):
                notes.append(f"new page compared with {other.name}: {added}")


def main() -> int:
    root = CANDIDATE if (CANDIDATE / "app.json").is_file() else LIVE
    other = LIVE if root == CANDIDATE else (CANDIDATE if (CANDIDATE / "app.json").is_file() else None)
    print(f"checking {root}\n")
    check(root, other)
    print()
    for n in notes:
        print("note    " + n)
    for p in problems:
        print("PROBLEM " + p)
    print(f"\n{len(problems)} problem(s), {len(notes)} note(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
