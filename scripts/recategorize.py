#!/usr/bin/env python3
"""Put the category tree in goods_art/categories.py into the database, with every goods in its place.

  python3 scripts/recategorize.py           dry run: show what would change, write nothing
  python3 scripts/recategorize.py --apply   snapshot the old state into backups/, write, drop the server caches

A category that is not in the tree is not destroyed, only flagged as deleted (delete_flag = 1).
After applying, run setup_h5_home.py: it redraws the goods art with the new category tints and
rebuilds the home page.
"""
from __future__ import annotations

import json
import socket
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import goods_art  # noqa: E402
from goods_art import categories  # noqa: E402
from setup_h5_home import BACKUP, REDIS, mysql  # noqa: E402


def rows(sql: str) -> list[dict]:
    """Rows of a query as dicts (the mysql client runs in batch mode: tab-separated, first line = column names)."""
    lines = mysql(sql, batch=True).splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"))) for line in lines[1:] if line.strip()]


def load() -> dict:
    """What the database holds now: categories, goods with their category path, skus with theirs."""
    return {
        "categories": rows(
            "SELECT id, parent_id, level, sort_order, name, delete_flag + 0 AS deleted FROM li_category ORDER BY id"
        ),
        "goods": rows(
            "SELECT id, goods_name, category_path FROM li_goods WHERE delete_flag = 0 OR delete_flag IS NULL ORDER BY id"
        ),
        "skus": rows(
            "SELECT s.id, s.goods_id, s.category_path FROM li_goods_sku s "
            "JOIN li_goods g ON g.id = CAST(s.goods_id AS UNSIGNED) "
            "WHERE s.delete_flag = 0 OR s.delete_flag IS NULL ORDER BY s.id"
        ),
    }


def desired() -> dict[str, dict]:
    """Category id -> the row the tree wants."""
    out = {}
    for sort, top in enumerate(categories.TREE, 1):
        out[top[0]] = {"parent_id": "0", "level": 0, "sort_order": sort, "name": top[1]}
        for sub_sort, second in enumerate(top[4], 1):
            out[second[0]] = {"parent_id": top[0], "level": 1, "sort_order": sub_sort, "name": second[1]}
    return out


def plan(state: dict) -> dict:
    """Everything that differs between the database and the tree."""
    want = desired()
    have = {c["id"]: c for c in state["categories"]}
    insert, update, retire = [], [], []
    for cid, row in want.items():
        old = have.get(cid)
        if old is None:
            insert.append((cid, row))
        elif (
            old["parent_id"],
            int(old["level"]),
            int(old["sort_order"]),
            old["name"],
            int(old["deleted"]),
        ) != (row["parent_id"], row["level"], row["sort_order"], row["name"], 0):
            update.append((cid, row, old))
    for old in state["categories"]:
        if old["id"] not in want and int(old["deleted"]) == 0:
            retire.append(old)

    ids = {g["id"] for g in state["goods"]}
    for no in categories.GOODS:
        if str(goods_art.GOODS_ID_BASE + no) not in ids:
            raise SystemExit(f"XJ{no:03d} is in the tree but there is no such goods")
    where = {}  # goods id -> the path the tree gives it
    moves = []
    for g in state["goods"]:
        no = goods_art.goods_no(g["id"])
        if no not in categories.GOODS:
            raise SystemExit(f"goods XJ{no:03d} {g['goods_name']} is not in any category")
        top, leaf = categories.GOODS[no]
        where[g["id"]] = f"{top},{leaf}"
        if g["category_path"] != where[g["id"]]:
            moves.append((g, where[g["id"]]))
    sku_moves = [(s, where[s["goods_id"]]) for s in state["skus"] if s["category_path"] != where[s["goods_id"]]]
    return {"insert": insert, "update": update, "retire": retire, "moves": moves, "sku_moves": sku_moves}


def xj(no: int) -> str:
    return str(goods_art.GOODS_ID_BASE + no)


def show(state: dict, p: dict, list_moves: bool) -> None:
    have = {c["id"]: c for c in state["categories"]}
    top_before = {g["id"]: g["category_path"].split(",")[0] for g in state["goods"]}

    print("tree (★ new category, ← earlier name, † retired):")
    for top in categories.TREE:
        old = have.get(top[0])
        note = " ★" if old is None else f" ← {old['name']}" if old["name"] != top[1] else ""
        members = [no for no, (t, _) in categories.GOODS.items() if t == top[0]]
        foreign = sum(1 for no in members if top_before.get(xj(no), top[0]) != top[0])
        print(f"  {top[1]}{note}   {len(members)} 件" + (f"，其中 {foreign} 件从别的一级分类移入" if foreign else ""))
        for second in top[4]:
            old2 = have.get(second[0])
            renamed = old2 is not None and (old2["name"] != second[1] or old2["parent_id"] != top[0])
            note2 = " ★" if old2 is None else f" ← {have[old2['parent_id']]['name']} / {old2['name']}" if renamed else ""
            count = sum(1 for _, leaf in categories.GOODS.values() if leaf == second[0])
            print(f"      {second[1]}{note2}   {count} 件")
    for old in p["retire"]:
        parent = "" if old["parent_id"] == "0" else have[old["parent_id"]]["name"] + " / "
        print(f"  † {parent}{old['name']}")
    print(
        f"categories: {len(p['insert'])} new, {len(p['update'])} renamed or moved, {len(p['retire'])} retired; "
        f"goods changing category: {len(p['moves'])} of {len(state['goods'])}, skus: {len(p['sku_moves'])}"
    )
    if list_moves:
        for g, path in p["moves"]:
            print(f"    XJ{goods_art.goods_no(g['id']):03d} {g['goods_name']}: {g['category_path']} -> {path}")


def sql_text(text: str) -> str:
    return "'" + text.replace("\\", "\\\\").replace("'", "\\'") + "'"


def statements(p: dict) -> str:
    out = ["START TRANSACTION"]
    for cid, row in p["insert"]:
        out.append(
            "INSERT INTO li_category (id, create_by, create_time, delete_flag, commission_rate, image, level, name, "
            "parent_id, sort_order, support_channel) VALUES ("
            f"{int(cid)}, '办公宝', NOW(6), 0, 5.00, NULL, {row['level']}, {sql_text(row['name'])}, "
            f"{int(row['parent_id'])}, {row['sort_order']}, 0)"
        )
    for cid, row, _old in p["update"]:
        out.append(
            "UPDATE li_category SET "
            f"parent_id = {int(row['parent_id'])}, level = {row['level']}, sort_order = {row['sort_order']}, "
            f"name = {sql_text(row['name'])}, delete_flag = 0, update_by = '办公宝', update_time = NOW(6) "
            f"WHERE id = {int(cid)}"
        )
    for old in p["retire"]:
        out.append(f"UPDATE li_category SET delete_flag = 1, update_by = '办公宝', update_time = NOW(6) WHERE id = {int(old['id'])}")
    for g, path in p["moves"]:
        # one statement moves the goods and its skus together
        out.append(
            "UPDATE li_goods g JOIN li_goods_sku s ON s.goods_id = CAST(g.id AS CHAR) "
            f"SET g.category_path = '{path}', s.category_path = '{path}' WHERE g.id = {int(g['id'])}"
        )
    out.append("COMMIT")
    return ";\n".join(out) + ";"


def drop_caches(state: dict) -> int:
    """Drop what the server cached about the old categories and paths (RESP over a plain socket)."""
    keys = ["{CATEGORY}_", "{CATEGORY_ARRAY}_"]
    keys += [f"{{GOODS}}_{int(g['id'])}" for g in state["goods"]]
    keys += [f"{{GOODS_SKU}}_{int(s['id'])}" for s in state["skus"]]
    removed = 0
    with socket.create_connection(REDIS, timeout=5) as sock:
        for i in range(0, len(keys), 100):
            chunk = keys[i : i + 100]
            request = f"*{len(chunk) + 1}\r\n$3\r\nDEL\r\n" + "".join(f"${len(k)}\r\n{k}\r\n" for k in chunk)
            sock.sendall(request.encode())
            reply = sock.recv(1024).decode().strip()
            if not reply.startswith(":"):
                raise RuntimeError(f"redis DEL failed: {reply}")
            removed += int(reply[1:])
    return removed


def size(p: dict) -> int:
    return len(p["insert"]) + len(p["update"]) + len(p["retire"]) + len(p["moves"]) + len(p["sku_moves"])


def main() -> None:
    args = sys.argv[1:]
    if args not in ([], ["--apply"], ["--list"], ["--list", "--apply"]):
        raise SystemExit(__doc__)
    apply = "--apply" in args

    state = load()
    p = plan(state)
    show(state, p, "--list" in args)
    if not apply:
        print("\ndry run, nothing was written (add --apply to write, --list to also list every goods that moves)")
        return
    if not size(p):
        print("\nnothing to do, the database already matches the tree")
        return

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    snapshot = BACKUP / f"categorize_before_{stamp}.json"
    snapshot.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nold state saved to", snapshot)
    try:
        mysql(statements(p))
    except Exception as e:  # show what the database refused
        raise SystemExit(f"database error: {getattr(e, 'stderr', e)}")
    print(f"dropped {drop_caches(state)} cached entries")

    left = size(plan(load()))
    print("the database now matches the tree" if not left else f"WARNING: {left} differences are left, run the dry run again")


if __name__ == "__main__":
    main()
