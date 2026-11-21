#!/usr/bin/env python3
"""P2.7.4b — assemble lo_johnson_uhf from proved leaves [SCH].

Children: 2×tspc_dff + 2×lo_inv_05_1 + 4×lo_nand2 + 4×tspc_dff_r.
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
            ("lo_inv_05_1.gds", "lo_inv_05_1", "inv")):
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
        m1_pad(x, y, f"{tag}_m1", face=face)
        box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2p", "M2")
        if face is not None:
            return x, y
        vx, vy = via(vs12, x, y, f"{tag}_v12", allow_face=True)
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2v", "M2")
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

    def signal_ew(pin_a, pin_b, tag, face_a="E", face_b="W"):
        ya, yb = pin_a[1], pin_b[1]
        lift_to_m2(pin_a[0], ya, f"{tag}_a", face=face_a)
        lift_to_m2(pin_b[0], yb, f"{tag}_b", face=face_b)
        if abs(ya - yb) < 0.05:
            m2_h(pin_a[0], ya, pin_b[0], f"{tag}_h")
        else:
            x_mid = 0.5 * (pin_a[0] + pin_b[0])
            m2_h(pin_a[0], ya, x_mid, f"{tag}_h1")
            m2_to_m3(x_mid, ya, f"{tag}_up")
            m3_v(x_mid, ya, yb, f"{tag}_v")
            m2_to_m3(x_mid, yb, f"{tag}_dn")
            m2_h(x_mid, yb, pin_b[0], f"{tag}_h2")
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
    x = 0.0
    for tag, key in (("f1", "tspc"), ("i1", "inv"), ("f2", "tspc"),
                     ("i2", "inv")):
        ox = ox_at_left(key, x)
        oy = oy_at_bottom(key, y_ring)
        bb, _ = place_inst(leaves[key]["cid"], ox, oy, tag)
        pins = map_pins(leaves[key]["pins"], ox, oy)
        if key == "inv" and "vcv" in pins and "vdg" not in pins:
            pins["vdg"] = pins["vcv"]
        placed[tag] = {"bb": bb, "pins": pins, "key": key}
        x = bb.right + GAP
        print(f"  place {tag} bb={bb}", flush=True)

    # Decode stacked south-east of ring
    x_dec0 = max(p["bb"].right for p in placed.values()) + 2 * GAP
    for k in range(4):
        y_row = y_ring - k * row_h
        ox = ox_at_left("nand", x_dec0)
        oy = oy_at_bottom("nand", y_row)
        bb, _ = place_inst(leaves["nand"]["cid"], ox, oy, f"g{k}")
        pins = map_pins(leaves["nand"]["pins"], ox, oy)
        placed[f"g{k}"] = {"bb": bb, "pins": pins, "key": "nand"}
        xr = bb.right + GAP
        oxr = ox_at_left("tspc_r", xr)
        oyr = oy_at_bottom("tspc_r", y_row)
        bbr, _ = place_inst(leaves["tspc_r"]["cid"], oxr, oyr, f"r{k}")
        pinsr = map_pins(leaves["tspc_r"]["pins"], oxr, oyr)
        placed[f"r{k}"] = {"bb": bbr, "pins": pinsr, "key": "tspc_r"}
        print(f"  place g{k}/r{k} bb={bb} / {bbr}", flush=True)

    child_bbs = [p["bb"] for p in placed.values()]
    y_vdg = max(b.top for b in child_bbs) + 6.0
    y_gnd = min(b.bottom for b in child_bbs) - 6.0
    x_left = min(b.left for b in child_bbs) - 4.0
    # Cover gnd spines at bb.right+4.5 so M4 via pads sit on the rail [DRC M4.b]
    x_right = max(b.right for b in child_bbs) + 7.0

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
        # Distinct X so M3 columns never merge vdg↔gnd [LVS]
        supply_to_rail(info["pins"]["vdg"], "N", y_vdg, f"{tag}_vdg",
                       bb, bb.right + 2.0)
        supply_to_rail(info["pins"]["gnd"], "S", y_gnd, f"{tag}_gnd",
                       bb, bb.right + 4.5)

    # ---- ring nets ----
    if stage_ge(stage, "ring"):
        print("ring nets", flush=True)
        # f1.q → i1.a
        signal_ew(placed["f1"]["pins"]["q"], placed["i1"]["pins"]["a"],
                  "q1_a")
        # i1.y → f2.d
        signal_ew(placed["i1"]["pins"]["y"], placed["f2"]["pins"]["d"],
                  "q1b_d")
        # f2.q → i2.a
        signal_ew(placed["f2"]["pins"]["q"], placed["i2"]["pins"]["a"],
                  "q2_a")
        # wrap: f2.q → f1.d on track south of ring (clear of nand trunks) [DRC]
        y_q2 = min(b.bottom for b in (
            placed["f1"]["bb"], placed["f2"]["bb"])) - 4.0
        # Jog to gap X then down — avoid M3 through children
        for tag, pin, face in (
                ("q2t", placed["f2"]["pins"]["q"], "E"),
                ("d1t", placed["f1"]["pins"]["d"], "W")):
            bb = placed["f2"]["bb"] if tag == "q2t" else placed["f1"]["bb"]
            gx = bb.right + 2.0 if tag == "q2t" else bb.left - 2.0
            lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
            m2_h(pin[0], pin[1], gx, f"{tag}_jog")
            m2_to_m3(gx, pin[1], f"{tag}_u")
            m3_v(gx, pin[1], y_q2, f"{tag}_v")
            m2_to_m3(gx, y_q2, f"{tag}_d")
        m2_h(placed["f2"]["bb"].right + 2.0, y_q2,
             placed["f1"]["bb"].left - 2.0, "q2_to_d1")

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
        # Lift each source once to its trunk
        trunk_x = {}
        for name, spin in src.items():
            ty = trunk[name]
            lift_to_m2(spin[0], spin[1], f"{name}_s", face="E")
            gx = spin[0]  # rise at source X (east face; outside child)
            # jog east of source cell first if needed
            src_bb = {"q1": placed["f1"]["bb"], "q1b": placed["i1"]["bb"],
                      "q2": placed["f2"]["bb"], "q2b": placed["i2"]["bb"]}[name]
            gx = src_bb.right + 2.0
            m2_h(spin[0], spin[1], gx, f"{name}_jog")
            m2_to_m3(gx, spin[1], f"{name}_u")
            m3_v(gx, spin[1], ty, f"{name}_rise")
            m2_to_m3(gx, ty, f"{name}_dn")
            trunk_x[name] = gx
        pairs = [("q1", "q2b"), ("q1", "q2"), ("q1b", "q2"), ("q1b", "q2b")]
        for k, (sa, sb) in enumerate(pairs):
            xa = placed[f"g{k}"]["pins"]["a"][0] - 2.0
            xb = placed[f"g{k}"]["pins"]["b"][0] - 4.0
            # Drop columns west of nand (in corridor between ring and decode)
            for label, sname, xcol, npin in (
                    (f"g{k}a", sa, xa, placed[f"g{k}"]["pins"]["a"]),
                    (f"g{k}b", sb, xb, placed[f"g{k}"]["pins"]["b"])):
                ty = trunk[sname]
                m2_h(trunk_x[sname], ty, xcol, f"{label}_trk")
                trunk_x[sname] = max(trunk_x[sname], xcol)  # extend trunk
                m2_to_m3(xcol, ty, f"{label}_u")
                m3_v(xcol, ty, npin[1], f"{label}_v")
                m2_to_m3(xcol, npin[1], f"{label}_d")
                m2_h(xcol, npin[1], npin[0], f"{label}_h1")
                lift_to_m2(npin[0], npin[1], f"{label}_n", face="W")

    # ---- nand.y → retimer.d ----
    if stage_ge(stage, "retime"):
        print("nand→retimer", flush=True)
        for k in range(4):
            signal_ew(placed[f"g{k}"]["pins"]["y"],
                      placed[f"r{k}"]["pins"]["d"], f"n{k}_d")

    # ---- clock spine on all tspc ck (S faces) ----
    if stage_ge(stage, "clock"):
        print("clock spine x_clk", flush=True)
        y_ck = y_gnd + 3.0
        ck_pins = []
        for tag in ("f1", "f2", "r0", "r1", "r2", "r3"):
            ck = placed[tag]["pins"]["ck"]
            x, _ = signal_to_track(ck, "S", y_ck, f"{tag}_ck")
            ck_pins.append(x)
        m2_h(min(ck_pins), y_ck, max(ck_pins), "clk_spine")
        # face pin x_clk on west
        x_clk_pin = x_left + 0.5
        m2_h(x_clk_pin, y_ck, min(ck_pins), "clk_to_pin")
        lift_to_m2(x_clk_pin, y_ck, "clk_pin")
        PF.place_pin(top, m1, m1pin, m1txt, x_clk_pin, y_ck, "x_clk")

    # ---- full: phase outs + supply face pins ----
    if stage_ge(stage, "full"):
        print("phase outs + supply pins", flush=True)
        for k in range(4):
            q = placed[f"r{k}"]["pins"]["q"]
            x_out = placed[f"r{k}"]["bb"].right + 2.0
            lift_to_m2(q[0], q[1], f"p{k}_l", face="E")
            m2_h(q[0], q[1], x_out, f"p{k}_h")
            lift_to_m2(x_out, q[1], f"p{k}_d")
            PF.place_pin(top, m1, m1pin, m1txt, x_out, q[1], f"x_p{k}")
        # vdg / gnd face pins
        PF.place_pin(top, m1, m1pin, m1txt, x_right - 0.5, y_vdg, "vdg")
        m3_to_m4(x_right - 0.5, y_vdg, "vdg_pin")
        m3_v(x_right - 0.5, y_vdg - 0.1, y_vdg + 0.1, "vdg_pin_stub")
        lift_to_m2(x_right - 0.5, y_vdg, "vdg_m1")
        # connect pin M1 into M4 via stack already at rail — ensure M1-M4
        via(vs12, x_right - 0.5, y_vdg, "vdg_v12")
        via(vs23, x_right - 0.5, y_vdg, "vdg_v23")
        via(vs34, x_right - 0.5, y_vdg, "vdg_v34")
        PF.place_pin(top, m1, m1pin, m1txt, x_left + 0.5, y_gnd, "gnd")
        via(vs12, x_left + 0.5, y_gnd, "gnd_v12")
        via(vs23, x_left + 0.5, y_gnd, "gnd_v23")
        via(vs34, x_left + 0.5, y_gnd, "gnd_v34")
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
        PF.place_pin(top, m1, m1pin, m1txt, x_right - 0.5, y_vdg, "vdg")
        via(vs12, x_right - 0.5, y_vdg, "vdg_v12")
        via(vs23, x_right - 0.5, y_vdg, "vdg_v23")
        via(vs34, x_right - 0.5, y_vdg, "vdg_v34")
        PF.place_pin(top, m1, m1pin, m1txt, x_left + 0.5, y_gnd, "gnd")
        via(vs12, x_left + 0.5, y_gnd, "gnd_v12")
        via(vs23, x_left + 0.5, y_gnd, "gnd_v23")
        via(vs34, x_left + 0.5, y_gnd, "gnd_v34")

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
    )
    # Full connectivity
    full_body = """
Xf1 x_q2 x_clk x_q1 vdg gnd tspc_dff
Xi1 x_q1 x_q1b vdg gnd lo_inv_05_1
Xf2 x_q1b x_clk x_q2 vdg gnd tspc_dff
Xi2 x_q2 x_q2b vdg gnd lo_inv_05_1
Xg0 x_q1 x_q2b x_n0 vdg gnd lo_nand2
Xg1 x_q1 x_q2 x_n1 vdg gnd lo_nand2
Xg2 x_q1b x_q2 x_n2 vdg gnd lo_nand2
Xg3 x_q1b x_q2b x_n3 vdg gnd lo_nand2
Xr0 x_n0 x_clk x_p0 vdg gnd tspc_dff_r
Xr1 x_n1 x_clk x_p1 vdg gnd tspc_dff_r
Xr2 x_n2 x_clk x_p2 vdg gnd tspc_dff_r
Xr3 x_n3 x_clk x_p3 vdg gnd tspc_dff_r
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

    # clock and full
    ports = "x_clk x_p0 x_p1 x_p2 x_p3 vdg gnd"
    return (leaves + f"* stage {stage}\n.subckt {CELL} {ports}\n"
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
