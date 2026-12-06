#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Set up the 办公宝 H5 home page: goods illustrations, SKU image URLs, goods gallery and home decoration.

Every product picture is drawn in code by goods_art/ (line-art SVG): no photo is used for
goods art, and nothing is read from a font file either.
"""
from __future__ import annotations

import html
import json
import socket
import subprocess
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import goods_art

ROOT = Path("/home/bruceleeu/文档/萧靖")
LILI = ROOT / "lilishop"
UPLOAD = LILI / "data" / "uploads"
BACKUP = ROOT / "backups"
LOGDIR = ROOT / "logs"
MYSQL_BIN = Path.home() / ".local/mysql-dist/mysql-8.0.45-linux-glibc2.28-x86_64/bin/mysql"
MYSQLDUMP_BIN = MYSQL_BIN.parent / "mysqldump"
SOCKET = Path.home() / ".local/mysql-data/mysql.sock"
HOST_URL = "http://127.0.0.1:8888"
PAGE_ID = 2200000000000000002
GALLERY_ID_BASE = 2300000000000000000  # gallery row id of goods XJ0001; XJ000n gets base + n - 1
REDIS = ("127.0.0.1", 6379)  # local redis has no requirepass
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# top category id -> (colour, name, short line); the colour also tints that category's goods art
CAT_COLORS = goods_art.CATEGORY

# Home carousel: 文印 / 电脑 / 会议 / 耗材, one banner per goods (XJ number)
BANNER_GOODS = goods_art.BANNER_GOODS

# Home menu labels, drawn on the category icons and shown under them
SHORT_LABEL = goods_art.SHORT_LABEL

# Home goods floors: (category id, short tab title, one-line description). A tab may be bound to a
# top-level or to a second-level category (see goods_art/categories.py). Each tab lists 20 goods at
# a time, newest first (by falling goods number), so the 办公设备 floor is bound to the equipment
# itself: the whole of 打印复印 / 电脑与数码 / 网络与安防 would open with paper, batteries and
# barriers, and the routers and switches would end up on a second page.
FLOOR1 = [
    ("1010000000000010001", "文印", "打印机与传真机"),
    ("1010000000000010004", "电脑", "台式机与笔记本"),
    ("1010000000000000003", "电器", "空调饮水"),
    ("1010000000000010018", "网络", "路由交换通信"),
]
FLOOR2 = [
    ("1010000000000000011", "文具", "书写桌面收纳"),
    ("1010000000000000006", "会议", "投影大屏音视频"),
    ("1010000000000000012", "日用", "清洁劳保包装"),
    ("1010000000000000008", "家具", "桌椅储物"),
]


def mysql(sql: str, batch: bool = False) -> str:
    cmd = [
        str(MYSQL_BIN),
        f"--socket={SOCKET}",
        "-uroot",
        "lilishop",
        "--default-character-set=utf8mb4",
    ]
    if batch:
        cmd += ["--batch", "--raw"]
    cmd += ["-e", sql]
    r = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return r.stdout


def mysqldump(table: str, dest: Path) -> None:
    cmd = [
        str(MYSQLDUMP_BIN),
        f"--socket={SOCKET}",
        "-uroot",
        "--default-character-set=utf8mb4",
        "--single-transaction",
        "--skip-lock-tables",
        "lilishop",
        table,
    ]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8") as f:
        r = subprocess.run(cmd, check=True, stdout=f, stderr=subprocess.PIPE, text=True)
        if r.stderr:
            print("mysqldump stderr:", r.stderr)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, size, index=0)


def write_goods_art(goods: list[dict]) -> None:
    """Goods illustrations (SVG) and the home-carousel banners, all drawn by goods_art."""
    by_no = {goods_art.goods_no(g["goods_id"]): g for g in goods}
    missing = [no for no in BANNER_GOODS if no not in by_no]
    if missing:
        raise SystemExit(f"banner goods missing: {missing}")
    for g in goods:
        (UPLOAD / "goods" / f"{g['goods_id']}.svg").write_text(goods_art.goods_svg(g), encoding="utf-8")
    for i, no in enumerate(BANNER_GOODS, 1):
        (UPLOAD / "banner" / f"h5-{i}.svg").write_text(goods_art.banner_svg(by_no[no]), encoding="utf-8")
    print(f"drew {len(goods)} goods illustrations and {len(BANNER_GOODS)} banners")


def ensure_goods_gallery(goods: list[dict]) -> None:
    """Give every goods a detail-page gallery row pointing at its illustration.

    The buyer detail page takes its top picture from li_goods_gallery; a goods without a
    row there shows an empty gallery.
    """
    have = {line.split("\t")[0] for line in mysql("SELECT goods_id FROM li_goods_gallery", batch=True).splitlines()[1:]}
    todo = [str(int(g["goods_id"])) for g in goods if g["goods_id"] not in have]  # digits only, see the SQL below
    if not todo:
        print("li_goods_gallery already covers every goods")
        return
    values = ", ".join(
        f"({GALLERY_ID_BASE + int(gid) % 1000 - 1}, '办公宝', '{gid}', 1, "
        f"'{HOST_URL}/files/goods/{gid}.svg', '{HOST_URL}/files/goods/{gid}.svg', 0, '{HOST_URL}/files/goods/{gid}.svg')"
        for gid in todo
    )
    mysql(
        "INSERT INTO li_goods_gallery (id, create_by, goods_id, is_default, original, small, sort, thumbnail) "
        f"VALUES {values}"
    )
    print(f"inserted {len(todo)} li_goods_gallery rows")


def clear_goods_cache(goods: list[dict]) -> int:
    """Drop the cached goods details so the gallery above is served (RESP over a plain socket)."""
    keys = [f"{{GOODS}}_{int(g['goods_id'])}" for g in goods]
    with socket.create_connection(REDIS, timeout=5) as sock:
        request = f"*{len(keys) + 1}\r\n$3\r\nDEL\r\n" + "".join(f"${len(k.encode())}\r\n{k}\r\n" for k in keys)
        sock.sendall(request.encode())
        reply = sock.recv(1024).decode().strip()
    if not reply.startswith(":"):
        raise RuntimeError(f"redis DEL failed: {reply}")
    return int(reply[1:])


def make_category_icon(path: Path, color: str, label: str) -> None:
    w = h = 256
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((8, 8, w - 8, h - 8), 48, fill=color)
    # short label: first 2 chars, except 耗材 (2 already)
    short = label[:2]
    fnt = font(72, True)
    bbox = draw.textbbox((0, 0), short, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((w - tw) / 2, (h - th) / 2 - 8), short, font=fnt, fill="#FFFFFF")
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)


def load_goods() -> list[dict]:
    sql = (
        "SELECT g.id, "
        "(SELECT MIN(s.id) FROM li_goods_sku s WHERE s.goods_id = CAST(g.id AS CHAR)) AS sku_id, "
        "g.goods_name, g.price, IFNULL(g.selling_point,''), "
        "SUBSTRING_INDEX(g.category_path, ',', 1) AS top_cat, g.sn, g.thumbnail "
        "FROM li_goods g WHERE g.delete_flag=0 OR g.delete_flag IS NULL ORDER BY g.id"
    )
    out = mysql(sql, batch=True)
    rows = []
    lines = out.splitlines()
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) < 8:
            continue
        rows.append(
            {
                "goods_id": parts[0],
                "sku_id": parts[1],
                "name": parts[2],
                "price": parts[3],
                "point": parts[4],
                "top_cat": parts[5],
                "sn": parts[6],
                "thumbnail": parts[7],
            }
        )
    return rows


def build_page_data(goods: list[dict]) -> dict:
    by_no = {goods_art.goods_no(g["goods_id"]): g for g in goods}

    carousel = [
        {
            "img": f"{HOST_URL}/files/banner/h5-{i}.svg",
            "type": "goods",
            "id": str(by_no[no]["sku_id"]),
            "goodsId": str(by_no[no]["goods_id"]),
        }
        for i, no in enumerate(BANNER_GOODS, 1)
    ]

    menu = []
    for cid, (color, name, _desc) in CAT_COLORS.items():
        menu.append(
            {
                "img": f"{HOST_URL}/files/category/{cid}.png",
                "title": SHORT_LABEL[cid],
                "type": "category",
                "id": cid,
            }
        )

    def title_block(title: str, category_id: str) -> dict:
        return {
            "type": "title",
            "name": "标题栏",
            "options": {
                "list": [
                    {
                        "title": title,
                        "title1": "更多",
                        "color": "#1A365D",
                        "color1": "#718096",
                        "bk_color": "#FFFFFF",
                        "textAlign": "center",
                        "type": "category",
                        "id": category_id,
                    }
                ]
            },
        }

    def category_name(category_id: str) -> str:
        """Name of a top-level or a second-level category."""
        top = CAT_COLORS.get(category_id)
        return top[1] if top else goods_art.categories.SECOND[category_id][1]

    def goods_block(tabs: list[tuple[str, str, str]], last: bool = False) -> dict:
        # short tab title, full category name for the "更多" binding
        title_way = [
            {"title": title, "desc": desc, "bindCategory": {"id": cid, "name": category_name(cid)}}
            for cid, title, desc in tabs
        ]
        return {
            "type": "goods",
            "model": "goods",
            "name": "商品楼层",
            "options": {"list": [{"titleWay": title_way, "listWay": []}]},
        }

    return {
        "list": [
            {
                "type": "search",
                "name": "搜索栏",
                "options": {"list": [{"title": "搜索办公宝商品"}]},
            },
            {"type": "carousel", "name": "轮播图", "options": {"list": carousel}},
            {"type": "menu", "name": "分类导航", "options": {"list": menu}},
            title_block("办公宝 · 办公设备", "1010000000000000001"),
            goods_block(FLOOR1),
            title_block("办公宝 · 文具与日用", "1010000000000000011"),
            goods_block(FLOOR2, last=True),
        ]
    }


def main() -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    LOGDIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD / "goods").mkdir(parents=True, exist_ok=True)
    (UPLOAD / "category").mkdir(parents=True, exist_ok=True)
    (UPLOAD / "banner").mkdir(parents=True, exist_ok=True)

    # 1) backups of existing tables before any change
    mysqldump("li_page_data", BACKUP / f"li_page_data_{STAMP}.sql")
    mysqldump("li_goods_sku", BACKUP / f"li_goods_sku_{STAMP}.sql")
    mysqldump("li_goods_gallery", BACKUP / f"li_goods_gallery_{STAMP}.sql")
    # also a compact image-url snapshot
    snap = mysql(
        "SELECT id, goods_id, thumbnail, small, big FROM li_goods_sku",
        batch=True,
    )
    (BACKUP / f"li_goods_sku_images_{STAMP}.tsv").write_text(snap, encoding="utf-8")
    print("backups written to", BACKUP)

    goods = load_goods()
    if len(goods) != 228:
        raise SystemExit(f"expected 228 goods, got {len(goods)}")

    # 2) generate images (write_goods_art also checks that the banner goods exist)
    for cid, (color, _name, _desc) in CAT_COLORS.items():
        make_category_icon(UPLOAD / "category" / f"{cid}.png", color, SHORT_LABEL[cid])
    print(f"generated {len(CAT_COLORS)} category icons")
    # icons of categories that are no longer top-level are not shown anywhere any more
    for png in (UPLOAD / "category").glob("*.png"):
        if png.stem not in CAT_COLORS:
            png.unlink()
            print("removed category icon of a retired category:", png.name)
    write_goods_art(goods)

    # cleanup probes
    for p in (UPLOAD / "goods").glob("_probe.*"):
        p.unlink()

    # 3) fix SKU image URLs that pointed at the wrong goods file (keep .svg to match li_goods)
    mysql(
        "UPDATE li_goods_sku "
        "SET thumbnail = CONCAT('http://127.0.0.1:8888/files/goods/', goods_id, '.svg'), "
        "    small = CONCAT('http://127.0.0.1:8888/files/goods/', goods_id, '.svg'), "
        "    big = CONCAT('http://127.0.0.1:8888/files/goods/', goods_id, '.svg') "
        "WHERE thumbnail NOT LIKE CONCAT('%', goods_id, '.%') "
        "   OR small NOT LIKE CONCAT('%', goods_id, '.%') "
        "   OR IFNULL(big,'') NOT LIKE CONCAT('%', goods_id, '.%')"
    )
    chk = mysql(
        "SELECT "
        "SUM(thumbnail LIKE CONCAT('%', goods_id, '.%')) AS ok, "
        "SUM(thumbnail NOT LIKE CONCAT('%', goods_id, '.%')) AS bad, "
        "COUNT(*) AS total FROM li_goods_sku",
        batch=True,
    )
    print("sku image url check:\n", chk)

    # 3b) detail-page gallery for every goods, then drop the cached details that predate it
    ensure_goods_gallery(goods)
    print(f"cleared {clear_goods_cache(goods)} cached goods details")

    # 4) insert or update H5 INDEX page (only this new id)
    page = build_page_data(goods)
    payload = json.dumps(page, ensure_ascii=False, separators=(",", ":"))
    json_backup = BACKUP / f"h5_index_page_data_{STAMP}.json"
    json_backup.write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")

    exists = mysql(f"SELECT COUNT(*) FROM li_page_data WHERE id={PAGE_ID}", batch=True).splitlines()[-1].strip()
    # Escape for SQL string literal
    escaped = payload.replace("\\", "\\\\").replace("'", "\\'")
    if exists != "0":
        mysql(
            "UPDATE li_page_data SET "
            f"page_data='{escaped}', page_show='OPEN', page_type='INDEX', "
            "page_client_type='H5', name='办公宝移动端首页', delete_flag=0, "
            "update_time=NOW(6), update_by='办公宝' "
            f"WHERE id={PAGE_ID}"
        )
        print(f"updated existing H5 page_data id={PAGE_ID}")
    else:
        mysql(
            "INSERT INTO li_page_data "
            "(id, create_by, create_time, delete_flag, update_by, update_time, "
            " name, num, page_client_type, page_data, page_show, page_type) VALUES ("
            f"{PAGE_ID}, '办公宝', NOW(6), 0, '办公宝', NOW(6), "
            f"'办公宝移动端首页', NULL, 'H5', '{escaped}', 'OPEN', 'INDEX')"
        )
        print(f"inserted H5 page_data id={PAGE_ID}")

    meta = mysql(
        "SELECT id, page_type, page_client_type, page_show, name, "
        "CHAR_LENGTH(page_data) AS data_len, delete_flag FROM li_page_data",
        batch=True,
    )
    print("li_page_data rows:\n", meta)
    print("json backup:", json_backup)


if __name__ == "__main__":
    main()
