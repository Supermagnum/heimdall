#!/usr/bin/env python3
"""P2.7.4b — assemble lo_buffer B2=4 (AC-coupled VCO buffer) [SCH].

Parent routing (spec/p27-layout-notes.md — same VCO island rules as cml_conv):
  M1  — face stubs / via landings only (≤ M1_STUB_MAX); no parent straps
  M2  — signal horizontal only
  M3  — signal vertical only
  M4  — supply rails (vcv north, gnd south) — supplies on their own layer
  M5/TM1 — series cmim; TM1 w≥1.70 / space≥1.64 [DS]

Stages (--stage): power | ac_p | ac_n | mid | xc | ap | full
LVS after each; stop at first gnd|vbuf (or other) merge.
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
CELL = "lo_buffer"
# Input 100 fF: PCell w&l; LVS extract scaled from 50 fF reference [LVS]
CMIM_IN_SIDE = 8.164
CMIM_IN_LVS = 8.10
# Middle / cross 50 fF [SCH]
CMIM_SIDE = 5.774
CMIM_LVS = 5.71
RHIGH_L_LVS = 17.58
GAP = 8.0  # room for supply riser + signal M3 in inter-column gaps
TM1_W = 2.00
TM1_SPACE = 1.70
MW = 0.40          # M2/M3/M4 wire full width
HW = 0.5 * MW
M1_PAD = 0.50      # via landing on M1 (≤ M1_STUB_MAX)
# Face-pad inset from pin toward child interior. Pins are often ~0.25 µm
# inside the bbox, so keep ≤0.25 so total pen ≤ face_allow 0.55 [DS].
FACE_IN = 0.25
# Supply stubs measured from child bbox edge (not pin) — can go deeper.
FACE_IN_BB = 0.45
VIA_PITCH = 0.42   # edge space ≥ 0.22 with 0.19 via → pitch ≥ 0.41 [DS]


def um(x):
    return int(round(float(x) / DBU))


STAGES = ("power", "ac_p", "ac_n", "mid", "xc", "ap", "full")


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


def ensure_gds(names):
    for gn in names:
        gds = os.path.join(OUT, f"{gn}.gds")
        if not os.path.isfile(gds) and os.path.isfile(gds + ".gz"):
            with gzip.open(gds + ".gz", "rb") as z, open(gds, "wb") as f:
                shutil.copyfileobj(z, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    stage = args.stage
    print(f"=== lo_buffer build stage={stage} ===", flush=True)

    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    lib_ly = lib.layout()

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m3 = ly.layer(30, 0)
    m4 = ly.layer(50, 0)
    m5 = ly.layer(67, 0)
    tm1 = ly.layer(126, 0)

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
    # 1×1 vias: 2×2 arrays were at pitch 0.41 (V1.b marginal) [DS]
    vs15 = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "Metal5",
        "vn_columns": 1, "vn_rows": 1})
    vs1t = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "TopMetal1",
        "vn_columns": 1, "vn_rows": 1})
    mim_mid = pcell("cmim", {
        "w": f"{CMIM_SIDE:.3f}u", "l": f"{CMIM_SIDE:.3f}u",
        "C": "50f", "Calculate": "w&l", "guardRingType": "none"})
    mim_in = pcell("cmim", {
        "w": f"{CMIM_IN_SIDE:.3f}u", "l": f"{CMIM_IN_SIDE:.3f}u",
        "C": "100f", "Calculate": "w&l", "guardRingType": "none"})
    rhi = pcell("rhigh", {
        "R": "50e3", "w": "0.5u", "b": "0",
        "Calculate": "l", "guardRingType": "none"})

    ensure_gds([
        "lo_inv_2_4", "lo_inv_05_1", "lo_inv_3_6", "lo_inv_4_8", "lo_inv_1_2",
    ])

    invs = {}
    for key, gds, cname in (
            ("p", "lo_inv_2_4.gds", "lo_inv_2_4"),
            ("n", "lo_inv_2_4.gds", "lo_inv_2_4"),
            ("xc_a", "lo_inv_05_1.gds", "lo_inv_05_1"),
            ("xc_b", "lo_inv_05_1.gds", "lo_inv_05_1"),
            ("mid_p", "lo_inv_3_6.gds", "lo_inv_3_6"),
            ("mid_n", "lo_inv_3_6.gds", "lo_inv_3_6"),
            ("out_p", "lo_inv_4_8.gds", "lo_inv_4_8"),
            ("out_n", "lo_inv_4_8.gds", "lo_inv_4_8"),
            ("ap_a", "lo_inv_1_2.gds", "lo_inv_1_2"),
            ("ap_b", "lo_inv_1_2.gds", "lo_inv_1_2"),
    ):
        cid = load_cell(ly, gds, cname, as_name=f"{cname}_{key}")
        pins = parse_pins(ly, cid, m1txt)
        PF.strip_pin_texts(ly.cell(cid), m1txt)
        bb = ly.cell(cid).bbox().to_dtype(ly.dbu)
        invs[key] = {"cid": cid, "pins": pins, "bb": bb}

    top = ly.create_cell(CELL)
    guard = ParentChildGuard()

    def box(layer, x0, y0, x1, y1, tag, layer_name=""):
        b = pya.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        guard.add_parent_box(tag, b, allow_face=True, layer=layer_name)
        top.shapes(layer).insert(b)

    def place_inst(cid, x, y, tag, is_child=False):
        tr = pya.Trans(pya.Trans.R0, um(x), um(y))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        if is_child:
            guard.add_child(tag, bb)
        else:
            guard.add_parent_inst(tag, bb, allow_face=False)
        return bb, tr

    def map_pins(pins0, x, y):
        return {n: (x + px, y + py) for n, (px, py) in pins0.items()}

    _via_xy = []  # (x, y) — all stacks share Via1/Via2; pitch global [DS]

    def via(cid, x, y, tag, allow_face=True):
        """Place via_stack; return actual (x, y). Same-xy stacks OK; else pitch E."""
        x = round(float(x), 2)
        y = round(float(y), 2)
        # Nudge if another via center is within pitch (same xy = stack, OK)
        for _ in range(12):
            clash = False
            for (px, py) in _via_xy:
                if abs(px - x) < 1e-6 and abs(py - y) < 1e-6:
                    continue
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
        # Face pads: mostly into the child so they merge with pin M1; tiny
        # outside lip only (closes 0.05–0.10 µm face gaps without >0.55 pen).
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
        """M1+M2 at pin. Face pins: no parent via12 (child already has one;
        a second via at/near the pin violates V1.b 0.22 µm) [DS]."""
        m1_pad(x, y, f"{tag}_m1", face=face)
        box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2p", "M2")
        if face is not None:
            return x, y
        vx, vy = via(vs12, x, y, f"{tag}_v12", allow_face=True)
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2v", "M2")
        if abs(vx - x) > 1e-6 or abs(vy - y) > 1e-6:
            box(m1, min(x, vx) - HW, min(y, vy) - HW,
                max(x, vx) + HW, max(y, vy) + HW, f"{tag}_m1b", "M1")
            box(m2, min(x, vx) - HW, min(y, vy) - HW,
                max(x, vx) + HW, max(y, vy) + HW, f"{tag}_m2b", "M2")
        return vx, vy

    def drop_m2_to_m1(x, y, tag):
        return lift_to_m2(x, y, tag)

    def m2_h(x0, y, x1, tag):
        # Extend by HW past endpoints so pads at centers fully merge [DS]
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
        if abs(vx - x) > 1e-6 or abs(vy - y) > 1e-6:
            box(m2, min(x, vx) - HW, min(y, vy) - HW,
                max(x, vx) + HW, max(y, vy) + HW, f"{tag}_m2b", "M2")
            box(m3, min(x, vx) - HW, min(y, vy) - HW,
                max(x, vx) + HW, max(y, vy) + HW, f"{tag}_m3b", "M3")
        return vx, vy

    def signal_ew(pin_a, bb_a, pin_b, bb_b, tag):
        """Gap stub E–W on M2; M1 pads + via12 at each face (outside/at face)."""
        ya, yb = pin_a[1], pin_b[1]
        x_lo, x_hi = bb_a.right, bb_b.left
        assert x_hi >= x_lo + 0.5, (tag, x_lo, x_hi)
        # a is E face of left cell, b is W face of right cell
        lift_to_m2(pin_a[0], ya, f"{tag}_a", face="E")
        lift_to_m2(pin_b[0], yb, f"{tag}_b", face="W")
        if abs(ya - yb) < 0.05:
            m2_h(pin_a[0], ya, pin_b[0], f"{tag}_h")
        else:
            x_mid = 0.5 * (x_lo + x_hi)
            m2_h(pin_a[0], ya, x_mid, f"{tag}_h1")
            m2_to_m3(x_mid, ya, f"{tag}_up")
            m3_v(x_mid, ya, yb, f"{tag}_v")
            m2_to_m3(x_mid, yb, f"{tag}_dn")
            m2_h(x_mid, yb, pin_b[0], f"{tag}_h2")
        print(f"  {tag} M2 gap-EW L={x_hi - x_lo:.3f}", flush=True)

    def biggest(boxes):
        return max(boxes, key=lambda b: (b.right - b.left) * (b.top - b.bottom))

    def lyr_boxes(cid, trans, layer):
        out = []
        for s in ly.cell(cid).shapes(layer).each():
            if s.is_box():
                out.append(s.bbox().transformed(trans).to_dtype(ly.dbu))
        return out

    # ---- Place children (always all invs for stable floorplan) ----
    # West strip x≤8 reserved for supply M3 spines; cmim/rhigh in 10…28; invs at ≥30
    y_p, y_n = 22.0, -28.0
    x_inv = 40.0

    inv_p_bb, _ = place_inst(
        invs["p"]["cid"], x_inv - invs["p"]["bb"].left, y_p, "inv_p", True)
    ip = map_pins(invs["p"]["pins"], x_inv - invs["p"]["bb"].left, y_p)
    inv_n_bb, _ = place_inst(
        invs["n"]["cid"], x_inv - invs["n"]["bb"].left, y_n, "inv_n", True)
    inn = map_pins(invs["n"]["pins"], x_inv - invs["n"]["bb"].left, y_n)

    x_xc = max(inv_p_bb.right, inv_n_bb.right) + GAP
    oy_a = ip["y"][1] - invs["xc_a"]["pins"]["a"][1]
    oy_b = inn["y"][1] - invs["xc_b"]["pins"]["a"][1]
    xca_bb, _ = place_inst(
        invs["xc_a"]["cid"], x_xc - invs["xc_a"]["bb"].left, oy_a, "xc_a", True)
    xca = map_pins(invs["xc_a"]["pins"], x_xc - invs["xc_a"]["bb"].left, oy_a)
    xcb_bb, _ = place_inst(
        invs["xc_b"]["cid"], x_xc - invs["xc_b"]["bb"].left, oy_b, "xc_b", True)
    xcb = map_pins(invs["xc_b"]["pins"], x_xc - invs["xc_b"]["bb"].left, oy_b)

    x_mid = max(xca_bb.right, xcb_bb.right) + GAP + 35.0
    oy_mp = ip["y"][1] - invs["mid_p"]["pins"]["a"][1]
    oy_mn = inn["y"][1] - invs["mid_n"]["pins"]["a"][1]
    mid_p_bb, _ = place_inst(
        invs["mid_p"]["cid"], x_mid - invs["mid_p"]["bb"].left, oy_mp,
        "mid_p", True)
    mp = map_pins(invs["mid_p"]["pins"], x_mid - invs["mid_p"]["bb"].left, oy_mp)
    mid_n_bb, _ = place_inst(
        invs["mid_n"]["cid"], x_mid - invs["mid_n"]["bb"].left, oy_mn,
        "mid_n", True)
    mn = map_pins(invs["mid_n"]["pins"], x_mid - invs["mid_n"]["bb"].left, oy_mn)

    x_out = max(mid_p_bb.right, mid_n_bb.right) + GAP
    oy_op = mp["y"][1] - invs["out_p"]["pins"]["a"][1]
    oy_on = mn["y"][1] - invs["out_n"]["pins"]["a"][1]
    out_p_bb, _ = place_inst(
        invs["out_p"]["cid"], x_out - invs["out_p"]["bb"].left, oy_op,
        "out_p", True)
    op = map_pins(invs["out_p"]["pins"], x_out - invs["out_p"]["bb"].left, oy_op)
    out_n_bb, _ = place_inst(
        invs["out_n"]["cid"], x_out - invs["out_n"]["bb"].left, oy_on,
        "out_n", True)
    on = map_pins(invs["out_n"]["pins"], x_out - invs["out_n"]["bb"].left, oy_on)

    x_ap = max(out_p_bb.right, out_n_bb.right) + GAP
    oy_ap = op["y"][1] - invs["ap_a"]["pins"]["a"][1]
    oy_an = on["y"][1] - invs["ap_b"]["pins"]["a"][1]
    ap_a_bb, _ = place_inst(
        invs["ap_a"]["cid"], x_ap - invs["ap_a"]["bb"].left, oy_ap,
        "ap_a", True)
    apa = map_pins(invs["ap_a"]["pins"], x_ap - invs["ap_a"]["bb"].left, oy_ap)
    ap_b_bb, _ = place_inst(
        invs["ap_b"]["cid"], x_ap - invs["ap_b"]["bb"].left, oy_an,
        "ap_b", True)
    apb = map_pins(invs["ap_b"]["pins"], x_ap - invs["ap_b"]["bb"].left, oy_an)

    child_bbs = [inv_p_bb, inv_n_bb, xca_bb, xcb_bb, mid_p_bb, mid_n_bb,
                 out_p_bb, out_n_bb, ap_a_bb, ap_b_bb]
    vbuf_pts = [ip["vcv"], inn["vcv"], xca["vcv"], xcb["vcv"],
                mp["vcv"], mn["vcv"], op["vcv"], on["vcv"],
                apa["vcv"], apb["vcv"]]
    gnd_pts = [ip["gnd"], inn["gnd"], xca["gnd"], xcb["gnd"],
               mp["gnd"], mn["gnd"], op["gnd"], on["gnd"],
               apa["gnd"], apb["gnd"]]
    bbs_for = [inv_p_bb, inv_n_bb, xca_bb, xcb_bb, mid_p_bb, mid_n_bb,
               out_p_bb, out_n_bb, ap_a_bb, ap_b_bb]

    # ---- (a) POWER: M4 rails + via14 at face pins [VCO rule] ----
    # Supply M2 tracks must sit outside AC pocket corridors (±1.5 from child faces)
    y_over = max(b.top for b in child_bbs) + 4.0
    y_under = min(b.bottom for b in child_bbs) - 4.0
    y_vbuf = max(b.top for b in child_bbs) + 7.0
    y_gnd = min(b.bottom for b in child_bbs) - 7.0
    xs_all = [p[0] for p in vbuf_pts + gnd_pts]
    x_lo_r = min(xs_all) - 2.0
    x_hi_r = max(xs_all) + 2.0

    print("power: M4 H rails + M3 columns outside children", flush=True)
    from collections import defaultdict
    from assembly_guard import penetration_depth

    assert y_vbuf >= y_over + 2.0 and y_gnd <= y_under - 2.0, (
        y_vbuf, y_over, y_gnd, y_under)
    # Supply spines in reserved west strip (x≤8); local risers just west of each inv
    by_left = defaultdict(list)
    for i, bb in enumerate(bbs_for):
        by_left[round(bb.left, 1)].append(i)
    x_side_of = {}
    for _left, idxs in by_left.items():
        for k, i in enumerate(idxs):
            # Stay east of spine strip (spines at ≤8); west of this child
            x_side_of[id(bbs_for[i])] = max(
                10.0, bbs_for[i].left - 1.0 - 2.0 * k)
    x_vbuf_col = 4.0
    x_gnd_col = 2.0
    x_lo_r = min(x_lo_r, 0.0)
    m4_h(x_lo_r, y_vbuf, x_hi_r, "vbuf_m4")
    m4_h(x_lo_r, y_gnd, x_hi_r, "gnd_m4")

    def supply_drop(x, bb, y_rail, face, x_col, tag):
        """Face → M2 to local riser → M3 up/down to y_over/y_under → M2 to spine → M4.

        Tall M3 lives only at x_side (per child). AC signal M3 must not share that X.
        """
        # Keep M2 ≥ 0.21 µm outside child face M2 (M2.b) [DS]
        if face == "N":
            y_via = bb.top + 0.55
            y_track = y_over
            box(m1, x - HW, bb.top - FACE_IN_BB, x + HW, y_via + 0.25,
                f"{tag}_m1", "M1")
        else:
            y_via = bb.bottom - 0.55
            y_track = y_under
            box(m1, x - HW, y_via - 0.25, x + HW, bb.bottom + FACE_IN_BB,
                f"{tag}_m1", "M1")
        m1_pad(x, y_via, f"{tag}_pad")
        vx, vy = via(vs12, x, y_via, f"{tag}_v12")
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2", "M2")
        if abs(vx - x) > 1e-6 or abs(vy - y_via) > 1e-6:
            box(m1, min(x, vx) - HW, min(y_via, vy) - HW,
                max(x, vx) + HW, max(y_via, vy) + HW, f"{tag}_m1b", "M1")
            box(m2, min(x, vx) - HW, min(y_via, vy) - HW,
                max(x, vx) + HW, max(y_via, vy) + HW, f"{tag}_m2b", "M2")
        x_side = x_side_of[id(bb)]
        m2_h(min(vx, x_side), vy, max(vx, x_side), f"{tag}_m2side")
        sx, sy = via(vs23, x_side, vy, f"{tag}_v23a")
        m3_v(sx, sy, y_track, f"{tag}_m3loc")
        tx, ty = via(vs23, sx, y_track, f"{tag}_v23b")
        box(m2, tx - HW, ty - HW, tx + HW, ty + HW, f"{tag}_m2t", "M2")
        m2_h(min(tx, x_col), ty, max(tx, x_col), f"{tag}_m2h")
        cx, cy = via(vs23, x_col, ty, f"{tag}_v23c")
        m3_v(cx, cy, y_rail, f"{tag}_m3")
        rx, ry = via(vs34, cx, y_rail, f"{tag}_v34")
        box(m4, rx - HW, ry - HW, rx + HW, ry + HW, f"{tag}_m4p", "M4")

    for (x, y), bb in zip(vbuf_pts, bbs_for):
        supply_drop(x, bb, y_vbuf, "N", x_vbuf_col, "vbuf")
    for (x, y), bb in zip(gnd_pts, bbs_for):
        supply_drop(x, bb, y_gnd, "S", x_gnd_col, "gnd")

    def place_series_cmim(mim_cid, x, y, tag):
        bb, tr = place_inst(mim_cid, x, y, tag, is_child=False)
        m5p = biggest(lyr_boxes(mim_cid, tr, m5))
        tmp = biggest(lyr_boxes(mim_cid, tr, tm1))
        tw = TM1_W
        # M5 → M1 pad south → lift to M2 (via centered on pad)
        mx = 0.5 * (m5p.left + m5p.right)
        y_via = m5p.bottom - 1.8
        box(m5, mx - 0.50, y_via, mx + 0.50, m5p.bottom + 0.3, f"{tag}_m5", "M5")
        m1_pad(mx, y_via, f"{tag}_m1m")
        vx15, vy15 = via(vs15, mx, y_via, f"{tag}_vs15")
        lift_to_m2(vx15, vy15, f"{tag}_m5up")
        m5_xy = (vx15, vy15)
        # TM1: plate → bus (space ≥ 1.64) → east pad; via on pad center (no notch)
        tx = 0.5 * (tmp.left + tmp.right)
        y_bus = tmp.top + TM1_SPACE
        x_jog = tmp.right + TM1_SPACE + 0.5 * tw
        y_via_t = y_bus + 0.5 * tw
        box(tm1, tx - 0.5 * tw, tmp.top - 0.5, tx + 0.5 * tw, y_bus + tw,
            f"{tag}_tm1v", "TM1")
        box(tm1, min(tx, x_jog) - 0.5 * tw, y_bus,
            max(tx, x_jog) + 0.5 * tw, y_bus + tw, f"{tag}_tm1h", "TM1")
        # Pad covers via landing even if via nudges east [DS]
        box(tm1, x_jog - 0.5 * tw, y_bus,
            x_jog + VIA_PITCH + 0.5 * tw, y_bus + tw, f"{tag}_tm1p", "TM1")
        vtx, vty = via(vs1t, x_jog, y_via_t, f"{tag}_vs1t")
        m1_pad(vtx, vty, f"{tag}_m1t")
        lift_to_m2(vtx, vty, f"{tag}_tmup")
        return bb, m5_xy, (vtx, vty)

    def place_rhigh(x, y, tag):
        bb, tr = place_inst(rhi, x, y, tag, is_child=False)
        m1s = [s.bbox().transformed(tr).to_dtype(ly.dbu)
               for s in ly.cell(rhi).shapes(m1).each() if s.is_box()]
        bot = min(m1s, key=lambda b: b.bottom)
        top_t = max(m1s, key=lambda b: b.top)
        rbot = (0.5 * (bot.left + bot.right), 0.5 * (bot.bottom + bot.top))
        rtop = (0.5 * (top_t.left + top_t.right),
                0.5 * (top_t.bottom + top_t.top))
        lift_to_m2(rbot[0], rbot[1], f"{tag}_bot")
        lift_to_m2(rtop[0], rtop[1], f"{tag}_top")
        return bb, rbot, rtop

    def wire_ac_pocket(mim_cid, inv_bb, inv_pins, y_cm, tag, rtop_side="S"):
        """cmim|rhigh west of inv; signal on M2/M3 only."""
        rh_x = inv_bb.left - GAP - 0.7
        rh_bb, rbot, rtop = place_rhigh(rh_x, y_cm - 2.0, f"rh_{tag}")
        cm_x = rh_bb.left - GAP - 7.0
        cm_bb, m5_xy, tm_xy = place_series_cmim(mim_cid, cm_x, y_cm, f"cmim_{tag}")
        # TM1 mid (M2) → rbot (M2): jog if Y differs (rhigh bot ≠ TM1 via Y)
        xa, ya = inv_pins["a"]
        x_sup = x_side_of[id(inv_bb)]
        x_j = rh_bb.left - 1.5
        if abs(x_j - x_sup) < 1.5:
            x_j = min(x_sup, rh_bb.left) - 1.5
        assert abs(x_j - x_sup) >= 1.5, (tag, x_j, x_sup)
        if abs(tm_xy[1] - rbot[1]) < 0.05:
            m2_h(min(tm_xy[0], rbot[0]), tm_xy[1],
                 max(tm_xy[0], rbot[0]), f"{tag}_tm_r")
        else:
            m2_h(min(tm_xy[0], x_j), tm_xy[1], max(tm_xy[0], x_j),
                 f"{tag}_tm_rh")
            m2_to_m3(x_j, tm_xy[1], f"{tag}_tm_r_up")
            m3_v(x_j, tm_xy[1], rbot[1], f"{tag}_tm_r_v")
            m2_to_m3(x_j, rbot[1], f"{tag}_tm_r_dn")
            m2_h(min(x_j, rbot[0]), rbot[1], max(x_j, rbot[0]),
                 f"{tag}_tm_r_bot")
        # same node → inv.a (M2/M3); M3 X must miss supply risers
        if abs(rbot[1] - ya) < 0.05:
            m2_h(min(rbot[0], xa), ya, max(rbot[0], xa), f"{tag}_tm_a")
        else:
            m2_h(min(rbot[0], x_j), rbot[1], max(rbot[0], x_j),
                 f"{tag}_tm_a0")
            m2_to_m3(x_j, rbot[1], f"{tag}_tm_up")
            m3_v(x_j, rbot[1], ya, f"{tag}_tm_v")
            m2_to_m3(x_j, ya, f"{tag}_tm_dn")
            m2_h(x_j, ya, xa, f"{tag}_tm_a1")
        lift_to_m2(xa, ya, f"{tag}_a", face="W")
        # rtop → inv.y on corridor side (M2/M3); keep clear of supply y_over/y_under
        xy, yy = inv_pins["y"]
        y_out = (inv_bb.top + 1.5) if rtop_side == "N" else (inv_bb.bottom - 1.5)
        assert abs(y_out - y_over) >= 1.5 and abs(y_out - y_under) >= 1.5, (
            f"{tag} AC corridor y_out={y_out} collides supply "
            f"y_over={y_over} y_under={y_under}")
        x_east = inv_bb.right + 1.5
        m2_to_m3(rtop[0], rtop[1], f"{tag}_rt_up")
        m3_v(rtop[0], rtop[1], y_out, f"{tag}_rt_v")
        m2_to_m3(rtop[0], y_out, f"{tag}_rt_dn")
        m2_h(rtop[0], y_out, x_east, f"{tag}_rt_h")
        m2_to_m3(x_east, y_out, f"{tag}_rt_up2")
        m3_v(x_east, y_out, yy, f"{tag}_rt_v2")
        m2_to_m3(x_east, yy, f"{tag}_rt_dn2")
        m2_h(x_east, yy, xy, f"{tag}_rt_y")
        lift_to_m2(xy, yy, f"{tag}_y", face="E")
        return cm_bb, m5_xy, tm_xy, rh_bb

    m5_tp = m5_tn = None
    tm_tp = tm_tn = None

    if stage_ge(stage, "ac_p"):
        print("AC tp pocket (100 fF)", flush=True)
        cm_p, m5_tp, tm_tp, _ = wire_ac_pocket(
            mim_in, inv_p_bb, ip, y_p + 2.0, "tp", rtop_side="S")

    if stage_ge(stage, "ac_n"):
        print("AC tn pocket (100 fF)", flush=True)
        cm_n, m5_tn, tm_tn, _ = wire_ac_pocket(
            mim_in, inv_n_bb, inn, y_n + 2.0, "tn", rtop_side="S")

    if stage_ge(stage, "xc"):
        print("XC gap stubs + cross (M2/M3)", flush=True)
        signal_ew(ip["y"], inv_p_bb, xca["a"], xca_bb, "x_o2p_to_xca")
        signal_ew(inn["y"], inv_n_bb, xcb["a"], xcb_bb, "x_o2n_to_xcb")
        # Cross on separate M2 Y / M3 X corridors
        y_lo = max(inv_n_bb.top, xcb_bb.top) + 1.5
        y_hi = min(inv_p_bb.bottom, xca_bb.bottom) - 1.5
        assert y_hi >= y_lo + 1.0, (y_lo, y_hi)
        x_e_a = min(mid_p_bb.left, mid_n_bb.left) - 4.0
        x_e_b = x_e_a - 2.0
        _sup = {x_side_of[id(b)] for b in (
            inv_p_bb, inv_n_bb, xca_bb, xcb_bb)}
        x_c_a = inv_n_bb.right + 1.5
        x_c_b = inv_p_bb.right + 3.0

        def cross_m2m3(pin_xc, bb_xc, pin_inv, bb_inv, y_g, x_e, x_c, tag):
            lift_to_m2(pin_xc[0], pin_xc[1], f"{tag}_xc", face="E")
            lift_to_m2(pin_inv[0], pin_inv[1], f"{tag}_inv", face="E")
            # Always start at pin X (not bb.right) so M2 merges with pad [DS]
            m2_h(pin_xc[0], pin_xc[1], x_e, f"{tag}_out")
            m2_to_m3(x_e, pin_xc[1], f"{tag}_eup")
            m3_v(x_e, pin_xc[1], y_g, f"{tag}_ev")
            m2_to_m3(x_e, y_g, f"{tag}_edn")
            m2_h(x_c, y_g, x_e, f"{tag}_inh")
            m2_to_m3(x_c, y_g, f"{tag}_cup")
            m3_v(x_c, y_g, pin_inv[1], f"{tag}_cv")
            m2_to_m3(x_c, pin_inv[1], f"{tag}_cdn")
            m2_h(pin_inv[0], pin_inv[1], x_c, f"{tag}_to")
            print(f"  {tag} cross y={y_g:.3f} x_e={x_e:.3f}", flush=True)

        cross_m2m3(xca["y"], xca_bb, inn["y"], inv_n_bb, y_lo, x_e_a, x_c_a,
                   "xca_y_to_o2n")
        cross_m2m3(xcb["y"], xcb_bb, ip["y"], inv_p_bb, y_hi, x_e_b, x_c_b,
                   "xcb_y_to_o2p")

    if stage_ge(stage, "mid"):
        print("AC middle 50 fF + mid inv", flush=True)
        _, m5_mpi, tm_mpi, _ = wire_ac_pocket(
            mim_mid, mid_p_bb, mp, oy_mp + 2.0, "midp", rtop_side="S")
        _, m5_mni, tm_mni, _ = wire_ac_pocket(
            mim_mid, mid_n_bb, mn, oy_mn + 2.0, "midn", rtop_side="S")
        y_feed_p = max(inv_p_bb.top, mid_p_bb.top) + 1.5
        y_feed_n = max(inv_n_bb.top, mid_n_bb.top) + 1.5
        assert y_vbuf >= y_feed_p + 2.0, (y_vbuf, y_feed_p)
        lift_to_m2(ip["y"][0], ip["y"][1], "yo2p", face="E")
        lift_to_m2(inn["y"][0], inn["y"][1], "yo2n", face="E")
        for y_feed, m5_xy, y_pin, x_ref, tag in (
                (y_feed_p, m5_mpi, ip["y"][1], inv_p_bb, "p"),
                (y_feed_n, m5_mni, inn["y"][1], inv_n_bb, "n")):
            x_f = x_ref.right + 1.5
            m2_h(x_ref.right + 0.1, y_pin, x_f, f"feed_{tag}0")
            m2_to_m3(x_f, y_pin, f"feed_{tag}_up0")
            m3_v(x_f, y_pin, y_feed, f"feed_{tag}_v")
            m2_to_m3(x_f, y_feed, f"feed_{tag}_dn0")
            m2_h(x_f, y_feed, m5_xy[0], f"feed_{tag}_h")
            m2_to_m3(m5_xy[0], y_feed, f"feed_{tag}_up1")
            m3_v(m5_xy[0], y_feed, m5_xy[1], f"feed_{tag}_dn")
        signal_ew(mp["y"], mid_p_bb, op["a"], out_p_bb, "midp_to_outp")
        signal_ew(mn["y"], mid_n_bb, on["a"], out_n_bb, "midn_to_outn")

    x_e_face_ck = None  # anti-phase east spine; ck pins flush here [P2.7.4c]
    y_ap_lo = y_ap_hi = None
    if stage_ge(stage, "ap"):
        print("Anti-phase ckp/ckn (1/2 inv)", flush=True)
        y_lo = max(out_n_bb.top, ap_b_bb.top) + 1.5
        y_hi = min(out_p_bb.bottom, ap_a_bb.bottom) - 1.5
        assert y_hi >= y_lo + 1.0, (y_lo, y_hi)
        x_e_a = max(ap_a_bb.right, ap_b_bb.right) + 2.0
        x_e_b = x_e_a + 2.0
        x_e_face_ck = x_e_b
        y_ap_lo, y_ap_hi = y_lo, y_hi
        x_c_a = out_n_bb.right + 1.5
        x_c_b = out_p_bb.right + 1.5
        signal_ew(op["y"], out_p_bb, apa["a"], ap_a_bb, "ckp_to_apa")
        signal_ew(on["y"], out_n_bb, apb["a"], ap_b_bb, "ckn_to_apb")

        def cross_ap(pin_ap, bb_ap, pin_out, bb_out, y_g, x_e, x_c, tag):
            lift_to_m2(pin_ap[0], pin_ap[1], f"{tag}_ap", face="E")
            lift_to_m2(pin_out[0], pin_out[1], f"{tag}_out", face="E")
            m2_h(pin_ap[0], pin_ap[1], x_e, f"{tag}_o")
            m2_to_m3(x_e, pin_ap[1], f"{tag}_eup")
            m3_v(x_e, pin_ap[1], y_g, f"{tag}_ev")
            m2_to_m3(x_e, y_g, f"{tag}_edn")
            m2_h(x_c, y_g, x_e, f"{tag}_inh")
            m2_to_m3(x_c, y_g, f"{tag}_cup")
            m3_v(x_c, y_g, pin_out[1], f"{tag}_cv")
            m2_to_m3(x_c, pin_out[1], f"{tag}_cdn")
            m2_h(pin_out[0], pin_out[1], x_c, f"{tag}_to")

        cross_ap(apa["y"], ap_a_bb, on["y"], out_n_bb, y_lo, x_e_a, x_c_a,
                 "ap_ckn_on_ckp")
        cross_ap(apb["y"], ap_b_bb, op["y"], out_p_bb, y_hi, x_e_b, x_c_b,
                 "ap_ckp_on_ckn")

    # ---- Top pins (rim; supplies already on M4) ----
    bb = top.bbox().to_dtype(ly.dbu)

    def pin_m1(name, x, y):
        PF.place_pin(top, m1, m1pin, m1txt, x, y, name)

    # vcv / gnd on M4 rim via short via14 already; add pin text on M1 at rim
    # after dropping via14 from rim M4… use M1 pin over via at rail ends
    # Top supply pins: via stack from M4 rail down to M1 pin text
    xp = 0.5 * (x_lo_r + x_hi_r)
    via(vs34, xp, y_vbuf, "vbuf_pin_v34")
    via(vs23, xp, y_vbuf, "vbuf_pin_v23")
    vx, vy = via(vs12, xp, y_vbuf, "vbuf_pin_v12")
    m1_pad(vx, vy, "vbuf_pin_m1")
    pin_m1("vbuf", vx, vy)
    via(vs34, xp, y_gnd, "gnd_pin_v34")
    via(vs23, xp, y_gnd, "gnd_pin_v23")
    gx, gy = via(vs12, xp, y_gnd, "gnd_pin_v12")
    m1_pad(gx, gy, "gnd_pin_m1")
    pin_m1("gnd", gx, gy)

    if stage_ge(stage, "ac_p") and m5_tp:
        lift_to_m2(m5_tp[0], m5_tp[1], "tp_lift")
        m2_h(bb.left + 0.5, m5_tp[1], m5_tp[0], "tp_m2")
        drop_m2_to_m1(bb.left + 0.5, m5_tp[1], "tp_drop")
        pin_m1("tp", bb.left + 0.5, m5_tp[1])
    if stage_ge(stage, "ac_n") and m5_tn:
        lift_to_m2(m5_tn[0], m5_tn[1], "tn_lift")
        m2_h(bb.left + 0.5, m5_tn[1], m5_tn[0], "tn_m2")
        drop_m2_to_m1(bb.left + 0.5, m5_tn[1], "tn_drop")
        pin_m1("tn", bb.left + 0.5, m5_tn[1])
    if stage_ge(stage, "ap"):
        assert x_e_face_ck is not None and y_ap_hi is not None, "ap spine"
        x_ck_e = x_e_face_ck
        x_ckp_col = x_ck_e - 2.0  # match cross_ap x_e_a/x_e_b split
        # Sch AC-cross: Cccp from tn→p-chain→ckp, Cccn from tp→n-chain→ckn.
        # Bring clocks to the **S face** for N-stack abut with cml_dff_uhf
        # (decisions 2026-11-28) [HAND].
        y_s_face = bb.bottom  # S rim (= gnd rail) for N-stack abut [HAND]
        # ckn: east spine at op Y → S face (same X as spine)
        m3_v(x_ck_e, y_ap_hi, op["y"][1], "ckn_pin_v")
        m2_to_m3(x_ck_e, op["y"][1], "ckn_pin_u")
        m3_v(x_ck_e, op["y"][1], y_s_face, "ckn_s_dn")
        m2_to_m3(x_ck_e, y_s_face, "ckn_s_d")
        drop_m2_to_m1(x_ck_e, y_s_face, "ckn_drop")
        pin_m1("ckn", x_ck_e, y_s_face)
        # ckp: inner col at on Y → private X on S
        x_ckp_s = x_ck_e - 2.0
        m3_v(x_ckp_col, y_ap_lo, on["y"][1], "ckp_pin_v")
        m2_to_m3(x_ckp_col, on["y"][1], "ckp_pin_u")
        m2_h(x_ckp_col, on["y"][1], x_ckp_s, "ckp_pin_h")
        m2_to_m3(x_ckp_s, on["y"][1], "ckp_s_u")
        m3_v(x_ckp_s, on["y"][1], y_s_face, "ckp_s_dn")
        m2_to_m3(x_ckp_s, y_s_face, "ckp_s_d")
        drop_m2_to_m1(x_ckp_s, y_s_face, "ckp_drop")
        pin_m1("ckp", x_ckp_s, y_s_face)

    if not stage_ge(stage, "ap"):
        for name, (x, y) in (
                ("a_p", ip["a"]), ("y_p", ip["y"]),
                ("a_n", inn["a"]), ("y_n", inn["y"]),
                ("a_xca", xca["a"]), ("y_xca", xca["y"]),
                ("a_xcb", xcb["a"]), ("y_xcb", xcb["y"]),
                ("a_mp", mp["a"]), ("y_mp", mp["y"]),
                ("a_mn", mn["a"]), ("y_mn", mn["y"]),
                ("a_op", op["a"]), ("y_op", op["y"]),
                ("a_on", on["a"]), ("y_on", on["y"])):
            pin_m1(name, x, y)

    guard.check_top_shapes(
        top, [(m1, "M1"), (m2, "M2"), (m3, "M3"), (m4, "M4"),
              (m5, "M5"), (tm1, "TM1")], tag_prefix="scan")

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) * 1e-6
    print(f"lo_buffer stage={stage} bbox {bb}; area {area:.5f} mm² [GDS]",
          flush=True)
    print(f"GUARD PASS: {guard.summary()}", flush=True)

    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)

    spice = _spice_for_stage(stage)
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(spice)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage={stage}\narea_mm2={area:.5f}\n"
        f"tm1_w={TM1_W}\nm1_stub_max={M1_STUB_MAX}\n"
        f"guard={guard.summary()}\n")
    print(f"wrote {gds}", flush=True)
    return 0


def _spice_for_stage(stage):
    """Flat spice for LVS — golden names from analog/lo/sch/netlists/lo_buffer.spice."""
    cm50 = CMIM_LVS
    cm100 = CMIM_IN_LVS
    rh = RHIGH_L_LVS
    if stage != "full" and stage != "ap":
        ports = (
            "vbuf gnd tp tn ckp ckn a_p y_p a_n y_n "
            "a_mp y_mp a_mn y_mn a_op y_op a_on y_on")
        stub = (
            f"Mxb1pp y_p a_p vbuf vbuf sg13_lv_pmos w=4u l=0.13u\n"
            f"Mxb1pn y_p a_p gnd gnd sg13_lv_nmos w=2u l=0.13u\n"
            f"Mxb1np y_n a_n vbuf vbuf sg13_lv_pmos w=4u l=0.13u\n"
            f"Mxb1nn y_n a_n gnd gnd sg13_lv_nmos w=2u l=0.13u\n")
        return f"* stage {stage} stub\n.subckt {CELL} {ports}\n{stub}.ends\n"
    return f"""* P2.7.4b lo_buffer B2=4 [SCH] stage={stage}
.subckt {CELL} tp tn ckp ckn vbuf gnd
Cccp x_bip tn cap_cmim w={cm100:.3f}u l={cm100:.3f}u m=1
Rrfp x_bip x_bop gnd rhigh w=0.5u l={rh:.2f}u b=0 m=1
Mxb1pp x_bop x_bip vbuf vbuf sg13_lv_pmos w=4u l=0.13u
Mxb1pn x_bop x_bip gnd gnd sg13_lv_nmos w=2u l=0.13u
Cccmp x_mip x_bop cap_cmim w={cm50:.3f}u l={cm50:.3f}u m=1
Rrfmp x_mip x_bmp gnd rhigh w=0.5u l={rh:.2f}u b=0 m=1
Mxbmpp x_bmp x_mip vbuf vbuf sg13_lv_pmos w=6u l=0.13u
Mxbmpn x_bmp x_mip gnd gnd sg13_lv_nmos w=3u l=0.13u
Mxb2pp ckp x_bmp vbuf vbuf sg13_lv_pmos w=8.0u l=0.13u
Mxb2pn ckp x_bmp gnd gnd sg13_lv_nmos w=4.0u l=0.13u
Cccn x_bin tp cap_cmim w={cm100:.3f}u l={cm100:.3f}u m=1
Rrfn x_bin x_bon gnd rhigh w=0.5u l={rh:.2f}u b=0 m=1
Mxb1np x_bon x_bin vbuf vbuf sg13_lv_pmos w=4u l=0.13u
Mxb1nn x_bon x_bin gnd gnd sg13_lv_nmos w=2u l=0.13u
Cccmn x_min x_bon cap_cmim w={cm50:.3f}u l={cm50:.3f}u m=1
Rrfmn x_min x_bmn gnd rhigh w=0.5u l={rh:.2f}u b=0 m=1
Mxbmnp x_bmn x_min vbuf vbuf sg13_lv_pmos w=6u l=0.13u
Mxbmnn x_bmn x_min gnd gnd sg13_lv_nmos w=3u l=0.13u
Mxb2np ckn x_bmn vbuf vbuf sg13_lv_pmos w=8.0u l=0.13u
Mxb2nn ckn x_bmn gnd gnd sg13_lv_nmos w=4.0u l=0.13u
Mxbxpp x_bon x_bop vbuf vbuf sg13_lv_pmos w=1u l=0.13u
Mxbxpn x_bon x_bop gnd gnd sg13_lv_nmos w=0.5u l=0.13u
Mxbxnp x_bop x_bon vbuf vbuf sg13_lv_pmos w=1u l=0.13u
Mxbxnn x_bop x_bon gnd gnd sg13_lv_nmos w=0.5u l=0.13u
Mxbopp ckn ckp vbuf vbuf sg13_lv_pmos w=2u l=0.13u
Mxbopn ckn ckp gnd gnd sg13_lv_nmos w=1u l=0.13u
Mxbonp ckp ckn vbuf vbuf sg13_lv_pmos w=2u l=0.13u
Mxbonn ckp ckn gnd gnd sg13_lv_nmos w=1u l=0.13u
.ends
"""


if __name__ == "__main__":
    raise SystemExit(main())
