#!/usr/bin/env python3
"""P2.7.4b — assemble lo_johnson_uhf from proved leaves [SCH schematic final].

Children: 2×tspc_dff + 2×lo_inv_05_1 + 4×lo_nand2 + 4×tspc_dff_r
  + 3 ckbufs (each lo_inv_3_6 → lo_inv_6_12): cf1|cf2|cr.
Clock: x_clk trunk → buffers; f1←x_ck_f1, f2←x_ck_f2, r*←x_ck_r.
Stages (--stage): power | ring | nand | retime | clock | full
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
CELL = "lo_johnson_uhf"
GAP = 10.0
MW = 0.40
HW = 0.5 * MW
M1_PAD = 0.50
FACE_IN = 0.25
VIA_PITCH = 0.42
STAGES = ("power", "ring", "nand", "retime", "clock", "full")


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
    # Unique cell name per instance type copy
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

    # Load leaf masters (one cell def each; multiple instances OK)
    leaves = {}
    for gds, cname, key in (
            ("tspc_dff.gds", "tspc_dff", "tspc"),
            ("tspc_dff_r.gds", "tspc_dff_r", "tspc_r"),
            ("lo_nand2.gds", "lo_nand2", "nand"),
            ("lo_inv_05_1.gds", "lo_inv_05_1", "inv"),
            ("lo_ckbuf_uhf.gds", "lo_ckbuf_uhf", "ckbuf")):
        cid = load_cell(ly, gds, cname, as_name=f"_{key}_master")
        bb0 = ly.cell(cid).bbox().to_dtype(ly.dbu)
        pins0 = parse_pins(ly, cid, m1txt)
        leaves[key] = {"cid": cid, "bb": bb0, "pins": pins0}
        print(f"  leaf {key} bb0={bb0} pins={sorted(pins0)}", flush=True)
    # Strip leaf pin texts so only parent ports remain [netgen]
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
        # Via12 in the gap outside the face: leaf pins may be M1-only
        # (lo_nand2.b), and on-pin vias hit leaf V1 (V1.a/b) [LVS][DRC].
        m1_pad(x, y, f"{tag}_m1", face=face)
        box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2pin", "M2")
        # gap - 2*HW >= M2.b (0.21): 0.70 - 0.40 = 0.30 [DRC]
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
            # Default mid-X can land on supply spines (right+2/+4.5) [DRC M3.b]
            x_mid = (x_via if x_via is not None
                     else 0.5 * (pin_a[0] + pin_b[0]))
            m2_h(pin_a[0], ya, x_mid, f"{tag}_h1")
            vx_u, vy_u = m2_to_m3(x_mid, ya, f"{tag}_up")
            vx_d, vy_d = m2_to_m3(vx_u, yb, f"{tag}_dn")
            m3_v(vx_u, vy_u, vy_d, f"{tag}_v")
            m2_h(vx_d, vy_d, pin_b[0], f"{tag}_h2")
        print(f"  {tag} EW", flush=True)

    def signal_to_track(pin, face, track_y, tag):
        """Lift pin to M2, jog with M3 to track_y, leave M2 at track."""
        x, y = pin
        lift_to_m2(x, y, f"{tag}_p", face=face)
        if abs(y - track_y) < 0.05:
            return x, track_y
        m2_to_m3(x, y, f"{tag}_up")
        m3_v(x, y, track_y, f"{tag}_v")
        m2_to_m3(x, track_y, f"{tag}_dn")
        return x, track_y

    # ---- Place children ----
    # Ring row west: f1 | i1 | f2 | i2
    # Decode east (not under ring — keeps M3 supply/clock in clear gaps) [GUARD]
    tspc_r_w = leaves["tspc_r"]["bb"].right - leaves["tspc_r"]["bb"].left
    nand_w = leaves["nand"]["bb"].right - leaves["nand"]["bb"].left
    tspc_r_h = leaves["tspc_r"]["bb"].top - leaves["tspc_r"]["bb"].bottom
    nand_h = leaves["nand"]["bb"].top - leaves["nand"]["bb"].bottom
    row_h = max(tspc_r_h, nand_h) + GAP

    y_ring = 0.0

    def ox_at_left(leaf_key, left_x):
        return left_x - leaves[leaf_key]["bb"].left

    def oy_at_bottom(leaf_key, bot_y):
        return bot_y - leaves[leaf_key]["bb"].bottom

    placed = {}
    # Local ckbufs against FF groups [decisions 2026-12-02].
    # S-face ck sits mid-south of TSPC: place cf* south with .y X-aligned to
    # .ck (≤~20 µm stub). cr in nand↔retime gap, .y aligned to r*.ck [HAND].
    buf_h = (leaves["ckbuf"]["bb"].top - leaves["ckbuf"]["bb"].bottom)
    buf_w = (leaves["ckbuf"]["bb"].right - leaves["ckbuf"]["bb"].left)
    BUF_FF_GAP = 3.0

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

    x = 0.0
    for tag, key in (("f1", "tspc"), ("i1", "inv"), ("f2", "tspc"),
                     ("i2", "inv")):
        bb = place_one(tag, key, x, y_ring)
        x = bb.right + GAP

    def place_ckbuf_south_align_y(ff_tag, btag):
        """South of FF; world .y X = FF .ck X for minimum stub [HAND]."""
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
        print(f"  place {btag} south-align-y bb={bb}", flush=True)
        return bb

    place_ckbuf_south_align_y("f1", "cf1")
    place_ckbuf_south_align_y("f2", "cf2")

    # Decode stacked SE of ring (standard nand|retime gap) [GUARD]
    ring_right = placed["i2"]["bb"].right
    # i2: +2/+4.5 supply, +7 trunk; drops need ≥2 µm past that [LVS][DRC M3.b]
    x_dec0 = ring_right + 22.0
    for k in range(4):
        y_row = y_ring - k * row_h
        gbb = place_one(f"g{k}", "nand", x_dec0, y_row)
        place_one(f"r{k}", "tspc_r", gbb.right + GAP, y_row)

    # cr south of retimer stack; .y X = r*.ck X (shared column) [HAND]
    ck_x = placed["r0"]["pins"]["ck"][0]
    y_local_x = leaves["ckbuf"]["pins"]["y"][0]
    ox = ck_x - y_local_x
    r_bot = min(placed[f"r{k}"]["bb"].bottom for k in range(4))
    cr_bot = r_bot - BUF_FF_GAP - buf_h
    oy = oy_at_bottom("ckbuf", cr_bot)
    bb, _ = place_inst(leaves["ckbuf"]["cid"], ox, oy, "cr")
    pins = map_pins(leaves["ckbuf"]["pins"], ox, oy)
    if "vcv" in pins and "vdg" not in pins:
        pins["vdg"] = pins["vcv"]
    placed["cr"] = {"bb": bb, "pins": pins, "key": "ckbuf"}
    print(f"  place cr south-of-retimers bb={bb}", flush=True)

    child_bbs = [p["bb"] for p in placed.values()]
    y_vdg = max(b.top for b in child_bbs) + 6.0
    y_gnd = min(b.bottom for b in child_bbs) - 6.0
    # West apron covers ckbuf supply (left-4.5) + trunk cols (left-7..) [DRC M4.b]
    x_left = min(b.left for b in child_bbs) - 12.0
    x_sup_e = max(b.right for b in child_bbs) + 4.5
    x_ck_e = max(placed[f"r{k}"]["bb"].right for k in range(4)) + 9.0
    x_phase_e = max(placed[f"r{k}"]["bb"].right for k in range(4)) + 7.0
    x_right = max(x_sup_e, x_ck_e, x_phase_e) + FACE_IN - HW
    # Face pins at FACE_IN inside M4 rail AABB (rail half-width HW) [DS]
    x_face_w = x_left - HW + FACE_IN
    x_face_e = x_right + HW - FACE_IN

    def supply_to_rail(pin, face, rail_y, tag, bb, gx):
        """Face stub → M2 jog to gap X → M3 in gap → M4 rail (no through-child)."""
        lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_h(pin[0], pin[1], gx, f"{tag}_jog")
        m2_to_m3(gx, pin[1], f"{tag}_u")
        m3_v(gx, pin[1], rail_y, f"{tag}_v")
        m3_to_m4(gx, rail_y, f"{tag}_4")

    # ---- power: M4 rails + separate gap spines for vdg vs gnd [LVS] ----
    print("power M4 rails", flush=True)
    m4_h(x_left, y_vdg, x_right, "vdg_rail")
    m4_h(x_left, y_gnd, x_right, "gnd_rail")
    for tag, info in placed.items():
        bb = info["bb"]
        # South-of-FF bufs: M3 V must clear the parent FF X-range [GUARD]
        if tag == "cf1":
            gx_v = placed["f1"]["bb"].left - 2.0
            gx_g = placed["f1"]["bb"].left - 4.5
        elif tag == "cf2":
            gx_v = placed["f2"]["bb"].left - 2.0
            gx_g = placed["f2"]["bb"].left - 4.5
        elif tag == "cr":
            gx_v = placed["r0"]["bb"].left - 2.0
            gx_g = placed["r0"]["bb"].left - 4.5
        else:
            gx_v, gx_g = bb.right + 2.0, bb.right + 4.5
        supply_to_rail(info["pins"]["vdg"], "N", y_vdg, f"{tag}_vdg",
                       bb, gx_v)
        supply_to_rail(info["pins"]["gnd"], "S", y_gnd, f"{tag}_gnd",
                       bb, gx_g)

    # ---- ring nets ----
    if stage_ge(stage, "ring"):
        print("ring nets", flush=True)
        # f1.q → i1.a (clear f1 supply spines) [DRC]
        signal_ew(placed["f1"]["pins"]["q"], placed["i1"]["pins"]["a"],
                  "q1_a", x_via=placed["f1"]["bb"].right + 7.0)
        # i1.y → f2.d
        signal_ew(placed["i1"]["pins"]["y"], placed["f2"]["pins"]["d"],
                  "q1b_d", x_via=placed["i1"]["bb"].right + 7.0)
        # f2.q → i2.a
        signal_ew(placed["f2"]["pins"]["q"], placed["i2"]["pins"]["a"],
                  "q2_a", x_via=placed["f2"]["bb"].right + 7.0)
        # wrap: f2.q → f1.d south of local ckbufs [GUARD]
        y_q2 = min(placed[t]["bb"].bottom for t in ("cf1", "cf2")) - 4.0
        gx_q2 = placed["f2"]["bb"].right + 7.0
        # Clear cf1 supply spines at f1.left-2/-4.5 [LVS]
        gx_d1 = placed["f1"]["bb"].left - 7.0
        for tag, pin, face, gx in (
                ("q2t", placed["f2"]["pins"]["q"], "E", gx_q2),
                ("d1t", placed["f1"]["pins"]["d"], "W", gx_d1)):
            lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
            m2_h(pin[0], pin[1], gx, f"{tag}_jog")
            m2_to_m3(gx, pin[1], f"{tag}_u")
            m3_v(gx, pin[1], y_q2, f"{tag}_v")
            m2_to_m3(gx, y_q2, f"{tag}_d")
        m2_h(gx_q2, y_q2, gx_d1, "q2_to_d1")

    # ---- nand inputs from ring phases (over-the-top tracks; no through-child) ----
    if stage_ge(stage, "nand"):
        print("nand inputs", flush=True)
        src = {
            "q1": placed["f1"]["pins"]["q"],
            "q1b": placed["i1"]["pins"]["y"],
            "q2": placed["f2"]["pins"]["q"],
            "q2b": placed["i2"]["pins"]["y"],
        }
        # Per-phase trunk Y above M4 vdg rail (2 µm pitch > M2.b) [DRC]
        trunk = {
            "q1": y_vdg + 2.0,
            "q1b": y_vdg + 4.0,
            "q2": y_vdg + 6.0,
            "q2b": y_vdg + 8.0,
        }
        # Lift each source once to its trunk. Rise X must NOT reuse supply
        # spines (vdg=bb.right+2, gnd=bb.right+4.5) or signal shorts to
        # vdg/gnd and LVS drops MOSFET (S=D) — netgen lost inv W=0.5 [LVS].
        trunk_x = {}
        for name, spin in src.items():
            ty = trunk[name]
            lift_to_m2(spin[0], spin[1], f"{name}_s", face="E")
            src_bb = {"q1": placed["f1"]["bb"], "q1b": placed["i1"]["bb"],
                      "q2": placed["f2"]["bb"], "q2b": placed["i2"]["bb"]}[name]
            gx = src_bb.right + 7.0
            m2_h(spin[0], spin[1], gx, f"{name}_jog")
            vx_u, vy_u = m2_to_m3(gx, spin[1], f"{name}_u")
            vx_d, vy_d = m2_to_m3(vx_u, ty, f"{name}_dn")
            m3_v(vx_u, vy_u, vy_d, f"{name}_rise")
            trunk_x[name] = vx_d
        # One M3 drop X per phase net. Rows share pin X, so per-pin
        # xa=pin_a-2 would put q1 and q1b on the same column and short
        # them (inv a↔y, D=G on W=0.5 NMOS) [LVS].
        x_dec = min(placed[f"g{k}"]["bb"].left for k in range(4))
        drop_x = {
            "q1": x_dec - 8.0,
            "q1b": x_dec - 6.0,
            "q2": x_dec - 4.0,
            "q2b": x_dec - 2.0,
        }
        pairs = [("q1", "q2b"), ("q1", "q2"), ("q1b", "q2"), ("q1b", "q2b")]
        for k, (sa, sb) in enumerate(pairs):
            for label, sname, npin in (
                    (f"g{k}a", sa, placed[f"g{k}"]["pins"]["a"]),
                    (f"g{k}b", sb, placed[f"g{k}"]["pins"]["b"])):
                ty = trunk[sname]
                xcol = drop_x[sname]
                m2_h(trunk_x[sname], ty, xcol, f"{label}_trk")
                trunk_x[sname] = max(trunk_x[sname], xcol)
                vx_u, vy_u = m2_to_m3(xcol, ty, f"{label}_u")
                vx_d, vy_d = m2_to_m3(vx_u, npin[1], f"{label}_d")
                m3_v(vx_u, vy_u, vy_d, f"{label}_v")
                m2_h(vx_d, vy_d, npin[0], f"{label}_h1")
                lift_to_m2(npin[0], npin[1], f"{label}_n", face="W")

    # ---- nand.y → retimer.d ----
    if stage_ge(stage, "retime"):
        print("nand→retimer", flush=True)
        for k in range(4):
            # Clear nand supply spines in the nand↔retime gap [DRC]
            x_via = placed[f"g{k}"]["bb"].right + 7.0
            signal_ew(placed[f"g{k}"]["pins"]["y"],
                      placed[f"r{k}"]["pins"]["d"], f"n{k}_d",
                      x_via=x_via)

    # ---- clock: short trunk to local bufs; short branches to FF.ck ----
    if stage_ge(stage, "clock"):
        print("ckbuf local branches [decisions 2026-12-02]", flush=True)
        y_ck = y_gnd + 3.0
        # Trunk: each buf .a on private W column (clear of left-side supplies) [LVS]
        ain_xs = []
        for i, btag in enumerate(("cf1", "cf2", "cr")):
            ain = placed[btag]["pins"]["a"]
            bb = placed[btag]["bb"]
            gx = bb.left - 7.0 - i * 1.5
            y_clear = bb.bottom - 2.0
            lift_to_m2(ain[0], ain[1], f"{btag}_ain_p", face="W")
            m2_h(ain[0], ain[1], gx, f"{btag}_ain_jog")
            m2_to_m3(gx, ain[1], f"{btag}_ain_u")
            m3_v(gx, ain[1], y_clear, f"{btag}_ain_sv")
            m2_to_m3(gx, y_clear, f"{btag}_ain_sd")
            m3_v(gx, y_clear, y_ck, f"{btag}_ain_tv")
            m2_to_m3(gx, y_ck, f"{btag}_ain_td")
            ain_xs.append(gx)
        m2_h(min(ain_xs), y_ck, max(ain_xs), "clk_trunk")
        x_clk_pin = x_face_w
        m2_h(x_clk_pin, y_ck, min(ain_xs), "clk_to_pin")
        lift_to_m2(x_clk_pin, y_ck, "clk_pin")
        PF.place_pin(top, m1, m1pin, m1txt, x_clk_pin, y_ck, "x_clk")

        pex_labels = []

        def route_south_short(btag, fftag, net_tag):
            """South buf .y→FF.ck in the buf–FF gap; .y X-aligned to .ck [HAND]."""
            src = placed[btag]["pins"]["y"]
            sbb = placed[btag]["bb"]
            ck = placed[fftag]["pins"]["ck"]
            fbb = placed[fftag]["bb"]
            y_gap = round(0.5 * (sbb.top + fbb.bottom), 2)
            # Just east of buf (under FF apron, below FF body) [GUARD]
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

        def route_cr_stack(net_tag):
            """cr south of stack: east of retimers private cols to each .ck [LVS]."""
            src = placed["cr"]["pins"]["y"]
            sbb = placed["cr"]["bb"]
            y_bus = sbb.bottom - 2.0
            gx0 = sbb.right + 2.0
            lift_to_m2(src[0], src[1], f"{net_tag}_yp", face="E")
            m2_h(src[0], src[1], gx0, f"{net_tag}_yj")
            m2_to_m3(gx0, src[1], f"{net_tag}_yu")
            m3_v(gx0, src[1], y_bus, f"{net_tag}_yv")
            m2_to_m3(gx0, y_bus, f"{net_tag}_yd")
            xs = [gx0]
            for i, tag in enumerate(("r0", "r1", "r2", "r3")):
                ck = placed[tag]["pins"]["ck"]
                bb = placed[tag]["bb"]
                y_clear = round(bb.bottom - 2.0, 2)
                gx = bb.right + 9.0 + i * 0.0  # same col; taps share bus [LVS]
                vx, vy = lift_to_m2(ck[0], ck[1], f"{tag}_{net_tag}_p", face="S")
                m2_to_m3(vx, vy, f"{tag}_{net_tag}_sa")
                m3_v(vx, vy, y_clear, f"{tag}_{net_tag}_sd")
                m2_to_m3(vx, y_clear, f"{tag}_{net_tag}_sb")
                m2_h(vx, y_clear, gx, f"{tag}_{net_tag}_ej")
                m2_to_m3(gx, y_clear, f"{tag}_{net_tag}_eu")
                m3_v(gx, y_clear, y_bus, f"{tag}_{net_tag}_v")
                m2_to_m3(gx, y_bus, f"{tag}_{net_tag}_d")
                xs.append(gx)
            m2_h(min(xs), y_bus, max(xs), f"{net_tag}_bus")
            pex_labels.append(
                (f"x_{net_tag}", 0.5 * (min(xs) + max(xs)), y_bus))

        route_south_short("cf1", "f1", "ck_f1")
        route_south_short("cf2", "f2", "ck_f2")
        route_cr_stack("ck_r")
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

    # ---- full: phase outs + supply face pins ----
    if stage_ge(stage, "full"):
        print("phase outs + supply pins", flush=True)
        for k in range(4):
            q = placed[f"r{k}"]["pins"]["q"]
            # Clear retimer supply spines (right+2 / +4.5) [LVS]
            x_out = x_face_e
            lift_to_m2(q[0], q[1], f"p{k}_l", face="E")
            m2_h(q[0], q[1], x_out, f"p{k}_h")
            lift_to_m2(x_out, q[1], f"p{k}_d", face="W")
            PF.place_pin(top, m1, m1pin, m1txt, x_out, q[1], f"x_p{k}")
        # vdg / gnd already pinned at clock; refresh east/west face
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

    # Early-stage ports for LVS — only pins that remain open at this stage
    if not stage_ge(stage, "clock"):
        open_pins = []
        if stage == "power":
            for tag, key in (
                    ("f1", "tspc"), ("i1", "inv"), ("f2", "tspc"),
                    ("i2", "inv")):
                ps = ("d", "ck", "q") if key == "tspc" else ("a", "y")
                open_pins += [(tag, p) for p in ps]
            for k in range(4):
                open_pins += [(f"g{k}", p) for p in ("a", "b", "y")]
                open_pins += [(f"r{k}", p) for p in ("d", "ck", "q")]
        elif stage == "ring":
            open_pins = [("f1", "ck"), ("f2", "ck")]
            for k in range(4):
                open_pins += [(f"g{k}", p) for p in ("a", "b", "y")]
                open_pins += [(f"r{k}", p) for p in ("d", "ck", "q")]
        elif stage == "nand":
            open_pins = [("f1", "ck"), ("f2", "ck")]
            for k in range(4):
                open_pins += [(f"r{k}", p) for p in ("d", "ck", "q")]
            # x_n* are nand y — export as x_n{k} at g{k}.y for spice match
            for k in range(4):
                ypin = placed[f"g{k}"]["pins"]["y"]
                PF.place_pin(top, m1, m1pin, m1txt, ypin[0], ypin[1],
                             f"x_n{k}")
        elif stage == "retime":
            open_pins = [("f1", "ck"), ("f2", "ck")]
            for k in range(4):
                open_pins.append((f"r{k}", "ck"))
                q = placed[f"r{k}"]["pins"]["q"]
                PF.place_pin(top, m1, m1pin, m1txt, q[0], q[1], f"x_p{k}")
        for tag, pname in open_pins:
            x, y = placed[tag]["pins"][pname]
            PF.place_pin(top, m1, m1pin, m1txt, x, y, f"{tag}_{pname}")
        # supplies always ports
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

    spice = _spice_for_stage(stage)
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(spice)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage={stage}\narea_mm2={area:.5f}\nguard={guard.summary()}\n")
    print(f"wrote {gds}", flush=True)
    return area


def _spice_for_stage(stage):
    """Hierarchical spice matching placed connectivity [SCH]."""
    leaves = (
        read_leaf_spice("tspc_dff")
        + read_leaf_spice("tspc_dff_r")
        + read_leaf_spice("lo_nand2")
        + read_leaf_spice("lo_inv_05_1")
        + read_leaf_spice("lo_ckbuf_uhf")
    )
    # Full connectivity — ckbuf leaves; local ck nets [SCH]
    full_body = """
Xcf1 x_clk x_ck_f1 vdg gnd lo_ckbuf_uhf
Xcf2 x_clk x_ck_f2 vdg gnd lo_ckbuf_uhf
Xcr x_clk x_ck_r vdg gnd lo_ckbuf_uhf
Xf1 x_q2 x_ck_f1 x_q1 vdg gnd tspc_dff
Xi1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xf2 x_q1b x_ck_f2 x_q2 vdg gnd tspc_dff
Xi2 x_q2 x_q2b vdg gnd lo_inv_05_1
Xg0 x_q1 x_q2b x_n0 vdg gnd lo_nand2
Xg1 x_q1 x_q2 x_n1 vdg gnd lo_nand2
Xg2 x_q1b x_q2 x_n2 vdg gnd lo_nand2
Xg3 x_q1b x_q2b x_n3 vdg gnd lo_nand2
Xr0 x_n0 x_ck_r x_p0 vdg gnd tspc_dff_r
Xr1 x_n1 x_ck_r x_p1 vdg gnd tspc_dff_r
Xr2 x_n2 x_ck_r x_p2 vdg gnd tspc_dff_r
Xr3 x_n3 x_ck_r x_p3 vdg gnd tspc_dff_r
"""
    if stage == "power":
        # Only supplies connected; expose leaf signal pins
        ports = []
        body = []
        for tag, cell, plist in (
                ("f1", "tspc_dff", "d ck q"),
                ("i1", "lo_inv_05_1", "a y"),
                ("f2", "tspc_dff", "d ck q"),
                ("i2", "lo_inv_05_1", "a y"),
                ("g0", "lo_nand2", "a b y"),
                ("g1", "lo_nand2", "a b y"),
                ("g2", "lo_nand2", "a b y"),
                ("g3", "lo_nand2", "a b y"),
                ("r0", "tspc_dff_r", "d ck q"),
                ("r1", "tspc_dff_r", "d ck q"),
                ("r2", "tspc_dff_r", "d ck q"),
                ("r3", "tspc_dff_r", "d ck q")):
            ps = plist.split()
            nets = " ".join(f"{tag}_{p}" for p in ps)
            ports.extend(f"{tag}_{p}" for p in ps)
            if cell == "lo_inv_05_1":
                body.append(f"X{tag} {tag}_a {tag}_y vdg gnd {cell}")
            elif cell == "lo_nand2":
                body.append(
                    f"X{tag} {tag}_a {tag}_b {tag}_y vdg gnd {cell}")
            else:
                body.append(
                    f"X{tag} {tag}_d {tag}_ck {tag}_q vdg gnd {cell}")
        return (leaves + f"* stage power\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n"
                + "\n".join(body) + "\n.ends\n")

    if stage == "ring":
        # ring connected; clocks + nand/retime still open (exported pins)
        body = """
Xf1 x_q2 f1_ck x_q1 vdg gnd tspc_dff
Xi1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xf2 x_q1b f2_ck x_q2 vdg gnd tspc_dff
Xi2 x_q2 x_q2b vdg gnd lo_inv_05_1
"""
        # ring nets are internal; export clocks + nand/retime leaf pins
        ports = ["f1_ck", "f2_ck"]
        for k in range(4):
            body += (
                f"Xg{k} g{k}_a g{k}_b g{k}_y vdg gnd lo_nand2\n"
                f"Xr{k} r{k}_d r{k}_ck r{k}_q vdg gnd tspc_dff_r\n")
            ports += [f"g{k}_a", f"g{k}_b", f"g{k}_y",
                      f"r{k}_d", f"r{k}_ck", f"r{k}_q"]
        return (leaves + f"* stage ring\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n" + body + ".ends\n")

    if stage == "nand":
        body = """
Xf1 x_q2 f1_ck x_q1 vdg gnd tspc_dff
Xi1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xf2 x_q1b f2_ck x_q2 vdg gnd tspc_dff
Xi2 x_q2 x_q2b vdg gnd lo_inv_05_1
Xg0 x_q1 x_q2b x_n0 vdg gnd lo_nand2
Xg1 x_q1 x_q2 x_n1 vdg gnd lo_nand2
Xg2 x_q1b x_q2 x_n2 vdg gnd lo_nand2
Xg3 x_q1b x_q2b x_n3 vdg gnd lo_nand2
"""
        ports = ["f1_ck", "f2_ck", "x_n0", "x_n1", "x_n2", "x_n3"]
        for k in range(4):
            body += f"Xr{k} r{k}_d r{k}_ck r{k}_q vdg gnd tspc_dff_r\n"
            ports += [f"r{k}_d", f"r{k}_ck", f"r{k}_q"]
        return (leaves + f"* stage nand\n.subckt {CELL} "
                + " ".join(ports) + " vdg gnd\n" + body + ".ends\n")

    if stage == "retime":
        body = """
Xf1 x_q2 f1_ck x_q1 vdg gnd tspc_dff
Xi1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xf2 x_q1b f2_ck x_q2 vdg gnd tspc_dff
Xi2 x_q2 x_q2b vdg gnd lo_inv_05_1
Xg0 x_q1 x_q2b x_n0 vdg gnd lo_nand2
Xg1 x_q1 x_q2 x_n1 vdg gnd lo_nand2
Xg2 x_q1b x_q2 x_n2 vdg gnd lo_nand2
Xg3 x_q1b x_q2b x_n3 vdg gnd lo_nand2
Xr0 x_n0 r0_ck x_p0 vdg gnd tspc_dff_r
Xr1 x_n1 r1_ck x_p1 vdg gnd tspc_dff_r
Xr2 x_n2 r2_ck x_p2 vdg gnd tspc_dff_r
Xr3 x_n3 r3_ck x_p3 vdg gnd tspc_dff_r
"""
        ports = "f1_ck f2_ck r0_ck r1_ck r2_ck r3_ck x_p0 x_p1 x_p2 x_p3"
        return (leaves + f"* stage retime\n.subckt {CELL} {ports} vdg gnd\n"
                + body + ".ends\n")

    if stage == "clock":
        # Phases driven but not yet exported as ports [LVS]
        ports = "x_clk vdg gnd"
        return (leaves + f"* stage clock\n.subckt {CELL} {ports}\n"
                + full_body + ".ends\n")

    ports = "x_clk x_p0 x_p1 x_p2 x_p3 vdg gnd"
    return (leaves + f"* stage full\n.subckt {CELL} {ports}\n"
            + full_body + ".ends\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    print(f"=== build {CELL} stage={args.stage} ===", flush=True)
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
