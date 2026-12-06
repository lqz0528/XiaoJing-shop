"""The shop's category tree and which goods belong in which category.

Single source of truth: recategorize.py writes it to the database, goods_art tints every goods by
the top-level entry it sits under, and setup_h5_home.py builds the home menu and floors from it.

Goods are given by their XJ number (XJ0012 -> 12). Second-level ids keep the numbers of the
categories they grew out of, and are assigned so that ascending id is also display order: the
backend sorts the top-level categories only.
"""
from __future__ import annotations

# id, name, two-character label for the home menu icon, colour (tints this category's goods art),
# then its second-level categories: (id, name, XJ goods numbers, "12-20" meaning XJ0012 to XJ0020)
TREE = [
    (
        "1010000000000000001",
        "打印复印",
        "文印",
        "#1D4E89",
        [
            ("1010000000000010001", "打印机", "1-11"),
            ("1010000000000010002", "扫描与印后设备", "12-20"),
            ("1010000000000010042", "硒鼓墨盒与配件", "119-127,138,195"),
            ("1010000000000010050", "纸张与装订耗材", "128-137,227"),
        ],
    ),
    (
        "1010000000000000002",
        "电脑与数码",
        "电脑",
        "#2C5282",
        [
            ("1010000000000010004", "台式机与笔记本", "21-28"),
            ("1010000000000010006", "显示器", "29-31"),
            ("1010000000000010007", "服务器与存储", "32-35"),
            ("1010000000000010013", "键鼠与桌面配件", "54-56,66-68,177-179,191-192"),
            ("1010000000000010015", "存储与扩展", "60-64,69,180-182,185"),
            ("1010000000000010051", "线材与电源", "65,184,186-190"),
        ],
    ),
    (
        "1010000000000000003",
        "办公电器",
        "电器",
        "#2B6CB0",
        [
            ("1010000000000010008", "空调取暖", "36-40"),
            ("1010000000000010009", "饮水净水", "41-43,217"),
            ("1010000000000010010", "茶水间电器", "44-48"),
            ("1010000000000010011", "空气与清洁电器", "49-53"),
        ],
    ),
    (
        "1010000000000000005",
        "网络与安防",
        "网络",
        "#2C7A7B",
        [
            ("1010000000000010018", "网络与通信设备", "70-75,81-82"),
            ("1010000000000010020", "布线材料", "76-80,183"),
            ("1010000000000010026", "视频监控", "95-97"),
            ("1010000000000010027", "门禁与安防设备", "98-103"),
        ],
    ),
    (
        "1010000000000000006",
        "会议视听",
        "会议",
        "#6B46C1",
        [
            ("1010000000000010022", "投影设备", "83-85,196-197"),
            ("1010000000000010023", "会议大屏", "86-89"),
            ("1010000000000010024", "会议音视频", "57-59,90-91,193-194,201"),
            ("1010000000000010025", "会议用品", "92-94,198-200,202-203"),
        ],
    ),
    (
        "1010000000000000008",
        "办公家具",
        "家具",
        "#9C4221",
        [
            ("1010000000000010030", "办公桌椅", "104-105,107"),
            ("1010000000000010032", "储物与工位", "106,108-110"),
        ],
    ),
    (
        "1010000000000000011",
        "办公文具",
        "文具",
        "#C05621",
        [
            ("1010000000000010044", "书写工具", "152-160"),
            ("1010000000000010052", "桌面用品", "161-165,167,175-176"),
            ("1010000000000010053", "本册与文件收纳", "168-174"),
            ("1010000000000010054", "财务用品", "139-151"),
        ],
    ),
    (
        "1010000000000000012",
        "办公日用",
        "日用",
        "#2F855A",
        [
            ("1010000000000010047", "清洁与茶水间用品", "204-216"),
            ("1010000000000010048", "安全劳保", "218-223"),
            ("1010000000000010049", "包装与快递", "166,224-226,228"),
        ],
    ),
    (
        "1010000000000000009",
        "服务与租赁",
        "服务",
        "#4A5568",
        [
            ("1010000000000010036", "设备租赁", "111-112"),
            ("1010000000000010038", "维保与 IT 服务", "113-118"),
        ],
    ),
]


def _numbers(spec: str) -> list[int]:
    out = []
    for part in spec.split(","):
        first, _, last = part.partition("-")
        out.extend(range(int(first), int(last or first) + 1))
    return out


# XJ number -> (top-level id, second-level id)
GOODS = {no: (top[0], second[0]) for top in TREE for second in top[4] for no in _numbers(second[2])}

# second-level id -> (top-level id, name)
SECOND = {second[0]: (top[0], second[1]) for top in TREE for second in top[4]}


def leaf_of(no: int) -> str:
    return GOODS[no][1]


def category() -> dict[str, tuple[str, str, str]]:
    """Top-level id -> (colour, name, short line)."""
    return {top[0]: (top[3], top[1], top[1]) for top in TREE}


def short_label() -> dict[str, str]:
    """Top-level id -> two-character label shown on the home menu icon and under it."""
    return {top[0]: top[2] for top in TREE}
