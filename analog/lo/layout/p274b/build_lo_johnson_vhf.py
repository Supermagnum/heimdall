#!/usr/bin/env python3
"""P3.13 — assemble lo_johnson_vhf from proved leaves [SCH].

Retimer rows sit under the ring. Ring supply drops that would cross those
rows jog in the channel below the ring clock buffers and drop east of the
children.

Children: 12×tspc_dff + 11×lo_inv_05_1 + 2×lo_nand2 + 12×lo_ckbuf_vhf.
  Self-correction: cor3/cord inv; cor1/cor2n lo_nand2 (layout W=2 vs sch unit).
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
# Stacked ckbufs vs ring: unique M3 drop columns [LVS]
BUF_RING_GAP = 26.0
CK_GX_PITCH = 1.5  # > MW+M3.b; 12 cols fit in BUF_RING_GAP=26 [LVS]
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
            ("lo_inv_05_1.gds", "lo_inv_05_1", "inv"),
            ("lo_nand2.gds", "lo_nand2", "nand"),
            ("lo_ckbuf_vhf.gds", "lo_ckbuf_vhf", "ckbuf")):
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
    nand_h = leaves["nand"]["bb"].top - leaves["nand"]["bb"].bottom
    y_ring = 0.0

    def ox_at_left(leaf_key, left_x):
        return left_x - leaves[leaf_key]["bb"].left

    def oy_at_bottom(leaf_key, bot_y):
        return bot_y - leaves[leaf_key]["bb"].bottom

    placed = {}
    # Local ckbufs against each FF [decisions 2026-12-02]: south, .y∥.ck.
    # No west 12-stack (that gave 1014 fF locals). Row pitch fits south bufs.
    buf_h = leaves["ckbuf"]["bb"].top - leaves["ckbuf"]["bb"].bottom
    buf_w = leaves["ckbuf"]["bb"].right - leaves["ckbuf"]["bb"].left
    BUF_FF_GAP = 3.0
    ckbuf_tags = (
        [f"cf{k}" for k in range(1, 5)]
        + [f"cra{k}" for k in range(1, 5)]
        + [f"crb{k}" for k in range(1, 5)]
    )
    # Room under each retimer row for cra/crb [HAND stub ≤20 µm]
    row_h = max(tspc_h, inv_h) + BUF_FF_GAP + buf_h + BUF_FF_GAP + ROW_GAP

    def place_one(tag, key, left_x, bot_y):
        ox = ox_at_left(key, left_x)
        oy = oy_at_bottom(key, bot_y)
        bb, _ = place_inst(leaves[key]["cid"], ox, oy, tag)
        pins = map_pins(leaves[key]["pins"], ox, oy)
        if "vcv" in pins and "vdg" not in pins:
            pins["vdg"] = pins["vcv"]
        placed[tag] = {"bb": bb, "pins": pins, "key": key}
        print(f"  place {tag} bb={bb}", flush=True)
        return bb

    # Correction west of ring (no ckbuf tower) [GUARD]
    cor_seq = (
        ("cor3", "inv"), ("cor1", "nand"),
        ("cor2n", "nand"), ("cord", "inv"),
    )
    x_c = 0.0
    for tag, key in cor_seq:
        bb = place_one(tag, key, x_c, y_ring)
        x_c = bb.right + GAP
    # Extra gap cord→f1 for d1f drop + cf1 supplies (left-7/-9.5) [GUARD][LVS]
    x_c += 14.0

    ring_seq = (
        ("f1", "tspc"),
        ("i2", "inv"), ("f2", "tspc"),
        ("i3", "inv"), ("f3", "tspc"),
        ("i4", "inv"), ("f4", "tspc"),
    )
    x = x_c
    for tag, key in ring_seq:
        bb = place_one(tag, key, x, y_ring)
        # Inv→FF: clear i supply +2/+4.5 and next-FF south-buf left-7/-9.5 [LVS]
        x = bb.right + (18.0 if key == "inv" else GAP)

    # Retimer rows sit under the ring. The ring-to-retimer gap stays unused
    # in x; the vertical channel below the ring clock buffers is the route.
    # Keep the retimer drop columns east of the west clock and ground pins.
    x_ret0 = 0.0
    # o→ra / ra→rb: room for east supplies (+2/+4.5) and south-buf
    # cols at next.left-12/-14.5 (left-7/-9.5 sat on o.y E-face) [LVS]
    RET_SUP_GAP = 24.0
    for k in range(1, 5):
        # Extra drop opens a supply-jog channel under the ring clock buffers.
        y_row = y_ring - k * row_h - 12.0
        xrow = x_ret0
        for tag, key in ((f"o{k}", "inv"), (f"r{k}a", "tspc"),
                         (f"r{k}b", "tspc")):
            bb = place_one(tag, key, xrow, y_row)
            if tag in (f"o{k}", f"r{k}a"):
                xrow = bb.right + RET_SUP_GAP
            else:
                xrow = bb.right + GAP

    def place_ckbuf_south_align_y(ff_tag, btag):
        """South of FF; world .y X = FF .ck X [HAND ≤20 µm stub]."""
        ck_x = placed[ff_tag]["pins"]["ck"][0]
        y_local_x = leaves["ckbuf"]["pins"]["y"][0]
        ox = ck_x - y_local_x
        y_bot = placed[ff_tag]["bb"].bottom - BUF_FF_GAP - buf_h
        oy = oy_at_bottom("ckbuf", y_bot)
        bb, _ = place_inst(leaves["ckbuf"]["cid"], ox, oy, btag)
        pins = map_pins(leaves["ckbuf"]["pins"], ox, oy)
        if "vcv" in pins and "vdg" not in pins:
            pins["vdg"] = pins["vcv"]
        placed[btag] = {"bb": bb, "pins": pins, "key": "ckbuf"}
        print(f"  place {btag} south-align-y of {ff_tag} bb={bb}", flush=True)
        return bb

    for k in range(1, 5):
        place_ckbuf_south_align_y(f"f{k}", f"cf{k}")
        place_ckbuf_south_align_y(f"r{k}a", f"cra{k}")
        place_ckbuf_south_align_y(f"r{k}b", f"crb{k}")

    child_bbs = [p["bb"] for p in placed.values()]
    y_vdg = max(b.top for b in child_bbs) + 6.0
    y_gnd = min(b.bottom for b in child_bbs) - 6.0
    y_ck_rail = y_gnd + 3.0  # clock spine Y when clock stage is built [LVS]
    # West apron: trunk cols at buf.left-7.. and south-buf supplies [DRC M4.b]
    x_left = min(b.left for b in child_bbs) - 12.0
    # Retimer rows under the ring put the q-to-o drop columns west of x=0.
    x_left = min(x_left, placed["o1"]["bb"].left - 8.0 - 9.0 - 4.0)
    x_sup_e = max(b.right for b in child_bbs) + 4.5
    x_ck_e = max(p["bb"].right for p in placed.values()) + 9.0
    # Phase columns stay east of every child. Retimer rows sit under the
    # ring, so a column at rb.right would land on a ring supply drop.
    x_phase_base = max(b.right for b in child_bbs)
    x_phase_e = (x_phase_base + 9.0 + 3.0 * PHASE_XSTEP) + PHASE_FACE_CLEAR
    # Ring supply drops that cross the retimer rows leave east of the children.
    x_free0 = x_phase_e + 4.0
    x_right = max(x_sup_e, x_ck_e, x_phase_e, x_free0 + 48.0) + FACE_IN - HW
    x_face_w = x_left - HW + FACE_IN
    x_face_e = x_right + HW - FACE_IN
    # Channel between the ring clock-buffer bottoms and the first retimer row.
    # Each jogged supply gets its own track so the horizontals do not meet.
    free_i = [0]

    def column_hits_child(gx, y_a, y_b, skip):
        ya, yb = min(y_a, y_b), max(y_a, y_b)
        for tag, info in placed.items():
            if tag == skip:
                continue
            bb = info["bb"]
            if (gx + 0.20 > bb.left and gx - 0.20 < bb.right
                    and yb > bb.bottom and ya < bb.top):
                return True
        return False

    def supply_to_rail(pin, face, rail_y, tag, bb, gx):
        lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_h(pin[0], pin[1], gx, f"{tag}_jog")
        m2_to_m3(gx, pin[1], f"{tag}_u")
        if column_hits_child(gx, pin[1], rail_y, tag.split("_")[0]):
            fx = x_free0 + free_i[0] * 2.0
            y_jog = -36.6 - free_i[0] * 0.70
            free_i[0] += 1
            m3_v(gx, pin[1], y_jog, f"{tag}_vj")
            m2_to_m3(gx, y_jog, f"{tag}_jd")
            m2_h(gx, y_jog, fx, f"{tag}_jh")
            m2_to_m3(fx, y_jog, f"{tag}_ju")
            m3_v(fx, y_jog, rail_y, f"{tag}_v")
            m3_to_m4(fx, rail_y, f"{tag}_4")
        else:
            m3_v(gx, pin[1], rail_y, f"{tag}_v")
            m3_to_m4(gx, rail_y, f"{tag}_4")

    print("power M4 rails", flush=True)
    m4_h(x_left, y_vdg, x_right, "vdg_rail")
    m4_h(x_left, y_gnd, x_right, "gnd_rail")
    # Parent FF for each south ckbuf (M3 V must clear FF X-range) [GUARD]
    buf_parent = {f"cf{k}": f"f{k}" for k in range(1, 5)}
    buf_parent.update({f"cra{k}": f"r{k}a" for k in range(1, 5)})
    buf_parent.update({f"crb{k}": f"r{k}b" for k in range(1, 5)})
    for tag, info in placed.items():
        bb = info["bb"]
        if tag in buf_parent:
            pbb = placed[buf_parent[tag]]["bb"]
            if tag.startswith("cf"):
                # inv→FF GAP=18: left-7/-9.5 sits between inv +2/+4.5 and FF [LVS]
                gx_v, gx_g = pbb.left - 7.0, pbb.left - 9.5
            else:
                # Retime RET_SUP_GAP=24: left-7 sat on o.y; use -12/-14.5 [LVS]
                gx_v, gx_g = pbb.left - 12.0, pbb.left - 14.5
        else:
            gx_v, gx_g = bb.right + 2.0, bb.right + 4.5
        supply_to_rail(info["pins"]["vdg"], "N", y_vdg, f"{tag}_vdg",
                       bb, gx_v)
        supply_to_rail(info["pins"]["gnd"], "S", y_gnd, f"{tag}_gnd",
                       bb, gx_g)

    if stage_ge(stage, "ring"):
        print("ring nets", flush=True)
        def over_top(src, src_face, dst, dst_face, ty, gx_dst, tag):
            """Rise at face-via X (stays in GAP; no jog through next child)."""
            vx, vy = lift_to_m2(src[0], src[1], f"{tag}_s", face=src_face)
            m2_to_m3(vx, vy, f"{tag}_su")
            m3_v(vx, vy, ty, f"{tag}_sr")
            m2_to_m3(vx, ty, f"{tag}_st")
            m2_h(vx, ty, gx_dst, f"{tag}_trk")
            m2_to_m3(gx_dst, ty, f"{tag}_du")
            m3_v(gx_dst, ty, dst[1], f"{tag}_dd")
            m2_to_m3(gx_dst, dst[1], f"{tag}_dt")
            m2_h(gx_dst, dst[1], dst[0], f"{tag}_dj")
            lift_to_m2(dst[0], dst[1], f"{tag}_d", face=dst_face)

        # i→f over-top drop east of cf supplies (left-7/-9.5), west of FF [LVS]
        y_ring_ot = y_vdg + 14.0
        signal_ew(placed["f1"]["pins"]["q"], placed["i2"]["pins"]["a"],
                  "q1_a", x_via=placed["f1"]["bb"].right + 7.0)
        over_top(placed["i2"]["pins"]["y"], "E",
                 placed["f2"]["pins"]["d"], "W",
                 y_ring_ot + 0.0, placed["f2"]["bb"].left - 5.0, "d2_f2")
        signal_ew(placed["f2"]["pins"]["q"], placed["i3"]["pins"]["a"],
                  "q2_a", x_via=placed["f2"]["bb"].right + 7.0)
        over_top(placed["i3"]["pins"]["y"], "E",
                 placed["f3"]["pins"]["d"], "W",
                 y_ring_ot + 2.0, placed["f3"]["bb"].left - 5.0, "d3_f3")
        signal_ew(placed["f3"]["pins"]["q"], placed["i4"]["pins"]["a"],
                  "q3_a", x_via=placed["f3"]["bb"].right + 7.0)
        over_top(placed["i4"]["pins"]["y"], "E",
                 placed["f4"]["pins"]["d"], "W",
                 y_ring_ot + 4.0, placed["f4"]["bb"].left - 5.0, "d4_f4")
        # Self-correction: D1 = Q4 & ~(Q2 & ~Q3); no q4→f1.d wrap [SCH]
        # Over-top tracks — correction sits west of ring; EW at pin Y would
        # strap through siblings [GUARD].
        print("correction nets", flush=True)
        # Y band above retime trunks (y_vdg+3..+12). Unique drop X per net
        # when two nets enter the same cell (nand a vs b) [LVS].
        y0 = y_vdg + 20.0
        over_top(placed["cor3"]["pins"]["y"], "E",
                 placed["cor1"]["pins"]["b"], "W",
                 y0 + 0.0, placed["cor1"]["bb"].left - 2.0, "qc3b")
        over_top(placed["cor1"]["pins"]["y"], "E",
                 placed["cor2n"]["pins"]["b"], "W",
                 y0 + 2.0, placed["cor2n"]["bb"].left - 2.0, "nx")
        over_top(placed["cor2n"]["pins"]["y"], "E",
                 placed["cord"]["pins"]["a"], "W",
                 y0 + 4.0, placed["cord"]["bb"].left - 2.0, "d1n")
        over_top(placed["f3"]["pins"]["q"], "E",
                 placed["cor3"]["pins"]["a"], "W",
                 y0 + 6.0, placed["cor3"]["bb"].left - 2.0, "q3c")
        over_top(placed["f2"]["pins"]["q"], "E",
                 placed["cor1"]["pins"]["a"], "W",
                 y0 + 8.0, placed["cor1"]["bb"].left - 4.0, "q2c")
        over_top(placed["f4"]["pins"]["q"], "E",
                 placed["cor2n"]["pins"]["a"], "W",
                 y0 + 10.0, placed["cor2n"]["bb"].left - 4.0, "q4c")
        # Drop in cord↔f1 gap, clear of cf1 supplies at f1.left-7/-9.5 [LVS]
        over_top(placed["cord"]["pins"]["y"], "E",
                 placed["f1"]["pins"]["d"], "W",
                 y0 + 12.0, placed["f1"]["bb"].left - 12.0, "d1f")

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
        print("ckbuf local branches [decisions 2026-12-02]", flush=True)
        # Compact trunk [PEX-RC]: shared M2 bus under ring cf*; per-row
        # M2 under retimer cra/crb; one M3 spine at retimer-west (no
        # 4× long west stubs from each cf to a far column).
        x_trk_ret = min(placed[f"o{k}"]["bb"].left for k in range(1, 5)) - 7.0

        def tap_ain_to_yclear(btag):
            ain = placed[btag]["pins"]["a"]
            bb = placed[btag]["bb"]
            y_clear = bb.bottom - 2.0
            lift_to_m2(ain[0], ain[1], f"{btag}_ain_p", face="W")
            m2_to_m3(ain[0], ain[1], f"{btag}_ain_u")
            m3_v(ain[0], ain[1], y_clear, f"{btag}_ain_sv")
            m2_to_m3(ain[0], y_clear, f"{btag}_ain_sd")
            return ain[0], y_clear

        ring_pts = []
        for k in range(1, 5):
            ring_pts.append(tap_ain_to_yclear(f"cf{k}"))
        y_ring_bus = ring_pts[0][1]
        m2_h(min(p[0] for p in ring_pts), y_ring_bus,
             max(p[0] for p in ring_pts), "clk_bus_ring")

        ret_row_ys = []
        for k in range(1, 5):
            xa, ya = tap_ain_to_yclear(f"cra{k}")
            xb, yb = tap_ain_to_yclear(f"crb{k}")
            ybuss = ya
            m2_h(min(xa, xb), ybuss, max(xa, xb), f"clk_bus_r{k}")
            m2_h(min(xa, xb), ybuss, x_trk_ret, f"clk_to_spine_r{k}")
            m2_to_m3(x_trk_ret, ybuss, f"clk_spine_tap_r{k}")
            ret_row_ys.append(ybuss)

        # Link ring bus east to retimer spine (short vs west-column stubs)
        x_ring_e = max(p[0] for p in ring_pts)
        m2_h(x_ring_e, y_ring_bus, x_trk_ret, "clk_ring_to_spine")
        m2_to_m3(x_trk_ret, y_ring_bus, "clk_spine_tap_ring")
        m3_v(x_trk_ret, min(ret_row_ys + [y_ring_bus]),
             max(ret_row_ys + [y_ring_bus]), "clk_spine_ret")

        y_ck = y_ring_bus
        x_clk_pin = x_face_w
        m2_h(x_clk_pin, y_ck, min(p[0] for p in ring_pts), "clk_to_pin")
        lift_to_m2(x_clk_pin, y_ck, "clk_pin", face="E")
        PF.place_pin(top, m1, m1pin, m1txt, x_clk_pin, y_ck, "x_clk")

        pex_labels = []

        def route_south_short(btag, fftag, net_tag):
            """South buf .y→FF.ck in buf–FF gap; .y X-aligned to .ck [HAND]."""
            src = placed[btag]["pins"]["y"]
            sbb = placed[btag]["bb"]
            ck = placed[fftag]["pins"]["ck"]
            fbb = placed[fftag]["bb"]
            y_gap = round(0.5 * (sbb.top + fbb.bottom), 2)
            gx = sbb.right + 1.0
            lift_to_m2(src[0], src[1], f"{net_tag}_yp", face="E")
            m2_h(src[0], src[1], gx, f"{net_tag}_yj")
            m2_to_m3(gx, src[1], f"{net_tag}_yu")
            m3_v(gx, src[1], y_gap, f"{net_tag}_yv")
            m2_to_m3(gx, y_gap, f"{net_tag}_yd")
            vx, vy = lift_to_m2(ck[0], ck[1], f"{net_tag}_ckp", face="S")
            m2_to_m3(vx, vy, f"{net_tag}_cku")
            m3_v(vx, vy, y_gap, f"{net_tag}_ckv")
            m2_to_m3(vx, y_gap, f"{net_tag}_ckd")
            m2_h(gx, y_gap, vx, f"{net_tag}_bus")
            pex_labels.append((f"x_{net_tag}", 0.5 * (gx + vx), y_gap))

        buf_routes = (
            ("cf1", "f1", "ck_f1"),
            ("cf2", "f2", "ck_f2"),
            ("cf3", "f3", "ck_f3"),
            ("cf4", "f4", "ck_f4"),
            ("cra1", "r1a", "ck_ra1"),
            ("cra2", "r2a", "ck_ra2"),
            ("cra3", "r3a", "ck_ra3"),
            ("cra4", "r4a", "ck_ra4"),
            ("crb1", "r1b", "ck_rb1"),
            ("crb2", "r2b", "ck_rb2"),
            ("crb3", "r3b", "ck_rb3"),
            ("crb4", "r4b", "ck_rb4"),
        )
        for btag, fftag, net in buf_routes:
            route_south_short(btag, fftag, net)
        open(os.path.join(OUT, f"{CELL}_pex_labels.txt"), "w").write(
            "".join(f"{n} {x:.3f} {y:.3f}\n" for n, x, y in pex_labels))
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
        # Dummy M2 load plates: equal L east so every pin (and vdg) sits on
        # bbox.right; C via plate H (unequal L + spine stubs re-skewed;
        # west plates hit children) [PEX-RC / GUARD / LVS]. dens ≈ 0.0205.
        # H from equal-L PEX pass (x_r4 thin strap sets floor ≈ 56.7 fF)
        # [PEX-RC].
        C_TGT = 56.74
        DENS = 0.0205
        # Prior equal-L measured C → residual H bump [PEX-RC]
        C_NOW = {
            1: 52.608, 2: 52.505, 3: 53.845, 4: 56.743,
            "1b": 54.379, "2b": 54.384, "3b": 54.382, "4b": 54.347,
        }
        H_NOW = {
            1: 7.71, 2: 5.46, 3: 3.62, 4: 0.04,
            "1b": 18.08, "2b": 18.08, "3b": 18.11, "4b": 18.17,
        }
        P_L = 107.8
        Y_PL_PITCH = 12.0

        def plate_h(key, h_max):
            need = max(0.0, C_TGT - C_NOW[key])
            return min(h_max, H_NOW[key] + need / DENS / P_L)

        face_pins_a = {}
        face_pins_b = {}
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
            x_col_a = (x_phase_base + 9.0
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
            face_pins_a[k] = (x_face_e, y_face_a)
            # b: M2 east in parent gap only (no through-child) [GUARD]
            lift_to_m2(pin_b[0], pin_b[1], f"x_r{k}b_l", face="E")
            x_e = pin_b[0] + 0.70
            x_clear = x_phase_base + 7.0
            m2_h(x_e, pin_b[1], x_clear, f"x_r{k}b_clr")
            m2_h(x_clear, pin_b[1], x_face_e, f"x_r{k}b_ef")
            lift_to_m2(x_face_e, y_face_b, f"x_r{k}b_pd", face="W")
            face_pins_b[k] = (x_face_e, y_face_b)

        x_pin_e = x_face_e + 1.0 + P_L
        print(f"phase C match equal-L={P_L:.1f} M2 → {C_TGT:.2f} fF "
              f"pin_e={x_pin_e:.1f}", flush=True)
        for k in range(1, 5):
            xa, ya = face_pins_a[k]
            name = f"x_r{k}"
            p_h = plate_h(k, 10.0)
            need = max(0.0, C_TGT - C_NOW[k])
            # Unique M3 column + private Y north of face cluster [LVS]
            x_col = xa + 2.0 + (k - 1) * 3.0
            y_pl = y_vdg + 28.0 + (k - 1) * Y_PL_PITCH
            m2_h(xa, ya, x_col, f"{name}_pc")
            m2_to_m3(x_col, ya, f"{name}_pu")
            m2_to_m3(x_col, y_pl, f"{name}_pd2")
            m3_v(x_col, ya, y_pl, f"{name}_pv")
            # Equal-L plate from common x0 to pin_e [GUARD]
            x0 = x_face_e + 1.0
            m2_h(x_col, y_pl, x0, f"{name}_to_pl")
            box(m2, x0, y_pl - max(0.5 * p_h, HW), x_pin_e,
                y_pl + max(0.5 * p_h, HW), f"{name}_p2", "M2")
            via(vs12, x_pin_e, y_pl, f"{name}_p12")
            box(m1, x_pin_e - 0.25, y_pl - 0.25, x_pin_e + 0.25,
                y_pl + 0.25, f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_pin_e, y_pl, name)
            print(f"  {name} L={P_L:.1f} H={p_h:.2f} need={need:.2f}fF "
                  f"y={y_pl:.1f}", flush=True)
            xb, yb = face_pins_b[k]
            name_b = f"x_r{k}b"
            need_b = max(0.0, C_TGT - C_NOW[f"{k}b"])
            p_h_b = plate_h(f"{k}b", 20.0)
            x0 = xb + 1.0
            box(m2, x0, yb - max(0.5 * p_h_b, HW), x_pin_e,
                yb + max(0.5 * p_h_b, HW), f"{name_b}_p2", "M2")
            m2_h(xb, yb, x0 + 0.5, f"{name_b}_ptie")
            via(vs12, x_pin_e, yb, f"{name_b}_p12")
            box(m1, x_pin_e - 0.25, yb - 0.25, x_pin_e + 0.25,
                yb + 0.25, f"{name_b}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_pin_e, yb, name_b)
            print(f"  {name_b} L={P_L:.1f} H={p_h_b:.2f} "
                  f"need={need_b:.2f}fF", flush=True)
        # vdg on same east spine [GUARD]
        m4_h(x_face_e, y_vdg, x_pin_e, "vdg_to_spine")
        m3_to_m4(x_pin_e, y_vdg, "vdg_pin")
        m3_v(x_pin_e, y_vdg - 0.1, y_vdg + 0.1, "vdg_pin_stub")
        lift_to_m2(x_pin_e, y_vdg, "vdg_m1", face="W")
        via(vs12, x_pin_e, y_vdg, "vdg_v12")
        via(vs23, x_pin_e, y_vdg, "vdg_v23")
        via(vs34, x_pin_e, y_vdg, "vdg_v34")
        PF.place_pin(top, m1, m1pin, m1txt, x_pin_e, y_vdg, "vdg")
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
            for tag, key in (
                    ("cor3", "inv"), ("cor1", "nand"),
                    ("cor2n", "nand"), ("cord", "inv")):
                if key == "nand":
                    open_pins += [(tag, p) for p in ("a", "b", "y")]
                else:
                    open_pins += [(tag, p) for p in ("a", "y")]
            for btag in ckbuf_tags:
                open_pins += [(btag, p) for p in ("a", "y")]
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
        + read_leaf_spice("lo_nand2")
        + read_leaf_spice("lo_ckbuf_vhf")
    )
    ck_lines = "\n".join(
        f"X{bt} x_clk x_ck_{net} vdg gnd lo_ckbuf_vhf"
        for bt, net in (
            *((f"cf{k}", f"f{k}") for k in range(1, 5)),
            *((f"cra{k}", f"ra{k}") for k in range(1, 5)),
            *((f"crb{k}", f"rb{k}") for k in range(1, 5)),
        ))
    cor_lines = """
Xcor3 x_q3 x_qc3b vdg gnd lo_inv_05_1
Xcor1 x_q2 x_qc3b x_nx vdg gnd lo_nand2
Xcor2n x_q4 x_nx x_d1n vdg gnd lo_nand2
Xcord x_d1n x_d1 vdg gnd lo_inv_05_1"""
    ring_core = """
Xf1 x_d1 x_ck_f1 x_q1 vdg gnd tspc_dff
Xi2 x_q1 x_d2 vdg gnd lo_inv_05_1
Xf2 x_d2 x_ck_f2 x_q2 vdg gnd tspc_dff
Xi3 x_q2 x_d3 vdg gnd lo_inv_05_1
Xf3 x_d3 x_ck_f3 x_q3 vdg gnd tspc_dff
Xi4 x_q3 x_d4 vdg gnd lo_inv_05_1
Xf4 x_d4 x_ck_f4 x_q4 vdg gnd tspc_dff"""
    retime_lines = "\n".join(
        f"Xo{k} x_q{k} x_q{k}b vdg gnd lo_inv_05_1\n"
        f"Xr{k}a x_q{k}b x_ck_ra{k} x_r{k} vdg gnd tspc_dff\n"
        f"Xr{k}b x_q{k} x_ck_rb{k} x_r{k}b vdg gnd tspc_dff"
        for k in range(1, 5))
    full_body = (
        ck_lines + "\n" + ring_core + cor_lines + "\n" + retime_lines + "\n"
    )

    if stage == "power":
        ports = []
        body = []
        specs = (list(ckbuf_spice_specs()) + list(cor_spice_specs())
                 + list(ring_seq_spice()) + retime_spice_specs())
        for tag, cell, plist in specs:
            ps = plist.split()
            ports.extend(f"{tag}_{p}" for p in ps)
            if cell == "lo_inv_05_1":
                body.append(f"X{tag} {tag}_a {tag}_y vdg gnd {cell}")
            elif cell == "lo_nand2":
                body.append(
                    f"X{tag} {tag}_a {tag}_b {tag}_y vdg gnd {cell}")
            elif cell == "lo_ckbuf_vhf":
                body.append(f"X{tag} {tag}_a {tag}_y vdg gnd {cell}")
            else:
                body.append(
                    f"X{tag} {tag}_d {tag}_ck {tag}_q vdg gnd {cell}")
        return (leaves + f"* stage power\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n"
                + "\n".join(body) + "\n.ends\n")

    if stage == "ring":
        body = """
Xf1 x_d1 f1_ck x_q1 vdg gnd tspc_dff
Xi2 x_q1 x_d2 vdg gnd lo_inv_05_1
Xf2 x_d2 f2_ck x_q2 vdg gnd tspc_dff
Xi3 x_q2 x_d3 vdg gnd lo_inv_05_1
Xf3 x_d3 f3_ck x_q3 vdg gnd tspc_dff
Xi4 x_q3 x_d4 vdg gnd lo_inv_05_1
Xf4 x_d4 f4_ck x_q4 vdg gnd tspc_dff
""" + cor_lines + "\n"
        ports = ["f1_ck", "f2_ck", "f3_ck", "f4_ck"]
        for k in range(1, 5):
            body += (
                f"Xo{k} o{k}_a o{k}_y vdg gnd lo_inv_05_1\n"
                f"Xr{k}a r{k}a_d r{k}a_ck r{k}a_q vdg gnd tspc_dff\n"
                f"Xr{k}b r{k}b_d r{k}b_ck r{k}b_q vdg gnd tspc_dff\n")
            ports += [f"o{k}_a", f"o{k}_y",
                      f"r{k}a_d", f"r{k}a_ck", f"r{k}a_q",
                      f"r{k}b_d", f"r{k}b_ck", f"r{k}b_q"]
        for btag in ckbuf_tags_list():
            body += f"X{btag} {btag}_a {btag}_y vdg gnd lo_ckbuf_vhf\n"
            ports += [f"{btag}_a", f"{btag}_y"]
        return (leaves + f"* stage ring\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n" + body + ".ends\n")

    if stage == "retime":
        body = """
Xf1 x_d1 f1_ck x_q1 vdg gnd tspc_dff
Xi2 x_q1 x_d2 vdg gnd lo_inv_05_1
Xf2 x_d2 f2_ck x_q2 vdg gnd tspc_dff
Xi3 x_q2 x_d3 vdg gnd lo_inv_05_1
Xf3 x_d3 f3_ck x_q3 vdg gnd tspc_dff
Xi4 x_q3 x_d4 vdg gnd lo_inv_05_1
Xf4 x_d4 f4_ck x_q4 vdg gnd tspc_dff
""" + cor_lines + """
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


def ckbuf_tags_list():
    return (
        [f"cf{k}" for k in range(1, 5)]
        + [f"cra{k}" for k in range(1, 5)]
        + [f"crb{k}" for k in range(1, 5)]
    )


def ckbuf_spice_specs():
    return [(t, "lo_ckbuf_vhf", "a y") for t in ckbuf_tags_list()]


def cor_spice_specs():
    return (
        ("cor3", "lo_inv_05_1", "a y"),
        ("cor1", "lo_nand2", "a b y"),
        ("cor2n", "lo_nand2", "a b y"),
        ("cord", "lo_inv_05_1", "a y"),
    )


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