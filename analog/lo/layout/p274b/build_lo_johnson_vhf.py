#!/usr/bin/env python3
"""P2.7.4b — assemble lo_johnson_vhf from proved leaves [SCH].

Children: 12×tspc_dff + 7×lo_inv_05_1 (no nand).
Stages (--stage): power | ring | retime | clock | full
DRC+LVS after each net group (caller). Parent: no M1 straps; gap stubs;
M2 H / M3 V; supplies M4 [p27-layout-notes].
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
from assembly_guard import ParentChildGuard, M1_STUB_MAX  # noqa: E402

DBU = 0.001
CELL = "lo_johnson_vhf"
# Proven GAP=10 (supplies +2/+4.5, phase +5.5). C lever = M3 trunk [P2.7.4c]
GAP = 10.0
RING_RET_GAP = 20.0
ROW_GAP = 10.0
MW = 0.40
HW = 0.5 * MW
M1_PAD = 0.50
FACE_IN = 0.25
VIA_PITCH = 0.42
PHASE_YOFF = 2.0  # *a/*b E-face pins split on Y at same X [LVS]
# M3 drop stagger: must be > MW (0.40) + M3.b (~0.28) [DRC]
PHASE_XSTEP = 1.50
# Parent E-face east of all phase M3 drop columns [LVS pin match]
PHASE_FACE_CLEAR = 6.0
STAGES = ("power", "ring", "retime", "clock", "full")


def um(x):
    return int(round(float(x) / DBU))


def stage_ge(have, need):
    return STAGES.index(have) >= STAGES.index(need)


def load_cell(ly, gds_name, cell_name, as_name=None):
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
    name = as_name or cell_name
    cid = ly.add_cell(name)
    ly.cell(cid).copy_tree(src_top)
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


def read_leaf_spice(name):
    path = os.path.join(OUT, f"{name}.spice")
    return open(path).read().strip() + "\n"


def build(stage: str) -> float:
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

    leaves = {}
    for gds, cname, key in (
            ("tspc_dff.gds", "tspc_dff", "tspc"),
            ("lo_inv_05_1.gds", "lo_inv_05_1", "inv")):
        cid = load_cell(ly, gds, cname, as_name=f"_{key}_master")
        bb0 = ly.cell(cid).bbox().to_dtype(ly.dbu)
        pins0 = parse_pins(ly, cid, m1txt)
        leaves[key] = {"cid": cid, "bb": bb0, "pins": pins0}
        print(f"  leaf {key} bb0={bb0} pins={sorted(pins0)}", flush=True)
    for key, info in leaves.items():
        PF.strip_pin_texts(ly.cell(info["cid"]), m1txt)

    def box(layer, x0, y0, x1, y1, tag, layer_name=""):
        b = pya.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        guard.add_parent_box(tag, b, allow_face=True, layer=layer_name)
        top.shapes(layer).insert(b)

    def place_inst(cid, ox, oy, tag):
        tr = pya.Trans(pya.Trans.R0, um(ox), um(oy))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_child(tag, bb)
        return bb, tr

    def map_pins(pins0, ox, oy):
        return {n: (ox + px, oy + py) for n, (px, py) in pins0.items()}

    _via_xy = []

    def via(cid, x, y, tag, allow_face=True):
        x = round(float(x), 2)
        y = round(float(y), 2)
        for _ in range(12):
            clash = False
            for (px, py) in _via_xy:
                if abs(px - x) < 1e-6 and abs(py - y) < 1e-6:
                    clash = False
                    break
                if max(abs(px - x), abs(py - y)) < VIA_PITCH - 1e-9:
                    x = round(px + VIA_PITCH, 2)
                    clash = True
                    break
            if not clash:
                break
        if not any(abs(px - x) < 1e-6 and abs(py - y) < 1e-6
                   for (px, py) in _via_xy):
            _via_xy.append((x, y))
        tr = pya.Trans(pya.Trans.R0, um(x), um(y))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_parent_inst(tag, bb, allow_face=allow_face)
        return x, y

    def m1_pad(x, y, tag, face=None):
        h = 0.5 * M1_PAD
        if face == "N":
            box(m1, x - h, y - FACE_IN, x + h, y + 0.05, tag, "M1")
        elif face == "S":
            box(m1, x - h, y - 0.05, x + h, y + FACE_IN, tag, "M1")
        elif face == "E":
            box(m1, x - FACE_IN, y - h, x + 0.05, y + h, tag, "M1")
        elif face == "W":
            box(m1, x - 0.05, y - h, x + FACE_IN, y + h, tag, "M1")
        else:
            box(m1, x - h, y - h, x + h, y + h, tag, "M1")

    def lift_to_m2(x, y, tag, face=None):
        m1_pad(x, y, f"{tag}_m1", face=face)
        box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2pin", "M2")
        gap = 0.70
        if face == "E":
            x0, y0 = x + gap, y
        elif face == "W":
            x0, y0 = x - gap, y
        elif face == "N":
            x0, y0 = x, y + gap
        elif face == "S":
            x0, y0 = x, y - gap
        else:
            x0, y0 = x, y
        if face in ("E", "W"):
            box(m1, min(x, x0) - 0.5 * M1_PAD, y - 0.5 * M1_PAD,
                max(x, x0) + 0.5 * M1_PAD, y + 0.5 * M1_PAD,
                f"{tag}_m1jog", "M1")
            m2_h(x, y, x0, f"{tag}_m2face")
        elif face in ("N", "S"):
            box(m1, x - 0.5 * M1_PAD, min(y, y0) - 0.5 * M1_PAD,
                x + 0.5 * M1_PAD, max(y, y0) + 0.5 * M1_PAD,
                f"{tag}_m1jog", "M1")
            box(m2, x - HW, min(y, y0) - HW, x + HW, max(y, y0) + HW,
                f"{tag}_m2face", "M2")
        box(m2, x0 - HW, y0 - HW, x0 + HW, y0 + HW, f"{tag}_m2p", "M2")
        vx, vy = via(vs12, x0, y0, f"{tag}_v12", allow_face=True)
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2v", "M2")
        if abs(vx - x0) > 1e-6 or abs(vy - y0) > 1e-6:
            m2_h(x0, y0, vx, f"{tag}_m2jog")
            if abs(vy - y0) > 1e-6:
                box(m2, vx - HW, min(y0, vy) - HW, vx + HW,
                    max(y0, vy) + HW, f"{tag}_m2jyv", "M2")
        return vx, vy

    def m2_h(x0, y, x1, tag):
        xa, xb = min(x0, x1), max(x0, x1)
        box(m2, xa - HW, y - HW, xb + HW, y + HW, tag, "M2")

    def m3_v(x, y0, y1, tag):
        ya, yb = min(y0, y1), max(y0, y1)
        box(m3, x - HW, ya - HW, x + HW, yb + HW, tag, "M3")

    def m4_h(x0, y, x1, tag):
        xa, xb = min(x0, x1), max(x0, x1)
        box(m4, xa - HW, y - HW, xb + HW, y + HW, tag, "M4")

    def m2_to_m3(x, y, tag):
        vx, vy = via(vs23, x, y, f"{tag}_v23")
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2p", "M2")
        box(m3, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m3p", "M3")
        return vx, vy

    def m3_to_m4(x, y, tag):
        vx, vy = via(vs34, x, y, f"{tag}_v34")
        box(m3, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m3p", "M3")
        box(m4, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m4p", "M4")
        return vx, vy

    def signal_ew(pin_a, pin_b, tag, face_a="E", face_b="W", x_via=None):
        ya, yb = pin_a[1], pin_b[1]
        lift_to_m2(pin_a[0], ya, f"{tag}_a", face=face_a)
        lift_to_m2(pin_b[0], yb, f"{tag}_b", face=face_b)
        if abs(ya - yb) < 0.05:
            m2_h(pin_a[0], ya, pin_b[0], f"{tag}_h")
        else:
            x_mid = (x_via if x_via is not None
                     else 0.5 * (pin_a[0] + pin_b[0]))
            m2_h(pin_a[0], ya, x_mid, f"{tag}_h1")
            vx_u, vy_u = m2_to_m3(x_mid, ya, f"{tag}_up")
            vx_d, vy_d = m2_to_m3(vx_u, yb, f"{tag}_dn")
            m3_v(vx_u, vy_u, vy_d, f"{tag}_v")
            m2_h(vx_d, vy_d, pin_b[0], f"{tag}_h2")
        print(f"  {tag} EW", flush=True)

    def over_row_to_pin(x_from, y_from, pin_xy, x_to, y_top, tag):
        """M2/M3 jog above a retimer row, then into pin (no through-child M2)."""
        px, py = pin_xy
        vx_u, vy_u = m2_to_m3(x_from, y_from, f"{tag}_u")
        vx_d, vy_d = m2_to_m3(vx_u, y_top, f"{tag}_ov")
        m3_v(vx_u, vy_u, vy_d, f"{tag}_v1")
        m2_h(x_from, y_top, x_to, f"{tag}_tr")
        vx_u2, vy_u2 = m2_to_m3(x_to, y_top, f"{tag}_d")
        vx_d2, vy_d2 = m2_to_m3(vx_u2, py, f"{tag}_dn")
        m3_v(vx_u2, vy_u2, vy_d2, f"{tag}_v2")
        m2_h(vx_d2, vy_d2, px, f"{tag}_h")

    def south_bus_to_e_face(pin, x_south, x_bus, x_face, y_face, y_lo, tag,
                            bus_only=False):
        """South of row on M3, east on M2, rise + flush E face on M2 only."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        if x_south - x_e > 0.05:
            m2_h(x_e, y, x_south, f"{tag}_j")
            x_e = x_south
        vx, vy = m2_to_m3(x_e, y, f"{tag}_su")
        m3_v(vx, vy, y_lo, f"{tag}_sdrop")
        m2_h(vx, y_lo, x_bus, f"{tag}_east")
        if bus_only:
            return
        ya, yb = min(y_lo, y_face), max(y_lo, y_face)
        box(m2, x_bus - HW, ya - HW, x_bus + HW, yb + HW,
            f"{tag}_rise", "M2")
        m2_h(x_bus, y_face, x_face, f"{tag}_ef")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def spine_safe_face_rise(x_col, y_lo, x_face, y_face, y_ck, tag):
        """Bridge clk spine on M3 then E-face M2 drop [LVS]."""
        y_hi = y_ck + 0.5
        vx1, vy1 = m2_to_m3(x_col, y_lo, f"{tag}_b1")
        vx2, vy2 = m2_to_m3(x_col, y_hi, f"{tag}_b2")
        m3_v(vx1, vy1, vy2, f"{tag}_bk")
        m2_h(vx2, y_hi, x_face, f"{tag}_tr")
        ya, yb = min(y_hi, y_face), max(y_hi, y_face)
        box(m2, x_face - HW, ya - HW, x_face + HW, yb + HW,
            f"{tag}_rs", "M2")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def row4_a_north_over_rb(pin, x_jog, x_col, x_face, y_face, y_bus, tag):
        """r4a: M3 over r4b, dedicated drop column, M2 E face [LVS]."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        if x_jog - x_e > 0.05:
            m2_h(x_e, y, x_jog, f"{tag}_j")
            x_e = x_jog
        vx, vy = m2_to_m3(x_e, y, f"{tag}_u")
        vx2, vy2 = m2_to_m3(x_e, y_bus, f"{tag}_bu")
        ya, yb = min(vy, vy2), max(vy, vy2)
        m3_v(vx, ya, yb, f"{tag}_rise")
        m2_h(vx2, y_bus, x_col, f"{tag}_to_col")
        vx3, vy3 = m2_to_m3(x_col, y_bus, f"{tag}_cu")
        vx4, vy4 = m2_to_m3(x_col, y_face, f"{tag}_cd")
        m3_v(vx3, vy3, vy4, f"{tag}_drop")
        m2_h(x_col, y_face, x_face, f"{tag}_ef")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def row4_b_e_face(pin, x_face, y_face, x_col, tag):
        """r4b: short M2 east, M3 drop at x_col — above clk spine [LVS]."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        m2_h(x_e, y, x_col, f"{tag}_hj")
        if abs(y - y_face) > 0.05:
            vx, vy = m2_to_m3(x_col, y, f"{tag}_u")
            vx2, vy2 = m2_to_m3(x_col, y_face, f"{tag}_d")
            m3_v(vx, vy, vy2, f"{tag}_v")
        m2_h(x_col, y_face, x_face, f"{tag}_ef")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def north_bus_to_e_face(pin, x_south, x_face, y_face, y_bus, tag):
        """To y_bus on M3, east on M2 (clear clk + row3 M3) [LVS]."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        if x_south - x_e > 0.05:
            m2_h(x_e, y, x_south, f"{tag}_j")
            x_e = x_south
        vx, vy = m2_to_m3(x_e, y, f"{tag}_u")
        vx2, vy2 = m2_to_m3(vx, y_bus, f"{tag}_bu")
        ya, yb = min(vy, vy2), max(vy, vy2)
        m3_v(vx, ya, yb, f"{tag}_rise")
        m2_h(vx2, y_bus, x_face, f"{tag}_ef")
        if abs(y_bus - y_face) > 0.05:
            ya, yb = min(y_bus, y_face), max(y_bus, y_face)
            box(m2, x_face - HW, ya - HW, x_face + HW, yb + HW,
                f"{tag}_fd", "M2")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def phase_a_to_e_face(pin, x_face, y_face, x_ra, y_over, x_drop, tag):
        """r*a q: east inside r*a, over row, M3 at x_drop, M2 into E face."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        m2_h(x_e, y, x_ra, f"{tag}_j0")
        vx_b, vy_b = m2_to_m3(x_ra, y, f"{tag}_b0")
        vx_t, vy_t = m2_to_m3(x_ra, y_over, f"{tag}_top")
        m3_v(vx_b, vy_b, vy_t, f"{tag}_ov")
        m2_h(x_ra, y_over, x_drop, f"{tag}_tr")
        vx_d, vy_d = m2_to_m3(x_drop, y_over, f"{tag}_d0")
        vx_f, vy_f = m2_to_m3(x_drop, y_face, f"{tag}_f0")
        m3_v(vx_d, vy_d, vy_f, f"{tag}_dn")
        m2_h(x_drop, y_face, x_face, f"{tag}_ef")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def row4_a_spine_bypass(pin, x_south, x_bus, x_face, y_face, y_lo,
                            y_ck, x_ck_w, tag):
        """r4a: south bus, west of clk spine, M3 over spine, E face [LVS]."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        if x_south - x_e > 0.05:
            m2_h(x_e, y, x_south, f"{tag}_j")
            x_e = x_south
        vx, vy = m2_to_m3(x_e, y, f"{tag}_su")
        m3_v(vx, vy, y_lo, f"{tag}_sdrop")
        m2_h(vx, y_lo, x_bus, f"{tag}_east")
        x_w = x_ck_w - 4.0
        m2_h(x_bus, y_lo, x_w, f"{tag}_west")
        y_hi = y_ck + 2.0
        vx1, vy1 = m2_to_m3(x_w, y_lo, f"{tag}_wu")
        vx2, vy2 = m2_to_m3(x_w, y_hi, f"{tag}_wd")
        m3_v(vx1, vy1, vy2, f"{tag}_wm")
        m2_h(x_w, y_hi, x_face, f"{tag}_tr")
        vx3, vy3 = m2_to_m3(x_face, y_hi, f"{tag}_tu")
        vx4, vy4 = m2_to_m3(x_face, y_face, f"{tag}_td")
        m3_v(vx3, vy3, vy4, f"{tag}_fd")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    def phase_b_to_e_face(pin, x_face, y_face, x_drop, y_jog, tag):
        """r*b q: south under row, east on M2, M3 at x_drop, M2 into E face."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_l", face="E")
        x_e = x + 0.70
        vx0, vy0 = m2_to_m3(x_e, y, f"{tag}_s0")
        vx1, vy1 = m2_to_m3(x_e, y_jog, f"{tag}_s1")
        ya, yb = min(vy0, vy1), max(vy0, vy1)
        m3_v(vx0, ya, yb, f"{tag}_sd")
        m2_h(vx1, y_jog, x_drop, f"{tag}_ej")
        vx_u, vy_u = m2_to_m3(x_drop, y_jog, f"{tag}_u")
        vx_d, vy_d = m2_to_m3(vx_u, y_face, f"{tag}_d")
        m3_v(vx_u, vy_u, vy_d, f"{tag}_v")
        m2_h(vx_d, y_face, x_face, f"{tag}_ef")
        lift_to_m2(x_face, y_face, f"{tag}_pd", face="W")

    tspc_h = leaves["tspc"]["bb"].top - leaves["tspc"]["bb"].bottom
    inv_h = leaves["inv"]["bb"].top - leaves["inv"]["bb"].bottom
    row_h = max(tspc_h, inv_h) + ROW_GAP
    y_ring = 0.0

    def ox_at_left(leaf_key, left_x):
        return left_x - leaves[leaf_key]["bb"].left

    def oy_at_bottom(leaf_key, bot_y):
        return bot_y - leaves[leaf_key]["bb"].bottom

    placed = {}
    # Single ring row (fold deferred — supply spines collide when stacked)
    # GAP=3 + M3 ck trunk is the C lever [P2.7.4c]
    x = 0.0
    ring_seq = (
        ("f1", "tspc"),
        ("i2", "inv"), ("f2", "tspc"),
        ("i3", "inv"), ("f3", "tspc"),
        ("i4", "inv"), ("f4", "tspc"),
    )
    for tag, key in ring_seq:
        ox = ox_at_left(key, x)
        oy = oy_at_bottom(key, y_ring)
        bb, _ = place_inst(leaves[key]["cid"], ox, oy, tag)
        pins = map_pins(leaves[key]["pins"], ox, oy)
        if key == "inv" and "vcv" in pins and "vdg" not in pins:
            pins["vdg"] = pins["vcv"]
        placed[tag] = {"bb": bb, "pins": pins, "key": key}
        x = bb.right + GAP
        print(f"  place {tag} bb={bb}", flush=True)

    x_ret0 = max(p["bb"].right for p in placed.values()) + RING_RET_GAP
    for k in range(1, 5):
        y_row = y_ring - (k - 1) * row_h
        xrow = x_ret0
        for tag, key in ((f"o{k}", "inv"), (f"r{k}a", "tspc"),
                         (f"r{k}b", "tspc")):
            ox = ox_at_left(key, xrow)
            oy = oy_at_bottom(key, y_row)
            bb, _ = place_inst(leaves[key]["cid"], ox, oy, tag)
            pins = map_pins(leaves[key]["pins"], ox, oy)
            if key == "inv" and "vcv" in pins and "vdg" not in pins:
                pins["vdg"] = pins["vcv"]
            placed[tag] = {"bb": bb, "pins": pins, "key": key}
            xrow = bb.right + GAP
            print(f"  place {tag} bb={bb}", flush=True)

    child_bbs = [p["bb"] for p in placed.values()]
    y_vdg = max(b.top for b in child_bbs) + 6.0
    y_gnd = min(b.bottom for b in child_bbs) - 6.0
    y_ck_rail = y_gnd + 3.0  # clock spine Y when clock stage is built [LVS]
    x_left = min(b.left for b in child_bbs) - 4.0
    x_sup_e = max(b.right for b in child_bbs) + 4.5
    x_ck_e = max(placed[f"f{k}"]["bb"].right for k in range(2, 5)) + 11.0
    # a-drop at right+9+(k-1)*STEP; b uses direct M2 (no drop col) [P2.7.4c]
    x_phase_e = max(
        placed[f"r{k}b"]["bb"].right + 9.0 + (k - 1) * PHASE_XSTEP
        for k in range(1, 5)) + PHASE_FACE_CLEAR
    x_right = max(x_sup_e, x_ck_e, x_phase_e) + FACE_IN - HW
    x_face_w = x_left - HW + FACE_IN
    x_face_e = x_right + HW - FACE_IN

    def supply_to_rail(pin, face, rail_y, tag, bb, gx):
        lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_h(pin[0], pin[1], gx, f"{tag}_jog")
        m2_to_m3(gx, pin[1], f"{tag}_u")
        m3_v(gx, pin[1], rail_y, f"{tag}_v")
        m3_to_m4(gx, rail_y, f"{tag}_4")

    print("power M4 rails", flush=True)
    m4_h(x_left, y_vdg, x_right, "vdg_rail")
    m4_h(x_left, y_gnd, x_right, "gnd_rail")
    for tag, info in placed.items():
        bb = info["bb"]
        supply_to_rail(info["pins"]["vdg"], "N", y_vdg, f"{tag}_vdg",
                       bb, bb.right + 2.0)
        supply_to_rail(info["pins"]["gnd"], "S", y_gnd, f"{tag}_gnd",
                       bb, bb.right + 4.5)

    if stage_ge(stage, "ring"):
        print("ring nets", flush=True)
        signal_ew(placed["f1"]["pins"]["q"], placed["i2"]["pins"]["a"],
                  "q1_a")
        signal_ew(placed["i2"]["pins"]["y"], placed["f2"]["pins"]["d"],
                  "d2_f2")
        signal_ew(placed["f2"]["pins"]["q"], placed["i3"]["pins"]["a"],
                  "q2_a")
        signal_ew(placed["i3"]["pins"]["y"], placed["f3"]["pins"]["d"],
                  "d3_f3")
        signal_ew(placed["f3"]["pins"]["q"], placed["i4"]["pins"]["a"],
                  "q3_a")
        signal_ew(placed["i4"]["pins"]["y"], placed["f4"]["pins"]["d"],
                  "d4_f4")
        y_wrap = y_ck_rail + 3.0
        gx_q4 = placed["f4"]["bb"].right + 3.0
        gx_d1 = placed["f1"]["bb"].left - 2.0
        for tag, pin, face, gx in (
                ("q4t", placed["f4"]["pins"]["q"], "E", gx_q4),
                ("d1t", placed["f1"]["pins"]["d"], "W", gx_d1)):
            lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
            m2_h(pin[0], pin[1], gx, f"{tag}_jog")
            m2_to_m3(gx, pin[1], f"{tag}_u")
            m3_v(gx, pin[1], y_wrap, f"{tag}_v")
            m2_to_m3(gx, y_wrap, f"{tag}_d")
        m2_h(gx_q4, y_wrap, gx_d1, "q4_to_d1")

    if stage_ge(stage, "retime"):
        print("retime nets", flush=True)
        fk = {1: "f1", 2: "f2", 3: "f3", 4: "f4"}
        for k in range(1, 5):
            ft = fk[k]
            spin = placed[ft]["pins"]["q"]
            opin = placed[f"o{k}"]["pins"]["a"]
            ty = y_vdg + 3.0 * k
            gx = placed[ft]["bb"].right + 7.0
            x_cor = placed["o1"]["bb"].left - 8.0 - (k - 1) * 3.0
            lift_to_m2(spin[0], spin[1], f"q{k}_s", face="E")
            m2_h(spin[0], spin[1], gx, f"q{k}_jog")
            vx_u, vy_u = m2_to_m3(gx, spin[1], f"q{k}_u")
            vx_d, vy_d = m2_to_m3(vx_u, ty, f"q{k}_tr")
            m3_v(vx_u, vy_u, vy_d, f"q{k}_rise")
            m2_h(gx, ty, x_cor, f"q{k}_trk")
            vx_bd, vy_bd = m2_to_m3(x_cor, ty, f"q{k}_cor_d")
            m3_v(vx_bd, vy_bd, opin[1], f"q{k}_cor_v")
            m2_h(x_cor, opin[1], opin[0], f"q{k}_cor_h")
            lift_to_m2(opin[0], opin[1], f"q{k}_oa", face="W")
            ypin = placed[f"o{k}"]["pins"]["y"]
            rpin = placed[f"r{k}a"]["pins"]["d"]
            vx_y, vy_y = lift_to_m2(ypin[0], ypin[1], f"qb{k}_yl", face="E")
            x_ye = vx_y if abs(vx_y - ypin[0]) > 0.05 else ypin[0] + 0.70
            y_ov = (max(placed[f"o{k}"]["bb"].top,
                        placed[f"r{k}a"]["bb"].top,
                        placed[f"r{k}b"]["bb"].top) + 2.0)
            x_ra = placed[f"r{k}a"]["bb"].left - 2.0
            x_rb = placed[f"r{k}b"]["bb"].left - 2.0
            over_row_to_pin(x_ye, ypin[1], rpin, x_ra, y_ov, f"qb{k}")
            lift_to_m2(rpin[0], rpin[1], f"qb{k}_rd", face="W")
            bpin = placed[f"r{k}b"]["pins"]["d"]
            lift_to_m2(bpin[0], bpin[1], f"q{k}_rb_b", face="W")
            over_row_to_pin(x_cor, opin[1], bpin, x_rb, y_ov + 3.0,
                            f"q{k}_rb")

    if stage_ge(stage, "clock"):
        print("clock M3 trunk x_clk (short) [P2.7.4c]", flush=True)
        # One south M2 bus per row → vertical M3 trunk (avoids M2.b) [P2.7.4c]
        x_trunk = placed["o1"]["bb"].left - 3.0
        ck_tags = [f"f{i}" for i in range(1, 5)]
        for k in range(1, 5):
            ck_tags += [f"r{k}a", f"r{k}b"]
        by_row = {}
        for tag in ck_tags:
            bb = placed[tag]["bb"]
            y_clear = round(bb.bottom - 2.0, 2)
            by_row.setdefault(y_clear, []).append(tag)
        trunk_ys = []
        for y_clear, tags in sorted(by_row.items()):
            xs = []
            for tag in tags:
                ck = placed[tag]["pins"]["ck"]
                vx_p, vy_p = lift_to_m2(ck[0], ck[1], f"{tag}_ck_p", face="S")
                vx_a, vy_a = m2_to_m3(vx_p, vy_p, f"{tag}_ck_sa")
                vx_b, vy_b = m2_to_m3(vx_p, y_clear, f"{tag}_ck_sb")
                m3_v(vx_a, vy_a, vy_b, f"{tag}_ck_sdrop")
                xs.append(vx_b)
            x_lo = min(xs)
            m2_h(x_lo, y_clear, x_trunk, f"ck_row_{y_clear}_bus")
            for x in xs:
                if abs(x - x_lo) > 0.05:
                    m2_h(x_lo, y_clear, x, f"ck_row_{y_clear}_{x}_tie")
            m2_to_m3(x_trunk, y_clear, f"ck_row_{y_clear}_tu")
            trunk_ys.append(y_clear)
        y_t0, y_t1 = min(trunk_ys), max(trunk_ys)
        m3_v(x_trunk, y_t0, y_t1, "clk_trunk")
        y_ck_pin = 0.5 * (y_t0 + y_t1)
        m2_to_m3(x_trunk, y_ck_pin, "clk_pin_u")
        m2_h(x_trunk, y_ck_pin, x_face_w, "clk_to_pin")
        lift_to_m2(x_face_w, y_ck_pin, "clk_pin", face="E")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_w, y_ck_pin, "x_clk")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_e, y_vdg, "vdg")
        via(vs12, x_face_e, y_vdg, "vdg_v12")
        via(vs23, x_face_e, y_vdg, "vdg_v23")
        via(vs34, x_face_e, y_vdg, "vdg_v34")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_w, y_gnd, "gnd")
        via(vs12, x_face_w, y_gnd, "gnd_v12")
        via(vs23, x_face_w, y_gnd, "gnd_v23")
        via(vs34, x_face_w, y_gnd, "gnd_v34")

    if stage_ge(stage, "full"):
        print("phase outs + supply pins", flush=True)
        # a-side: rise to tracks above y_vdg (clear clk + retime), east, drop
        # to E face. b-side: direct M2 like UHF (easternmost) [P2.7.4c]
        for k in range(1, 5):
            pin_a = placed[f"r{k}a"]["pins"]["q"]
            pin_b = placed[f"r{k}b"]["pins"]["q"]
            # Face Y above retime. Local rise to top+8.5 (top+7 == row-above
            # ck jog at bottom-3); east on unique x_col; rise to face [LVS]
            y_face_a = y_vdg + 15.0 + (k - 1) * PHASE_XSTEP
            y_face_b = pin_b[1]
            # In ROW_GAP above this row, below row-above bottom and its ck bus
            # (+8.5 hit ck→M2.b; +12 hit r1b; north-of-all shorted x_r* on x_jog)
            y_local = max(placed[f"r{k}a"]["bb"].top,
                          placed[f"r{k}b"]["bb"].top) + 3.0
            x_jog = placed[f"r{k}a"]["bb"].right + 5.5
            x_col_a = (placed[f"r{k}b"]["bb"].right + 9.0
                       + (k - 1) * PHASE_XSTEP)
            lift_to_m2(pin_a[0], pin_a[1], f"x_r{k}_l", face="E")
            x_e = pin_a[0] + 0.70
            if x_jog - x_e > 0.05:
                m2_h(x_e, pin_a[1], x_jog, f"x_r{k}_j")
                x_e = x_jog
            vx0, vy0 = m2_to_m3(x_e, pin_a[1], f"x_r{k}_u")
            vx1, vy1 = m2_to_m3(x_e, y_local, f"x_r{k}_lu")
            m3_v(vx0, vy0, vy1, f"x_r{k}_local")
            m2_h(vx1, y_local, x_col_a, f"x_r{k}_to_col")
            vx2, vy2 = m2_to_m3(x_col_a, y_local, f"x_r{k}_cu")
            vx3, vy3 = m2_to_m3(x_col_a, y_face_a, f"x_r{k}_cd")
            m3_v(vx2, vy2, vy3, f"x_r{k}_rise")
            m2_h(x_col_a, y_face_a, x_face_e, f"x_r{k}_ef")
            lift_to_m2(x_face_e, y_face_a, f"x_r{k}_pd", face="W")
            PF.place_pin(top, m1, m1pin, m1txt, x_face_e, y_face_a,
                         f"x_r{k}")
            # b: M2 east in parent gap only (no through-child) [GUARD]
            lift_to_m2(pin_b[0], pin_b[1], f"x_r{k}b_l", face="E")
            x_e = pin_b[0] + 0.70
            x_clear = placed[f"r{k}b"]["bb"].right + 7.0
            m2_h(x_e, pin_b[1], x_clear, f"x_r{k}b_clr")
            m2_h(x_clear, pin_b[1], x_face_e, f"x_r{k}b_ef")
            lift_to_m2(x_face_e, y_face_b, f"x_r{k}b_pd", face="W")
            PF.place_pin(top, m1, m1pin, m1txt, x_face_e, y_face_b,
                         f"x_r{k}b")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_e, y_vdg, "vdg")
        m3_to_m4(x_face_e, y_vdg, "vdg_pin")
        m3_v(x_face_e, y_vdg - 0.1, y_vdg + 0.1, "vdg_pin_stub")
        lift_to_m2(x_face_e, y_vdg, "vdg_m1", face="W")
        via(vs12, x_face_e, y_vdg, "vdg_v12")
        via(vs23, x_face_e, y_vdg, "vdg_v23")
        via(vs34, x_face_e, y_vdg, "vdg_v34")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_w, y_gnd, "gnd")
        via(vs12, x_face_w, y_gnd, "gnd_v12")
        via(vs23, x_face_w, y_gnd, "gnd_v23")
        via(vs34, x_face_w, y_gnd, "gnd_v34")
        m4_h(x_left, y_gnd, x_left + 1.0, "gnd_pin_m4")

    if not stage_ge(stage, "clock"):
        open_pins = []
        if stage == "power":
            for tag, key in ring_seq:
                ps = ("d", "ck", "q") if key == "tspc" else ("a", "y")
                open_pins += [(tag, p) for p in ps]
            for k in range(1, 5):
                open_pins += [(f"o{k}", p) for p in ("a", "y")]
                open_pins += [(f"r{k}a", p) for p in ("d", "ck", "q")]
                open_pins += [(f"r{k}b", p) for p in ("d", "ck", "q")]
        elif stage == "ring":
            open_pins = [("f1", "ck"), ("f2", "ck"), ("f3", "ck"), ("f4", "ck")]
            for k in range(1, 5):
                open_pins += [(f"o{k}", p) for p in ("a", "y")]
                open_pins += [(f"r{k}a", p) for p in ("d", "ck", "q")]
                open_pins += [(f"r{k}b", p) for p in ("d", "ck", "q")]
        elif stage == "retime":
            open_pins = [(f"f{i}", "ck") for i in range(1, 5)]
            for k in range(1, 5):
                open_pins.append((f"r{k}a", "ck"))
                open_pins.append((f"r{k}b", "ck"))
                qa = placed[f"r{k}a"]["pins"]["q"]
                qb = placed[f"r{k}b"]["pins"]["q"]
                PF.place_pin(top, m1, m1pin, m1txt, qa[0], qa[1], f"x_r{k}")
                PF.place_pin(top, m1, m1pin, m1txt, qb[0], qb[1], f"x_r{k}b")
        for tag, pname in open_pins:
            x, y = placed[tag]["pins"][pname]
            PF.place_pin(top, m1, m1pin, m1txt, x, y, f"{tag}_{pname}")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_e, y_vdg, "vdg")
        via(vs12, x_face_e, y_vdg, "vdg_v12")
        via(vs23, x_face_e, y_vdg, "vdg_v23")
        via(vs34, x_face_e, y_vdg, "vdg_v34")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_w, y_gnd, "gnd")
        via(vs12, x_face_w, y_gnd, "gnd_v12")
        via(vs23, x_face_w, y_gnd, "gnd_v23")
        via(vs34, x_face_w, y_gnd, "gnd_v34")

    guard.check_top_shapes(
        top, [(m1, "M1"), (m2, "M2"), (m3, "M3"), (m4, "M4")],
        tag_prefix="scan")

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) * 1e-6
    print(f"{CELL} stage={stage} bbox {bb}; area {area:.5f} mm² [GDS]",
          flush=True)
    print(f"GUARD PASS: {guard.summary()}", flush=True)

    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)

    spice = _spice_for_stage(stage, placed)
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(spice)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage={stage}\narea_mm2={area:.5f}\nguard={guard.summary()}\n")
    print(f"wrote {gds}", flush=True)
    return area


def _spice_for_stage(stage, placed=None):
    leaves = (
        read_leaf_spice("tspc_dff")
        + read_leaf_spice("lo_inv_05_1")
    )
    full_body = """
Xf1 x_q4 x_clk x_q1 vdg gnd tspc_dff
Xi2 x_q1 x_d2 vdg gnd lo_inv_05_1
Xf2 x_d2 x_clk x_q2 vdg gnd tspc_dff
Xi3 x_q2 x_d3 vdg gnd lo_inv_05_1
Xf3 x_d3 x_clk x_q3 vdg gnd tspc_dff
Xi4 x_q3 x_d4 vdg gnd lo_inv_05_1
Xf4 x_d4 x_clk x_q4 vdg gnd tspc_dff
Xo1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xr1a x_q1b x_clk x_r1 vdg gnd tspc_dff
Xr1b x_q1 x_clk x_r1b vdg gnd tspc_dff
Xo2 x_q2 x_q2b vdg gnd lo_inv_05_1
Xr2a x_q2b x_clk x_r2 vdg gnd tspc_dff
Xr2b x_q2 x_clk x_r2b vdg gnd tspc_dff
Xo3 x_q3 x_q3b vdg gnd lo_inv_05_1
Xr3a x_q3b x_clk x_r3 vdg gnd tspc_dff
Xr3b x_q3 x_clk x_r3b vdg gnd tspc_dff
Xo4 x_q4 x_q4b vdg gnd lo_inv_05_1
Xr4a x_q4b x_clk x_r4 vdg gnd tspc_dff
Xr4b x_q4 x_clk x_r4b vdg gnd tspc_dff
"""
    if stage == "power":
        ports = []
        body = []
        specs = list(ring_seq_spice()) + retime_spice_specs()
        for tag, cell, plist in specs:
            ps = plist.split()
            ports.extend(f"{tag}_{p}" for p in ps)
            if cell == "lo_inv_05_1":
                body.append(f"X{tag} {tag}_a {tag}_y vdg gnd {cell}")
            else:
                body.append(
                    f"X{tag} {tag}_d {tag}_ck {tag}_q vdg gnd {cell}")
        return (leaves + f"* stage power\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n"
                + "\n".join(body) + "\n.ends\n")

    if stage == "ring":
        body = """
Xf1 x_q4 f1_ck x_q1 vdg gnd tspc_dff
Xi2 x_q1 x_d2 vdg gnd lo_inv_05_1
Xf2 x_d2 f2_ck x_q2 vdg gnd tspc_dff
Xi3 x_q2 x_d3 vdg gnd lo_inv_05_1
Xf3 x_d3 f3_ck x_q3 vdg gnd tspc_dff
Xi4 x_q3 x_d4 vdg gnd lo_inv_05_1
Xf4 x_d4 f4_ck x_q4 vdg gnd tspc_dff
"""
        ports = ["f1_ck", "f2_ck", "f3_ck", "f4_ck"]
        for k in range(1, 5):
            body += (
                f"Xo{k} o{k}_a o{k}_y vdg gnd lo_inv_05_1\n"
                f"Xr{k}a r{k}a_d r{k}a_ck r{k}a_q vdg gnd tspc_dff\n"
                f"Xr{k}b r{k}b_d r{k}b_ck r{k}b_q vdg gnd tspc_dff\n")
            ports += [f"o{k}_a", f"o{k}_y",
                      f"r{k}a_d", f"r{k}a_ck", f"r{k}a_q",
                      f"r{k}b_d", f"r{k}b_ck", f"r{k}b_q"]
        return (leaves + f"* stage ring\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n" + body + ".ends\n")

    if stage == "retime":
        body = """
Xf1 x_q4 f1_ck x_q1 vdg gnd tspc_dff
Xi2 x_q1 x_d2 vdg gnd lo_inv_05_1
Xf2 x_d2 f2_ck x_q2 vdg gnd tspc_dff
Xi3 x_q2 x_d3 vdg gnd lo_inv_05_1
Xf3 x_d3 f3_ck x_q3 vdg gnd tspc_dff
Xi4 x_q3 x_d4 vdg gnd lo_inv_05_1
Xf4 x_d4 f4_ck x_q4 vdg gnd tspc_dff
Xo1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xr1a x_q1b r1a_ck x_r1 vdg gnd tspc_dff
Xr1b x_q1 r1b_ck x_r1b vdg gnd tspc_dff
Xo2 x_q2 x_q2b vdg gnd lo_inv_05_1
Xr2a x_q2b r2a_ck x_r2 vdg gnd tspc_dff
Xr2b x_q2 r2b_ck x_r2b vdg gnd tspc_dff
Xo3 x_q3 x_q3b vdg gnd lo_inv_05_1
Xr3a x_q3b r3a_ck x_r3 vdg gnd tspc_dff
Xr3b x_q3 r3b_ck x_r3b vdg gnd tspc_dff
Xo4 x_q4 x_q4b vdg gnd lo_inv_05_1
Xr4a x_q4b r4a_ck x_r4 vdg gnd tspc_dff
Xr4b x_q4 r4b_ck x_r4b vdg gnd tspc_dff
"""
        ports = ("f1_ck f2_ck f3_ck f4_ck "
                 "r1a_ck r1b_ck r2a_ck r2b_ck r3a_ck r3b_ck r4a_ck r4b_ck "
                 "x_r1 x_r2 x_r3 x_r4 x_r1b x_r2b x_r3b x_r4b")
        return (leaves + f"* stage retime\n.subckt {CELL} {ports} vdg gnd\n"
                + body + ".ends\n")

    if stage == "clock":
        ports = "x_clk vdg gnd"
        return (leaves + f"* stage clock\n.subckt {CELL} {ports}\n"
                + full_body + ".ends\n")

    # Port order matches SCH (and UHF Johnson) for netgen pin match [LVS]
    ports = ("x_clk x_r1 x_r2 x_r3 x_r4 x_r1b x_r2b x_r3b x_r4b vdg gnd")
    return (leaves + f"* stage full\n.subckt {CELL} {ports}\n"
            + full_body + ".ends\n")


def ring_seq_spice():
    return (
        ("f1", "tspc_dff", "d ck q"),
        ("i2", "lo_inv_05_1", "a y"),
        ("f2", "tspc_dff", "d ck q"),
        ("i3", "lo_inv_05_1", "a y"),
        ("f3", "tspc_dff", "d ck q"),
        ("i4", "lo_inv_05_1", "a y"),
        ("f4", "tspc_dff", "d ck q"),
    )


def retime_spice_specs():
    out = []
    for k in range(1, 5):
        out.append((f"o{k}", "lo_inv_05_1", "a y"))
        out.append((f"r{k}a", "tspc_dff", "d ck q"))
        out.append((f"r{k}b", "tspc_dff", "d ck q"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    print(f"=== build {CELL} stage={args.stage} ===", flush=True)
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())