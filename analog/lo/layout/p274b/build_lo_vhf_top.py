#!/usr/bin/env python3
"""P2.7.4c — lo_vhf_top N-stack + channel supply straps [SCH / 2026-11-28].

Placement: buffer north of ÷3 (ck gap stubs); conv R270 south of ÷3;
johnson R270 south (y short; 8 LO phases S). Supplies: M4 channel straps,
one track per domain (no over-cell mesh). Lessons from lo_uhf_top:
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
BUF_DIV_GAP = 6.0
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

    b = leaves["buf"]
    bx = placed["div"]["pins"]["ckp"][0] - b["pins0"]["ckp"][0]
    by = placed["div"]["bb"].top + BUF_DIV_GAP - b["bb0"].bottom
    placed["buf"] = place(b["cid"], bx, by, "buf", b["pins0"], rot=0)

    bi = leaves["bias"]
    bix = placed["buf"]["bb"].left - bi["bb0"].left
    biy = placed["buf"]["bb"].top + BIAS_BUF_GAP - bi["bb0"].bottom
    placed["bias"] = place(bi["cid"], bix, biy, "bias", bi["pins0"], rot=0)

    # conv R270 south of ÷3: dp/dn (leaf W) → N; y (leaf E) → S.
    c = leaves["conv"]
    c_xmin, _, c_xmax, c_ymax = rot_bb_extents(c["bb0"], 270)
    data_x = 0.5 * (placed["div"]["pins"]["q2p"][0]
                    + placed["div"]["pins"]["q2n"][0])
    cx = data_x - 0.5 * (c_xmin + c_xmax)
    cy = placed["div"]["bb"].bottom - DIV_CONV_GAP - c_ymax
    placed["conv"] = place(c["cid"], cx, cy, "conv", c["pins0"], rot=270)

    j = leaves["john"]
    j_xmin, _, j_xmax, j_ymax = rot_bb_extents(j["bb0"], 270)
    jy = placed["conv"]["bb"].bottom - Y_GAP - j_ymax
    # Align john.x_clk (R270 → N) under conv.y (R270 → S). Centering under
    # ÷3 left a ~105 µm X gap; the y M2/M3 jog shorted an extra net [LVS].
    y_pin0 = c["pins0"]["y"]
    y_rx, y_ry = rot_xy(y_pin0[0], y_pin0[1], 270)
    conv_y_x = placed["conv"]["ox"] + y_rx
    clk0 = j["pins0"]["x_clk"]
    clk_rx, clk_ry = rot_xy(clk0[0], clk0[1], 270)
    jx = conv_y_x - clk_rx
    placed["john"] = place(j["cid"], jx, jy, "john", j["pins0"], rot=270)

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

    def escape_to_rail(pin, face, x_col, y_rail, tag):
        """Face → channel M3 to west apron → M4 V → M3 land [HAND / UHF].

        E-face: do not drop M3 V through cells south of the pin (john under
        conv is wider than conv → east drop hit john) [GUARD]. Jog east past
        x_right first, then down in open space, then west along the rail.
        """
        px, py = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_to_m3(px, py, f"{tag}_u")
        if face == "E":
            x_e = x_right + 3.0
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
        # Reserve south of johnson for 8-phase private Y tracks (drawn later
        # at lo_out). Without this, phase M2 lands on supply apron [LVS/DRC].
        LO_RESERVE = 2.0 + len(LO_PHASES) * BUS + 4.0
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
                px, py = escape_to_rail(
                    placed[tag]["pins"]["gnd"], face,
                    x_col["gnd"], y_rail["gnd"], f"{tag}_gnd")
                face_ports["gnd"] = (px, py)

        for net, (tag, pin_name) in domain_pins.items():
            if net not in y_rail:
                continue
            face = nearest_face(tag, pin_name)
            px, py = escape_to_rail(
                placed[tag]["pins"][pin_name], face,
                x_col[net], y_rail[net], f"{tag}_{pin_name}")
            face_ports[net] = (px, py)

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
        print("buffer ckp/ckn N/S gap stubs", flush=True)
        CK_PITCH = 1.0
        y_tr0 = (placed["div"]["bb"].top + VIA_GAP + 1.0)
        x_base = min(
            placed["buf"]["pins"]["ckp"][0], placed["buf"]["pins"]["ckn"][0],
            placed["div"]["pins"]["ckp"][0], placed["div"]["pins"]["ckn"][0],
        )
        for i, name in enumerate(("ckp", "ckn")):
            pa = placed["buf"]["pins"][name]
            pb = placed["div"]["pins"][name]
            xa, ya = lift_to_m2(pa[0], pa[1], f"{name}_a", face="S")
            xb, yb = lift_to_m2(pb[0], pb[1], f"{name}_b", face="N")
            y_tr = y_tr0 + i * CK_PITCH
            x_col = x_base - 1.0 - i * CK_PITCH
            if y_tr >= placed["buf"]["bb"].bottom - VIA_GAP - HW:
                raise RuntimeError(
                    f"ck track {name} y_tr={y_tr:.3f} hits buf face lift; "
                    f"widen BUF_DIV_GAP")
            if y_tr <= placed["div"]["bb"].top + VIA_GAP + HW:
                raise RuntimeError(
                    f"ck track {name} y_tr={y_tr:.3f} hits div face lift; "
                    f"widen BUF_DIV_GAP")
            m2_to_m3(xa, ya, f"{name}_au")
            m3_v(xa, ya, y_tr, f"{name}_av")
            box(m2, xa - HW, y_tr - HW, xa + HW, y_tr + HW,
                f"{name}_m2a", "M2")
            m2_to_m3(xa, y_tr, f"{name}_ad")
            if abs(xa - xb) > 0.05:
                m2_h(xa, y_tr, x_col, f"{name}_a_gap")
                box(m2, x_col - HW, y_tr - HW, x_col + HW, y_tr + HW,
                    f"{name}_cap", "M2")
                m2_h(x_col, y_tr, xb, f"{name}_b_gap")
            elif abs(xa - xb) > 0.01:
                m2_h(xa, y_tr, xb, f"{name}_gap")
            box(m2, xb - HW, y_tr - HW, xb + HW, y_tr + HW,
                f"{name}_m2b", "M2")
            m2_to_m3(xb, y_tr, f"{name}_bu")
            m3_v(xb, y_tr, yb, f"{name}_bv")
            m2_to_m3(xb, yb, f"{name}_bd")
            print(f"  {name} x_col={x_col:.3f} y_tr={y_tr:.3f}", flush=True)

    if stage_ge(stage, "divider"):
        # q2* sit on ÷3 N-face [GDS]; route east then south to conv N.
        print("÷3 q2p/q2n → conv", flush=True)
        for i, (q, c_pin) in enumerate((
                ("q2n", "dn"),
                ("q2p", "dp"),
        )):
            y_bus = placed["div"]["bb"].bottom - 1.5 - i * BUS
            x_col = max(placed["div"]["bb"].right,
                        placed["conv"]["bb"].right) + 1.0 + i * BUS
            fq = nearest_face("div", q)
            px, py = placed["div"]["pins"][q]
            vx, vy = lift_to_m2(px, py, f"div_{q}_q", face=fq)
            tag = f"div_{q}_q"
            m2_to_m3(vx, vy, f"{tag}_u")
            # Go to east column at lift Y, then M3 V down to y_bus
            m2_h(vx, vy, x_col, f"{tag}_to_e")
            m2_to_m3(x_col, vy, f"{tag}_eu")
            m3_v(x_col, vy, y_bus, f"{tag}_ev")
            m2_to_m3(x_col, y_bus, f"{tag}_ed")
            box(m2, x_col - HW, y_bus - HW, x_col + HW, y_bus + HW,
                f"div_{q}_cap", "M2")
            # converter N-face pin
            fc = nearest_face("conv", c_pin)
            cx, cy = placed["conv"]["pins"][c_pin]
            wx, wy = lift_to_m2(cx, cy, f"div_{q}_{c_pin}", face=fc)
            t2 = f"div_{q}_{c_pin}"
            m2_to_m3(wx, wy, f"{t2}_u")
            m3_v(wx, wy, y_bus, f"{t2}_v")
            m2_to_m3(wx, y_bus, f"{t2}_d")
            if abs(wx - x_col) > 0.01:
                m2_h(wx, y_bus, x_col, f"{t2}_bus")

    if stage_ge(stage, "converter"):
        print("converter placed", flush=True)

    if stage_ge(stage, "y"):
        print("y: conv.y → john.x_clk", flush=True)
        pa = placed["conv"]["pins"]["y"]
        pb = placed["john"]["pins"]["x_clk"]
        fa = nearest_face("conv", "y")
        fb = nearest_face("john", "x_clk")
        xa, ya = lift_to_m2(pa[0], pa[1], "y_a", face=fa)
        xb, yb = lift_to_m2(pb[0], pb[1], "y_b", face=fb)
        if abs(xa - xb) < 0.05:
            m2_to_m3(xa, ya, "y_u")
            m3_v(xa, ya, yb, "y_v")
            m2_to_m3(xa, yb, "y_d")
        else:
            x_y = 0.5 * (xa + xb)
            m2_h(xa, ya, x_y, "y_a_jog")
            m2_to_m3(x_y, ya, "y_au")
            m3_v(x_y, ya, yb, "y_v")
            m2_to_m3(x_y, yb, "y_bd")
            m2_h(x_y, yb, xb, "y_b_jog")

    if stage_ge(stage, "lo_out"):
        # S-face pins share Y; true phases only 1.5 µm apart [GDS]. Private Y
        # south (spatial X order), then east. Equalize with extra EAST on the
        # private track — south pads crossed other nets' H runs [LVS].
        print("LO outs x_r* S→east stubs (8-phase, matched L)", flush=True)
        x_edge = placed["john"]["bb"].right + 2.0
        raw = []
        for name in LO_PHASES:
            px, py = placed["john"]["pins"][name]
            face = nearest_face("john", name)
            xa, ya = lift_to_m2(px, py, f"{name}_p", face=face)
            raw.append((xa, name, ya))
        raw.sort(key=lambda t: t[0])  # west → east
        n = len(raw)
        lifts = []
        for i, (xa, name, ya) in enumerate(raw):
            # West nets deepest: an eastbound H on a shallow track crosses
            # every deeper net's vertical [LVS mega-short of all x_r*].
            y_tr = placed["john"]["bb"].bottom - 2.0 - (n - 1 - i) * BUS
            x_pin = x_edge + i * BUS
            lifts.append((name, xa, ya, y_tr, x_pin))
        manh = [
            abs(ya - y_tr) + abs(x_pin - xa) for _, xa, ya, y_tr, x_pin in lifts
        ]
        l_max = max(manh)
        for (name, xa, ya, y_tr, x_pin), l0 in zip(lifts, manh):
            box(m2, xa - HW, min(ya, y_tr) - HW, xa + HW,
                max(ya, y_tr) + HW, f"{name}_vs", "M2")
            extra = l_max - l0
            x_end = x_pin + extra
            m2_h(xa, y_tr, x_end, f"{name}_e")
            via(vs12, x_end, y_tr, f"{name}_p12")
            box(m1, x_end - 0.25, y_tr - 0.25, x_end + 0.25,
                y_tr + 0.25, f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_end, y_tr, name)
            print(f"  {name} L={l_max:.3f} pad_e={extra:.3f}", flush=True)

    if stage_ge(stage, "gnd"):
        print("top supply ports at face vias", flush=True)
        for net, (vx, vy) in face_ports.items():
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
        # vref and vdv both on ÷3 N-face ~16 µm apart [GDS]. West jog →
        # vdv|vref. North into buf–div gap at Y near ckp track (66.26) →
        # vref|ckp [LVS]. Keep stub just above N-face, below ck Y-tracks.
        p = placed["div"]["pins"]["vref"]
        face = nearest_face("div", "vref")
        vx, vy = lift_to_m2(p[0], p[1], "vref_l", face=face)
        x_p = vx + 2.0
        # ckp y_tr0 = div.top+VIA_GAP+1.0; stay ≥0.21 below that M2
        y_ck0 = placed["div"]["bb"].top + VIA_GAP + 1.0
        y_p = min(vy + 0.5, y_ck0 - HW - 0.21 - HW)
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
