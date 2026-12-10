#!/usr/bin/env python3
"""P2.7.4c — lo_vhf_top N-stack + channel supply straps [SCH / 2026-11-28].

Re-place (decisions VHF top placement): johnson **R0** (phases E → mixer);
buffer **east** of ÷3 (ckp/ckn are on ÷3 E-face); conv R0 west of johnson
(short y). Supplies: M4 channel straps, no over-cell mesh. UHF lessons:
private clock tracks, BUF_DIV_GAP ≥ 6 µm, M3 west apron escapes.

Stages: gnd|vbuf|vdv|vcv|vdg|vdd|bias|buffer|divider|converter|y|lo_out|full
"""
from __future__ import annotations

import argparse
import gzip
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path[:0] = [
    HERE,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401
import pin_face as PF  # noqa: E402
from assembly_guard import ParentChildGuard  # noqa: E402

DBU = 0.001
CELL = "lo_vhf_top"
GAP = 3.0
Y_GAP = 4.0
MW = 0.40
HW = 0.5 * MW
M1_PAD = 0.50
VIA_GAP = 0.70
BUS = 2.0
DIV_CONV_GAP = 2 * BUS + 2.0
# 6 µm: same as UHF (ckp|ckn short at 3 µm) [LVS / decisions 2026-11-28]
BUF_DIV_GAP = 8.0  # dual private columns + pitch; 6 µm was too tight [LVS]
BIAS_BUF_GAP = GAP
STAGES = ("gnd", "vbuf", "vdv", "vcv", "vdg", "vdd", "bias", "buffer",
          "divider", "converter", "y", "lo_out", "full")
SUPPLY_ORDER = ("gnd", "vbuf", "vdv", "vcv", "vdg", "vdd")
LO_PHASES = (
    "x_r1", "x_r2", "x_r3", "x_r4",
    "x_r1b", "x_r2b", "x_r3b", "x_r4b",
)
ROT = {0: pya.Trans.R0, 90: pya.Trans.R90, 180: pya.Trans.R180,
       270: pya.Trans.R270}


def um(x):
    return int(round(float(x) / DBU))


def stage_ge(have, need):
    return STAGES.index(have) >= STAGES.index(need)


def rot_xy(px, py, rot):
    if rot == 0:
        return px, py
    if rot == 90:
        return -py, px
    if rot == 180:
        return -px, -py
    if rot == 270:
        return py, -px
    raise ValueError(rot)


def rot_bb_extents(bb0, rot):
    corners = [(bb0.left, bb0.bottom), (bb0.right, bb0.bottom),
               (bb0.left, bb0.top), (bb0.right, bb0.top)]
    rc = [rot_xy(x, y, rot) for x, y in corners]
    return (min(x for x, _ in rc), min(y for _, y in rc),
            max(x for x, _ in rc), max(y for _, y in rc))


def load_cell(ly, gds_name, cell_name):
    path = os.path.join(OUT, gds_name)
    if not os.path.isfile(path) and os.path.isfile(path + ".gz"):
        with gzip.open(path + ".gz", "rb") as z, open(path, "wb") as f:
            shutil.copyfileobj(z, f)
    src = pya.Layout()
    src.read(path)
    src_top = None
    for c in src.each_cell():
        if c.name == cell_name:
            src_top = c
            break
    if src_top is None:
        src_top = src.top_cell()
    cid = ly.add_cell(cell_name)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = cell_name
    return cid


def parse_pins(ly, cid, m1txt):
    pins = {}
    for s in ly.cell(cid).shapes(m1txt).each():
        if not s.is_text():
            continue
        raw = s.text
        if isinstance(raw, tuple):
            name = raw[0]
        else:
            m = re.match(r"\('([^']+)'", str(raw))
            name = m.group(1) if m else str(raw)
        pins[name] = (s.text_dtrans.disp.x, s.text_dtrans.disp.y)
    return pins


def build(stage: str) -> float:
    print(f"=== build {CELL} stage={stage} nstack-channel ===", flush=True)
    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    lib_ly = lib.layout()

    def pcell(name, params):
        return ly.add_pcell_variant(
            lib, lib_ly.pcell_declaration(name).id(), params)

    vs12 = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "Metal2",
        "vn_columns": 1, "vn_rows": 1})
    vs23 = pcell("via_stack", {
        "b_layer": "Metal2", "t_layer": "Metal3",
        "vn_columns": 1, "vn_rows": 1})
    vs34 = pcell("via_stack", {
        "b_layer": "Metal3", "t_layer": "Metal4",
        "vn_columns": 1, "vn_rows": 1})

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m3 = ly.layer(30, 0)
    m4 = ly.layer(50, 0)

    top = ly.create_cell(CELL)
    guard = ParentChildGuard()

    def box(layer, x0, y0, x1, y1, tag, layer_name=""):
        b = pya.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        guard.add_parent_box(tag, b, allow_face=True, layer=layer_name)
        top.shapes(layer).insert(b)

    def via(vs, x, y, tag):
        tr = pya.Trans(pya.Trans.R0, um(x), um(y))
        top.insert(pya.CellInstArray(vs, tr))
        bb = ly.cell(vs).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_parent_inst(tag, bb, allow_face=True)

    def m1_pad(x, y, tag, face=None):
        h = 0.5 * M1_PAD
        if face == "N":
            box(m1, x - h, y, x + h, y + VIA_GAP, tag, "M1")
        elif face == "S":
            box(m1, x - h, y - VIA_GAP, x + h, y, tag, "M1")
        elif face == "E":
            box(m1, x, y - h, x + VIA_GAP, y + h, tag, "M1")
        elif face == "W":
            box(m1, x - VIA_GAP, y - h, x, y + h, tag, "M1")
        else:
            box(m1, x - h, y - h, x + h, y + h, tag, "M1")

    def lift_to_m2(x, y, tag, face=None):
        m1_pad(x, y, f"{tag}_m1", face=face)
        gap = VIA_GAP
        if face == "E":
            x0, y0 = x + gap, y
        elif face == "W":
            x0, y0 = x - gap, y
        elif face == "N":
            x0, y0 = x, y + gap
        elif face == "S":
            x0, y0 = x, y - gap
        else:
            box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2", "M2")
            via(vs12, x, y, f"{tag}_v12")
            return x, y
        h = 0.5 * M1_PAD
        if face == "E":
            box(m1, x, y - h, x0 + h, y + h, f"{tag}_m1jog", "M1")
        elif face == "W":
            box(m1, x0 - h, y - h, x, y + h, f"{tag}_m1jog", "M1")
        elif face == "N":
            box(m1, x - h, y, x + h, y0 + h, f"{tag}_m1jog", "M1")
        elif face == "S":
            box(m1, x - h, y0 - h, x + h, y, f"{tag}_m1jog", "M1")
        box(m2, x0 - HW, y0 - HW, x0 + HW, y0 + HW, f"{tag}_m2p", "M2")
        via(vs12, x0, y0, f"{tag}_v12")
        return x0, y0

    def m2_h(x0, y, x1, tag):
        box(m2, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M2")

    def m3_v(x, y0, y1, tag):
        box(m3, x - HW, min(y0, y1) - HW, x + HW, max(y0, y1) + HW,
            tag, "M3")

    def m2_to_m3(x, y, tag):
        via(vs23, x, y, f"{tag}_v23")

    def m4_v(x, y0, y1, tag):
        box(m4, x - HW, min(y0, y1) - HW, x + HW, max(y0, y1) + HW,
            tag, "M4")

    def place(cid, ox, oy, tag, pins0, rot=0):
        tr = pya.Trans(ROT[rot], um(ox), um(oy))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_child(tag, bb)
        PF.strip_pin_texts(ly.cell(cid), m1txt)
        pins = {}
        for k, (px, py) in pins0.items():
            rx, ry = rot_xy(px, py, rot)
            pins[k] = (ox + rx, oy + ry)
        print(f"  place {tag} rot={rot} "
              f"bb=({bb.left:.1f},{bb.bottom:.1f};"
              f"{bb.right:.1f},{bb.top:.1f})", flush=True)
        return {"bb": bb, "pins": pins, "ox": ox, "oy": oy, "rot": rot}

    leaves = {}
    for key, gds, cname in (
            ("bias", "lo_bias.gds", "lo_bias"),
            ("buf", "lo_buffer.gds", "lo_buffer"),
            ("div", "cml_div3_vhf.gds", "cml_div3_vhf"),
            ("conv", "cml_conv.gds", "cml_conv"),
            ("john", "lo_johnson_vhf.gds", "lo_johnson_vhf"),
    ):
        cid = load_cell(ly, gds, cname)
        pins0 = parse_pins(ly, cid, m1txt)
        bb0 = ly.cell(cid).bbox().to_dtype(ly.dbu)
        leaves[key] = {"cid": cid, "pins0": pins0, "bb0": bb0}
        print(f"  leaf {key} pins={sorted(pins0)}", flush=True)

    placed = {}
    d = leaves["div"]
    placed["div"] = place(d["cid"], 0.0, 0.0, "div", d["pins0"], rot=0)

    # Buffer EAST of ÷3 at R270: leaf ckp/ckn are on S/E; R270 puts them on
    # W facing ÷3's E-face clocks [GDS]. Gap ≥ 6 µm, private tracks.
    b = leaves["buf"]
    b_xmin, b_ymin, b_xmax, b_ymax = rot_bb_extents(b["bb0"], 270)
    ck_rx, ck_ry = rot_xy(b["pins0"]["ckp"][0], b["pins0"]["ckp"][1], 270)
    cn_rx, cn_ry = rot_xy(b["pins0"]["ckn"][0], b["pins0"]["ckn"][1], 270)
    bx = placed["div"]["bb"].right + BUF_DIV_GAP - b_xmin
    by = (0.5 * (placed["div"]["pins"]["ckp"][1]
                 + placed["div"]["pins"]["ckn"][1])
          - 0.5 * (ck_ry + cn_ry))
    placed["buf"] = place(b["cid"], bx, by, "buf", b["pins0"], rot=270)

    bi = leaves["bias"]
    bix = placed["buf"]["bb"].left - bi["bb0"].left
    biy = placed["buf"]["bb"].top + BIAS_BUF_GAP - bi["bb0"].bottom
    placed["bias"] = place(bi["cid"], bix, biy, "bias", bi["pins0"], rot=0)

    # john R0 south of ÷3. Keep right edge and top clear of buffer — a 3 µm
    # butt joint shorted vbuf|vdg at the E-face/W-face [LVS bias stage].
    j = leaves["john"]
    JOHN_BUF_GAP = 8.0
    jx = placed["buf"]["bb"].left - JOHN_BUF_GAP - j["bb0"].right
    jy = placed["div"]["bb"].bottom - DIV_CONV_GAP - j["bb0"].top
    j_top = jy + j["bb0"].top
    clear = placed["buf"]["bb"].bottom - JOHN_BUF_GAP
    if j_top > clear:
        jy -= (j_top - clear)
    placed["john"] = place(j["cid"], jx, jy, "john", j["pins0"], rot=0)

    c = leaves["conv"]
    clk = placed["john"]["pins"]["x_clk"]
    cx = clk[0] - Y_GAP - c["pins0"]["y"][0]
    cy = clk[1] - c["pins0"]["y"][1]
    # Keep conv south of ÷3
    c_top = cy + c["bb0"].top
    if c_top > placed["div"]["bb"].bottom - GAP:
        cy -= (c_top - (placed["div"]["bb"].bottom - GAP))
    placed["conv"] = place(c["cid"], cx, cy, "conv", c["pins0"], rot=0)

    bbs = [p["bb"] for p in placed.values()]
    x_left = min(bb.left for bb in bbs)
    x_right = max(bb.right for bb in bbs)
    y_bot = min(bb.bottom for bb in bbs)
    y_top = max(bb.top for bb in bbs)

    def nearest_face(tag, pname):
        bb = placed[tag]["bb"]
        p = placed[tag]["pins"][pname]
        dists = {
            "W": abs(p[0] - bb.left), "E": abs(p[0] - bb.right),
            "S": abs(p[1] - bb.bottom), "N": abs(p[1] - bb.top),
        }
        return min(dists, key=dists.get)

    domain_pins = {
        "vbuf": ("buf", "vbuf"),
        "vdv": ("div", "vdv"),
        "vcv": ("conv", "vcv"),
        "vdg": ("john", "vdg"),
        "vdd": ("bias", "vdd"),
    }
    gnd_cells = ("bias", "buf", "div", "conv", "john")
    face_ports = {}
    # West-apron lands for parent star joins (VR_LO → domains) [HAND]
    apron_ports = {}

    def escape_to_rail(pin, face, x_col, y_rail, tag, east_i=0):
        """Face → channel M3 to west apron → M4 V → M3 land [HAND / UHF].

        E-face: jog east past x_right on a **per-net** column (shared x_e
        shorted vbuf|vdg when buf and john both escape E) [LVS], then down,
        then west along the rail to x_col.
        """
        px, py = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_to_m3(px, py, f"{tag}_u")
        if face == "E":
            # Interior E-face (john next to buf): jog into the john–buf gap,
            # then **M4** V to y_rail (not M3 — a M3 drop crossed the
            # full-width M3 south rails of vbuf etc. at the same X →
            # vbuf|vdg [LVS]), then M3 H along this net's rail to x_col.
            if px < x_right - 2.0:
                x_j = px + 2.0
                box(m3, min(px, x_j) - HW, py - HW,
                    max(px, x_j) + HW, py + HW, f"{tag}_m3ej", "M3")
                via(vs34, x_j, py, f"{tag}_v34j")
                box(m3, x_j - HW, py - HW, x_j + HW, py + HW,
                    f"{tag}_m3j", "M3")
                box(m4, x_j - HW, py - HW, x_j + HW, py + HW,
                    f"{tag}_m4j", "M4")
                m4_v(x_j, py, y_rail, f"{tag}_m4sv")
                via(vs34, x_j, y_rail, f"{tag}_v34r")
                box(m4, x_j - HW, y_rail - HW, x_j + HW, y_rail + HW,
                    f"{tag}_m4r", "M4")
                box(m3, x_j - HW, y_rail - HW, x_j + HW, y_rail + HW,
                    f"{tag}_m3r", "M3")
                box(m3, min(x_j, x_col) - HW, y_rail - HW,
                    max(x_j, x_col) + HW, y_rail + HW, f"{tag}_m3eh", "M3")
                via(vs34, x_col, y_rail, f"{tag}_land")
                box(m3, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
                    f"{tag}_m3land", "M3")
                box(m4, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
                    f"{tag}_m4land", "M4")
                return px, py
            # Frontier E-face (buf): drop east of x_right on M3, then H on
            # this net's rail. Keep the H east-of-gap only via M4 if a later
            # interior drop would cross — M4 interior path above avoids that.
            x_e = x_right + 3.0 + east_i * 4.0
            box(m3, min(px, x_e) - HW, py - HW,
                max(px, x_e) + HW, py + HW, f"{tag}_m3ee", "M3")
            m3_v(x_e, py, y_rail, f"{tag}_m3ev")
            box(m3, min(x_e, x_col) - HW, y_rail - HW,
                max(x_e, x_col) + HW, y_rail + HW, f"{tag}_m3eh", "M3")
            via(vs34, x_col, y_rail, f"{tag}_land")
            box(m3, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
                f"{tag}_m3land", "M3")
            box(m4, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
                f"{tag}_m4land", "M4")
            return px, py
        if face == "W":
            # W-face: M4 V at pin X down to y_rail, then M3 H on the rail.
            # Prior M3 H at pin Y crossed west siblings (john gnd → conv)
            # when conv sits west of the resized johnson [GUARD].
            via(vs34, px, py, f"{tag}_v34p")
            box(m3, px - HW, py - HW, px + HW, py + HW, f"{tag}_m3p", "M3")
            box(m4, px - HW, py - HW, px + HW, py + HW, f"{tag}_m4p", "M4")
            m4_v(px, py, y_rail, f"{tag}_m4sv")
            via(vs34, px, y_rail, f"{tag}_v34r")
            box(m4, px - HW, y_rail - HW, px + HW, y_rail + HW,
                f"{tag}_m4r", "M4")
            box(m3, px - HW, y_rail - HW, px + HW, y_rail + HW,
                f"{tag}_m3r", "M3")
            box(m3, min(px, x_col) - HW, y_rail - HW,
                max(px, x_col) + HW, y_rail + HW, f"{tag}_m3h", "M3")
            via(vs34, x_col, y_rail, f"{tag}_land")
            box(m3, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
                f"{tag}_m3land", "M3")
            box(m4, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
                f"{tag}_m4land", "M4")
            return px, py
        box(m3, min(px, x_col) - HW, py - HW, max(px, x_col) + HW, py + HW,
            f"{tag}_m3h", "M3")
        via(vs34, x_col, py, f"{tag}_v34")
        box(m3, x_col - HW, py - HW, x_col + HW, py + HW,
            f"{tag}_m3c", "M3")
        box(m4, x_col - HW, py - HW, x_col + HW, py + HW,
            f"{tag}_m4c", "M4")
        m4_v(x_col, py, y_rail, f"{tag}_m4v")
        via(vs34, x_col, y_rail, f"{tag}_land")
        box(m4, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
            f"{tag}_m4land", "M4")
        box(m3, x_col - HW, y_rail - HW, x_col + HW, y_rail + HW,
            f"{tag}_m3land", "M3")
        return px, py

    if stage_ge(stage, "gnd"):
        print("power: west-apron M4 + M3 channel H + M3 straps", flush=True)
        SUP_PITCH = 4.0
        # Phases escape east (R0); keep a small south margin for apron clearance.
        LO_RESERVE = 4.0
        y_bot_sup = y_bot - LO_RESERVE
        active = []
        for net in SUPPLY_ORDER:
            if net == "gnd" or stage_ge(stage, net):
                active.append(net)
            if stage in SUPPLY_ORDER and net == stage:
                break
        if stage_ge(stage, "bias"):
            active = list(SUPPLY_ORDER)

        y_rail = {}
        x_col = {}
        for i, net in enumerate(active):
            y_rail[net] = y_bot_sup - 3.0 - i * SUP_PITCH
            x_col[net] = x_left - 3.0 - i * SUP_PITCH
        if "gnd" in y_rail:
            for tag in gnd_cells:
                face = nearest_face(tag, "gnd")
                ei = active.index("gnd") if "gnd" in active else 0
                px, py = escape_to_rail(
                    placed[tag]["pins"]["gnd"], face,
                    x_col["gnd"], y_rail["gnd"], f"{tag}_gnd", east_i=ei)
                face_ports["gnd"] = (px, py)
            apron_ports["gnd"] = (x_col["gnd"], y_rail["gnd"])

        for net, (tag, pin_name) in domain_pins.items():
            if net not in y_rail:
                continue
            face = nearest_face(tag, pin_name)
            ei = active.index(net) if net in active else 0
            px, py = escape_to_rail(
                placed[tag]["pins"][pin_name], face,
                x_col[net], y_rail[net], f"{tag}_{pin_name}", east_i=ei)
            face_ports[net] = (px, py)
            apron_ports[net] = (x_col[net], y_rail[net])

        for net in active:
            box(m3, x_col[net] - HW, y_rail[net] - HW,
                x_col[net] + HW, y_rail[net] + HW,
                f"{net}_strap", "M3")

    if stage_ge(stage, "bias"):
        print("bias nb_lo → div", flush=True)
        a = placed["bias"]["pins"]["nb_lo"]
        bpin = placed["div"]["pins"]["nb_lo"]
        fa = nearest_face("bias", "nb_lo")
        fb = nearest_face("div", "nb_lo")
        xa, ya = lift_to_m2(a[0], a[1], "nb_a", face=fa)
        xb, yb = lift_to_m2(bpin[0], bpin[1], "nb_b", face=fb)
        y_n = placed["bias"]["bb"].top + 1.5 + 3.0 * BUS
        x_w = x_left - 3.0 - len(SUPPLY_ORDER) * 4.0 - 2.0
        m2_to_m3(xa, ya, "nb_u0")
        m3_v(xa, ya, y_n, "nb_ap")
        m2_to_m3(xa, y_n, "nb_d0")
        m2_h(xa, y_n, x_w, "nb_n")
        m2_to_m3(x_w, y_n, "nb_u1")
        m3_v(x_w, y_n, yb, "nb_v")
        m2_to_m3(x_w, yb, "nb_d1")
        m2_h(x_w, yb, xb, "nb_in")

    if stage_ge(stage, "buffer"):
        # Dual private columns (one off each face) + private Y. A single
        # mid-gap x_tr forced M3 V on the shared face X (same-face ckp/ckn)
        # and H at crossed pin Y → ckp|ckn [LVS / netgen unmatched ckn].
        print("buffer ckp/ckn E–W gap stubs", flush=True)
        CK_PITCH = 1.0
        x_div0 = placed["div"]["bb"].right + VIA_GAP + 1.0
        x_buf0 = placed["buf"]["bb"].left - VIA_GAP - 1.0
        ys = []
        for name in ("ckp", "ckn"):
            ys.append(placed["buf"]["pins"][name][1])
            ys.append(placed["div"]["pins"][name][1])
        y_tr0 = min(ys) - 2.0
        for i, name in enumerate(("ckp", "ckn")):
            pa = placed["buf"]["pins"][name]
            pb = placed["div"]["pins"][name]
            fa = nearest_face("buf", name)
            fb = nearest_face("div", name)
            xa, ya = lift_to_m2(pa[0], pa[1], f"{name}_a", face=fa)
            xb, yb = lift_to_m2(pb[0], pb[1], f"{name}_b", face=fb)
            x_d = x_div0 + i * CK_PITCH
            x_b = x_buf0 - i * CK_PITCH
            y_tr = y_tr0 - i * CK_PITCH
            if x_d >= x_b - 2 * HW - 0.21:
                raise RuntimeError(
                    f"ck tracks meet x_d={x_d:.3f} x_b={x_b:.3f}; "
                    f"widen BUF_DIV_GAP")
            # short face stubs at pin Y (do not span the gap), V on
            # private columns, H only on private y_tr
            m2_to_m3(xa, ya, f"{name}_au")
            m2_h(xa, ya, x_b, f"{name}_a_stub")
            m2_to_m3(x_b, ya, f"{name}_abu")
            m3_v(x_b, ya, y_tr, f"{name}_abv")
            m2_to_m3(x_b, y_tr, f"{name}_abd")
            m2_h(x_b, y_tr, x_d, f"{name}_gap")
            m2_to_m3(x_d, y_tr, f"{name}_bdu")
            m3_v(x_d, y_tr, yb, f"{name}_bdv")
            m2_to_m3(x_d, yb, f"{name}_bdd")
            m2_h(x_d, yb, xb, f"{name}_b_stub")
            m2_to_m3(xb, yb, f"{name}_bd")
            print(f"  {name} x_d={x_d:.3f} x_b={x_b:.3f} y_tr={y_tr:.3f} "
                  f"ya={ya:.3f} yb={yb:.3f}", flush=True)

    if stage_ge(stage, "divider"):
        # q2* on ÷3 N-face → conv W-face dp/dn [GDS].
        # Never M2-H along the N-face (q2 / vref / vdv share Y →
        # gnd|vcv|vdv|vref [LVS]). North stub, west above the cell, M4 V
        # west of conv (M3 V crossed supply M3 rails), then in to conv.
        print("÷3 q2p/q2n → conv", flush=True)
        # West of the supply apron M4 columns (x_col[gnd] ≈ x_left-3); a
        # shared X with gnd M4 shorted q2p|gnd [LVS / netgen unmatched q2p].
        x_sup_w = x_left - 3.0 - (len(SUPPLY_ORDER) - 1) * 4.0
        for i, (q, c_pin) in enumerate((
                ("q2n", "dn"),
                ("q2p", "dp"),
        )):
            y_n = placed["div"]["bb"].top + 3.0 + i * BUS
            x_w = x_sup_w - 2.0 - i * BUS
            fq = nearest_face("div", q)
            px, py = placed["div"]["pins"][q]
            vx, vy = lift_to_m2(px, py, f"div_{q}_q", face=fq)
            fc = nearest_face("conv", c_pin)
            cx, cy = placed["conv"]["pins"][c_pin]
            wx, wy = lift_to_m2(cx, cy, f"div_{q}_{c_pin}", face=fc)
            tag = f"div_{q}"
            m2_to_m3(vx, vy, f"{tag}_qu")
            m3_v(vx, vy, y_n, f"{tag}_up")
            m2_to_m3(vx, y_n, f"{tag}_nu")
            m2_h(vx, y_n, x_w, f"{tag}_nw")
            m2_to_m3(x_w, y_n, f"{tag}_wu")
            via(vs34, x_w, y_n, f"{tag}_v34n")
            box(m3, x_w - HW, y_n - HW, x_w + HW, y_n + HW,
                f"{tag}_m3n", "M3")
            box(m4, x_w - HW, y_n - HW, x_w + HW, y_n + HW,
                f"{tag}_m4n", "M4")
            m4_v(x_w, y_n, wy, f"{tag}_m4v")
            via(vs34, x_w, wy, f"{tag}_v34c")
            box(m4, x_w - HW, wy - HW, x_w + HW, wy + HW,
                f"{tag}_m4c", "M4")
            box(m3, x_w - HW, wy - HW, x_w + HW, wy + HW,
                f"{tag}_m3c", "M3")
            m2_to_m3(x_w, wy, f"{tag}_cd")
            m2_h(x_w, wy, wx, f"{tag}_in")
            m2_to_m3(wx, wy, f"{tag}_cu")

    if stage_ge(stage, "converter"):
        print("converter placed", flush=True)

    if stage_ge(stage, "y"):
        # Short H: conv.y E → john.x_clk W (R0, same Y) [HAND].
        print("y: conv.y → john.x_clk", flush=True)
        pa = placed["conv"]["pins"]["y"]
        pb = placed["john"]["pins"]["x_clk"]
        fa = nearest_face("conv", "y")
        fb = nearest_face("john", "x_clk")
        xa, ya = lift_to_m2(pa[0], pa[1], "y_a", face=fa)
        xb, yb = lift_to_m2(pb[0], pb[1], "y_b", face=fb)
        if abs(ya - yb) < 0.05:
            m2_h(xa, ya, xb, "y_h")
        else:
            y_m = 0.5 * (ya + yb)
            m2_to_m3(xa, ya, "y_au")
            m3_v(xa, ya, y_m, "y_av")
            m2_to_m3(xa, y_m, "y_ad")
            m2_h(xa, y_m, xb, "y_h")
            m2_to_m3(xb, y_m, "y_bu")
            m3_v(xb, y_m, yb, "y_bv")
            m2_to_m3(xb, yb, "y_bd")

    if stage_ge(stage, "lo_out"):
        # E-face 8-phase: equal-L M2 stubs (no south jog — *b H at pin Y
        # crossed true-phase V → all shorted [LVS]). Leaf true vs *b C
        # differs ~16 fF; thin stubs alone do not close it [PEX-RC].
        # Equal-L M2 stubs past the supply east column. M2 load plates on
        # *b only (true-phase 1.5 µm pitch: side-by-side plates couple /
        # private-Y jogs shorted [LVS/PEX-RC]). M2 only — M3 hits supply
        # east column [LVS]. *b pin pitch ~48 µm → plate H=10 µm.
        # Leaf true-phase C still spreads ~48–57 fF with equal L; few-%
        # needs leaf matching [PEX-RC / decisions 2026-11-28].
        print("LO outs x_r* equal-L M2 + *b load plates", flush=True)
        x_base = max(p["bb"].right for p in placed.values()) + 2.0
        x_sup_e = x_right + 3.0 + (len(SUPPLY_ORDER) - 1) * 4.0 + 2.0
        # *b: 107.8×10 raised ~40.2→62.3 [PEX-RC]; scale to x_r4=57.2.
        C_TGT = 57.225
        P_H = 10.0
        p_len_b = 107.8 * max(0.0, (C_TGT - 40.2) / (62.3 - 40.2))
        lifts = []
        for i, name in enumerate(LO_PHASES):
            px, py = placed["john"]["pins"][name]
            face = nearest_face("john", name)
            xa, ya = lift_to_m2(px, py, f"{name}_p", face=face)
            p_len = p_len_b if name.endswith("b") else 0.0
            lifts.append((name, xa, ya, p_len))
        x_eq = max(x_base + 4.0, x_sup_e)
        l_stub = max(x_eq - xa for _, xa, _, _ in lifts)
        x_eq = max(xa + l_stub for _, xa, _, _ in lifts)
        for name, xa, ya, p_len in lifts:
            m2_h(xa, ya, x_eq, f"{name}_e")
            x_pin = x_eq
            if p_len > 0.5:
                x0 = x_eq + 1.0
                x1 = x0 + p_len
                y0, y1 = ya - 0.5 * P_H, ya + 0.5 * P_H
                box(m2, x0, y0, x1, y1, f"{name}_p2", "M2")
                m2_h(x_eq, ya, x0 + min(0.5, 0.5 * p_len), f"{name}_ptie")
                x_pin = x1
            via(vs12, x_pin, ya, f"{name}_p12")
            box(m1, x_pin - 0.25, ya - 0.25, x_pin + 0.25, ya + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_pin, ya, name)
            print(f"  {name} L={x_eq - xa:.1f} plate={p_len:.1f}x{P_H:.0f}",
                  flush=True)

    if stage_ge(stage, "gnd"):
        # Parent-facing supply pins on west apron (not leaf lifts) so
        # VR_LO star joins with gap stubs only [join rule / HAND].
        print("top supply ports at west apron", flush=True)
        vs14 = pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1})
        ports = apron_ports if apron_ports else face_ports
        for net, (vx, vy) in ports.items():
            via(vs14, vx, vy, f"{net}_vs14")
            box(m1, vx - 0.25, vy - 0.25, vx + 0.25, vy + 0.25,
                f"{net}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, vx, vy, net)

    if stage_ge(stage, "bias"):
        for i, name in enumerate(("nbias", "en_lodiv")):
            p = placed["bias"]["pins"][name]
            face = nearest_face("bias", name)
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face=face)
            x_p = vx - 1.0 - i * BUS
            y_p = placed["bias"]["bb"].top + 1.5 + i * BUS
            m2_h(vx, vy, x_p, f"{name}_xj")
            box(m2, x_p - HW, min(vy, y_p) - HW, x_p + HW,
                max(vy, y_p) + HW, f"{name}_up", "M2")
            via(vs12, x_p, y_p, f"{name}_p12")
            box(m1, x_p - 0.25, y_p - 0.25, x_p + 0.25, y_p + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_p, y_p, name)

    if stage_ge(stage, "divider") or stage_ge(stage, "full"):
        # vref on ÷3 N-face near vdv [GDS]. Local north stub east of vref
        # (not west across vdv) [LVS].
        p = placed["div"]["pins"]["vref"]
        face = nearest_face("div", "vref")
        vx, vy = lift_to_m2(p[0], p[1], "vref_l", face=face)
        x_p = vx + 2.0
        y_p = vy + 1.0
        m2_h(vx, vy, x_p, "vref_xj")
        box(m2, x_p - HW, min(vy, y_p) - HW, x_p + HW,
            max(vy, y_p) + HW, "vref_up", "M2")
        via(vs12, x_p, y_p, "vref_p12")
        box(m1, x_p - 0.25, y_p - 0.25, x_p + 0.25, y_p + 0.25,
            "vref_m1p", "M1")
        PF.place_pin(top, m1, m1pin, m1txt, x_p, y_p, "vref")

    if stage_ge(stage, "buffer") or stage_ge(stage, "full"):
        for name in ("tp", "tn"):
            p = placed["buf"]["pins"][name]
            face = nearest_face("buf", name)
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face=face)
            box(m1, vx - 0.25, vy - 0.25, vx + 0.25, vy + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, vx, vy, name)

    guard.check_top_shapes(top, [(m1, "M1"), (m2, "M2"), (m3, "M3"),
                                 (m4, "M4")])
    print(f"GUARD PASS children={len(guard.children)} "
          f"boxes={len(guard.parent_boxes)}", flush=True)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)
    print(f"{CELL} stage={stage} bbox {bb}; area {area:.5f} mm² [GDS]",
          flush=True)

    # Hierarchical LVS netlist matching xschem lo_vhf_top [SCH]
    parts = []
    for leaf in ("lo_bias", "lo_buffer", "cml_div3_vhf", "cml_conv",
                 "lo_johnson_vhf"):
        parts.append(open(os.path.join(OUT, f"{leaf}.spice")).read().rstrip())
    parts.append(
        f"* {CELL} hierarchical LVS nstack-channel [SCH]\n"
        f".subckt {CELL} tp tn nbias en_lodiv vref "
        f"x_r1 x_r2 x_r3 x_r4 x_r1b x_r2b x_r3b x_r4b "
        f"vbuf vdv vcv vdg vdd gnd\n"
        f"Xbias nbias en_lodiv nb_lo vdd gnd lo_bias\n"
        f"Xbuf tp tn ckp ckn vbuf gnd lo_buffer\n"
        f"Xdiv ckp ckn q2p q2n vref nb_lo vdv gnd cml_div3_vhf\n"
        f"Xconv q2p q2n x_clk vcv gnd cml_conv\n"
        f"Xjohn x_clk x_r1 x_r2 x_r3 x_r4 "
        f"x_r1b x_r2b x_r3b x_r4b vdg gnd lo_johnson_vhf\n"
        f".ends\n"
    )
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write("\n".join(parts) + "\n")
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage={stage}\narea={area:.5f}\nbb={bb}\nnstack_channel=1\n")
    return area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
