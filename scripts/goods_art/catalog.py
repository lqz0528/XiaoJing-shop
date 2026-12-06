"""Which drawing each goods gets, keyed by the goods number (XJ0001 -> 1).

Keep one entry per goods so every product has art of its own; goods added later and not
listed here fall back to KEYWORDS below, then to unknown().
"""
from __future__ import annotations

from functools import partial

from . import cat_appliance as B
from . import cat_furniture as F
from . import cat_meeting as M
from . import cat_network as N
from . import cat_paper as P
from . import cat_pc as C
from . import cat_peripheral as D
from . import cat_print as A
from . import cat_security as S
from . import cat_service as V
from . import cat_stationery as T
from . import cat_supplies as U
from .pen import W3
from . import parts as K


def unknown(p):
    """Fallback for goods without their own drawing: a sealed parcel."""
    K.shadow(p, 330)
    K.box3(p, 250, 400, 300, 200, d=50, dy=34, r=12)
    p.poly([(250, 400), (300, 366), (650, 366), (600, 400)], close=True, f="acc")
    p.poly([(384, 400), (416, 400), (416, 600), (384, 600)], close=True, f="acc")
    p.line(300, 470, 350, 470, s="ink2", sw=W3)
    p.line(300, 500, 330, 500, s="ink2", sw=W3)


ART = {
    # 01 文印设备
    1: A.laser_printer,
    2: A.mfp,
    3: partial(A.mfp, color=True),
    4: A.copier_floor,
    5: partial(A.copier_floor, color=True),
    6: A.printer_dotmatrix,
    7: A.printer_portable,
    8: A.label_printer,
    9: A.label_printer_pro,
    10: A.plotter,
    11: A.fax,
    12: A.scanner_sheetfed,
    13: A.scanner_flatbed,
    14: A.doc_camera,
    15: A.shredder,
    16: A.binder_thermal,
    17: A.binder_rivet,
    18: A.laminator,
    19: A.paper_cutter,
    20: A.binder_perfect,
    # 02 电脑与终端
    21: C.desktop_pc,
    22: partial(C.desktop_pc, glass=True),
    23: C.aio_pc,
    24: C.mini_pc,
    25: C.workstation_tower,
    26: C.laptop,
    27: partial(C.laptop, build="thin"),
    28: partial(C.laptop, build="rugged"),
    29: partial(C.monitor, w=300, show="doc"),
    30: partial(C.monitor, w=340, show="chart"),
    31: partial(C.monitor, w=380, show="color"),
    32: C.server_tower,
    33: C.server_rack,
    34: C.nas,
    35: C.thin_client,
    # 03 办公电器
    36: B.ac_wall,
    37: B.ac_cabinet,
    38: B.ac_outdoor,
    39: B.fan,
    40: B.heater,
    41: B.water_dispenser,
    42: B.purifier,
    43: B.water_boiler,
    44: B.microwave,
    45: B.fridge,
    46: B.kettle,
    47: B.coffee_machine,
    48: B.sterilizer,
    49: B.air_purifier,
    50: B.humidifier,
    51: B.fresh_air,
    52: B.vacuum,
    53: B.hand_dryer,
    # 04 外设与配件
    54: D.keyboard_mouse_set,
    55: D.keyboard_mech,
    56: D.mousepad,
    57: D.webcam,
    58: D.speakerphone,
    59: D.headset,
    60: D.usb_drive,
    61: D.portable_hdd,
    62: D.portable_ssd,
    63: D.dock,
    64: D.kvm_switch,
    65: D.power_strip,
    66: D.monitor_arm,
    67: D.laptop_stand,
    68: D.cleaning_kit,
    69: D.hdd_dock,
    # 05 网络与通信
    70: N.router,
    71: N.switch_24,
    72: N.switch_poe,
    73: N.ap_ceiling,
    74: N.ac_controller,
    75: N.firewall,
    76: N.rack_cabinet,
    77: N.cable_box,
    78: N.wall_plate,
    79: N.rj45_plug,
    80: N.sfp_module,
    81: N.desk_phone,
    82: N.walkie_talkie,
    # 06 会议与显示
    83: M.projector,
    84: partial(M.projector, laser=True),
    85: M.projection_screen,
    86: partial(M.flat_panel, w=440),
    87: partial(M.flat_panel, w=520),
    88: M.tv,
    89: M.led_wall,
    90: M.audio_system,
    91: M.vc_terminal,
    92: M.eink_nameplate,
    93: M.presenter_pen,
    94: M.whiteboard,
    # 07 安防与门禁
    95: S.ip_camera,
    96: S.nvr,
    97: S.surveillance_hdd,
    98: S.access_controller,
    99: S.attendance_machine,
    100: S.visitor_kiosk,
    101: S.alarm_host,
    102: S.safe,
    103: S.barrier_gate,
    # 08 办公家具
    104: F.desk,
    105: F.office_chair,
    106: F.filing_cabinet,
    107: F.conference_table,
    108: F.cubicle,
    109: F.sofa_set,
    110: F.storage_rack,
    # 09 服务与租赁
    111: V.svc_copier_rental,
    112: V.svc_pc_rental,
    113: V.svc_print_pay,
    114: V.svc_maintenance,
    115: V.svc_it_ops,
    116: V.svc_consumables,
    117: V.svc_cabling,
    118: V.svc_recycle,
    # 10 耗材: print consumables, paper, accounting supplies
    119: P.toner_cartridge,
    120: partial(P.toner_cartridge, color=True),
    121: P.ink_cartridge,
    122: P.toner_bottle,
    123: P.waste_toner_box,
    124: P.drum_unit,
    125: P.fuser,
    126: P.pickup_roller,
    127: P.ribbon_cartridge,
    128: P.paper_ream,
    129: partial(P.paper_ream, w=430),
    130: P.colored_paper,
    131: P.photo_paper,
    132: P.thermal_roll,
    133: P.label_sheet,
    134: P.binding_coil,
    135: P.thermal_cover,
    136: P.laminating_pouch,
    137: P.textured_cover,
    138: P.cleaning_liquid,
    139: P.invoice_paper,
    140: P.voucher_paper,
    141: P.voucher_cover,
    142: P.bank_slip_paper,
    143: P.binding_thread,
    144: P.rivet_tubes,
    145: P.voucher_box,
    146: P.bill_clip,
    147: P.stamp_pad,
    148: P.stamp_ink,
    149: P.numbering_ribbon,
    150: P.money_counter_parts,
    151: P.check_ribbon,
    # 10 耗材: pens, paper goods, desk accessories, computer consumables
    152: T.gel_pen,
    153: T.pen_refill,
    154: T.ballpoint_pen,
    155: T.whiteboard_marker,
    156: T.marker_dual,
    157: T.highlighter,
    158: T.pencil,
    159: T.eraser,
    160: T.correction_tape,
    161: T.staples,
    162: T.paper_clips,
    163: T.binder_clips,
    164: T.glue,
    165: T.tape_rolls,
    166: T.packing_tape,
    167: T.scissors_knife,
    168: T.sticky_notes,
    169: T.notebook,
    170: T.loose_leaf,
    171: T.zipper_bag,
    172: T.kraft_envelope,
    173: T.display_book,
    174: T.report_folder,
    175: T.pen_holder,
    176: T.whiteboard_eraser,
    177: T.wireless_mouse,
    178: T.keyboard,
    179: T.mousepad,
    180: partial(D.usb_drive, swivel=True),
    181: D.portable_hdd,
    182: T.disc,
    183: T.patch_cord,
    184: T.hdmi_vga,
    185: T.usb_hub,
    186: T.data_cable,
    187: T.batteries,
    188: T.coin_cell,
    189: T.power_adapter,
    190: D.power_strip,
    191: D.cleaning_kit,
    192: T.keyboard_cover,
    193: T.conference_camera,
    194: D.headset,
    195: T.label_tape,
    196: T.projector_lamp,
    197: T.screen_parts,
    198: M.presenter_pen,
    199: partial(M.whiteboard, mobile=False),
    200: T.mic_battery,
    201: D.speakerphone,
    202: T.desk_card,
    203: T.table_cloth,
    # 10 耗材: cleaning, pantry, safety, packing
    204: U.tissue_box,
    205: U.jumbo_roll,
    206: U.paper_towel,
    207: U.hand_soap,
    208: U.sanitizer,
    209: U.trash_bag,
    210: U.cleaner_spray,
    211: U.cleaning_tools,
    212: U.sponge_cloth,
    213: U.air_freshener,
    214: U.paper_cups,
    215: U.tea_coffee,
    216: U.water_bottle,
    217: U.filter_cartridge,
    218: U.face_mask,
    219: U.gloves,
    220: U.first_aid_kit,
    221: U.fire_extinguisher,
    222: U.safety_signs,
    223: U.esd_gear,
    224: U.courier_bag,
    225: U.bubble_wrap,
    226: U.carton_box,
    227: U.thermal_label,
    228: U.cable_ties,
}

# Name fragments -> drawing, tried in order for goods that are not in ART.
KEYWORDS = (
    ("打印机", A.laser_printer),
    ("传真", A.fax),
    ("扫描", A.scanner_flatbed),
    ("碎纸", A.shredder),
    ("装订", A.binder_thermal),
    ("切纸", A.paper_cutter),
    ("塑封", A.laminator),
    ("笔记本", C.laptop),
    ("显示器", C.monitor),
    ("空调", B.ac_wall),
)


def art_for(no: int, name: str = ""):
    fn = ART.get(no)
    if fn is None:
        fn = next((candidate for keyword, candidate in KEYWORDS if keyword in name), unknown)
    return fn
