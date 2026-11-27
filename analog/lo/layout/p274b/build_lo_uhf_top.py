#!/usr/bin/env python3
"""P2.7.4c — compact lo_uhf_top [SCH / decisions Band-top placement].

Placement (N=VCO, S=mixer): bias|buffer; dff R180; conv R270; johnson R270.
y: conv.y(S) ↔ john.x_clk(N) short (conv leaf y is E → R270 puts it S).
Phases on johnson S. Stages: power|bias|buffer|divider|converter|y|lo_out|full
Prove DRC+LVS+netgen after each (caller). Stop at first merge.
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
CELL = "lo_uhf_top"
GAP = 3.0
Y_GAP = 4.0  # conv↔john y abut clearance (2 µm → y MERGE) [LVS]
MW = 0.40
HW = 0.5 * MW
M1_PAD = 0.50
VIA_GAP = 0.70
BUS = 2.0  # M3 pitch [DRC M3.b]
# bias↔buf: nb_lo + tp + tn at BUS (3 µm gap → M3.b / tn|vdd) [LVS]
BIAS_BUF_GAP = 3 * BUS + 2.0
# dff↔conv: two ÷2 buses + clear of dff S-face vdv M2 (was qp|vdv) [LVS]
DFF_CONV_GAP = 3 * BUS + 2.0
STAGES = ("power", "bias", "buffer", "divider", "converter", "y",
          "lo_out", "full")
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
    print(f"=== build {CELL} stage={stage} compact ===", flush=True)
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
            x0, y0 = x, y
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

    def m2_v(x, y0, y1, tag):
        box(m2, x - HW, min(y0, y1) - HW, x + HW, max(y0, y1) + HW,
            tag, "M2")

    def m3_v(x, y0, y1, tag):
        box(m3, x - HW, min(y0, y1) - HW, x + HW, max(y0, y1) + HW,
            tag, "M3")

    def m4_h(x0, y, x1, tag):
        box(m4, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M4")

    def m2_to_m3(x, y, tag):
        via(vs23, x, y, f"{tag}_v23")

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
              f"bb=({bb.left:.1f},{bb.bottom:.1f};{bb.right:.1f},{bb.top:.1f})",
              flush=True)
        return {"bb": bb, "pins": pins, "ox": ox, "oy": oy, "rot": rot}

    # ---- load ----
    leaves = {}
    for key, gds, cname in (
            ("bias", "lo_bias.gds", "lo_bias"),
            ("buf", "lo_buffer.gds", "lo_buffer"),
            ("dff", "cml_dff_uhf.gds", "cml_dff_uhf"),
            ("conv", "cml_conv.gds", "cml_conv"),
            ("john", "lo_johnson_uhf.gds", "lo_johnson_uhf"),
    ):
        cid = load_cell(ly, gds, cname)
        pins0 = parse_pins(ly, cid, m1txt)
        bb0 = ly.cell(cid).bbox().to_dtype(ly.dbu)
        leaves[key] = {"cid": cid, "pins0": pins0, "bb0": bb0}
        print(f"  leaf {key} pins={sorted(pins0)}", flush=True)

    # ---- compact place: johnson R270 at origin; stack north ----
    # johnson R270: x_clk N, phases S. conv R270: y S (leaf y is E), dp/dn N.
    j = leaves["john"]
    placed = {}
    placed["john"] = place(j["cid"], 0.0, 0.0, "john", j["pins0"], rot=270)

    c = leaves["conv"]
    jclk = placed["john"]["pins"]["x_clk"]
    y_off = rot_xy(*c["pins0"]["y"], 270)
    corners = [(c["bb0"].left, c["bb0"].bottom), (c["bb0"].right, c["bb0"].bottom),
               (c["bb0"].left, c["bb0"].top), (c["bb0"].right, c["bb0"].top)]
    rc = [rot_xy(x, y, 270) for x, y in corners]
    c_ymin = min(y for _, y in rc)
    # Face abut: conv.bb.bottom = john.bb.top + Y_GAP; y-pin X = x_clk X
    cy = placed["john"]["bb"].top + Y_GAP - c_ymin
    cx = jclk[0] - y_off[0]
    placed["conv"] = place(c["cid"], cx, cy, "conv", c["pins0"], rot=270)

    # dff R180 above conv: qp/qn S → conv dp/dn N
    d = leaves["dff"]
    dcorners = [(d["bb0"].left, d["bb0"].bottom), (d["bb0"].right, d["bb0"].bottom),
                (d["bb0"].left, d["bb0"].top), (d["bb0"].right, d["bb0"].top)]
    rd = [rot_xy(x, y, 180) for x, y in dcorners]
    d_ymin = min(y for _, y in rd)
    d_xmin = min(x for x, _ in rd)
    d_xmax = max(x for x, _ in rd)
    conv_cx = 0.5 * (placed["conv"]["bb"].left + placed["conv"]["bb"].right)
    dx = conv_cx - 0.5 * (d_xmin + d_xmax)
    dy = placed["conv"]["bb"].top + DFF_CONV_GAP - d_ymin
    placed["dff"] = place(d["cid"], dx, dy, "dff", d["pins0"], rot=180)

    # buffer R0 west of dff (VCO side); ck: buffer E ↔ dff W
    b = leaves["buf"]
    bx = placed["dff"]["bb"].left - GAP - b["bb0"].right
    by = placed["dff"]["bb"].bottom - b["bb0"].bottom
    placed["buf"] = place(b["cid"], bx, by, "buf", b["pins0"], rot=0)

    bi = leaves["bias"]
    bix = placed["buf"]["bb"].left - BIAS_BUF_GAP - bi["bb0"].right
    biy = placed["buf"]["bb"].top - bi["bb0"].top
    placed["bias"] = place(bi["cid"], bix, biy, "bias", bi["pins0"], rot=0)

    bbs = [p["bb"] for p in placed.values()]
    x_left = min(b.left for b in bbs)
    x_right = max(b.right for b in bbs)
    y_bot = min(b.bottom for b in bbs)
    y_top = max(b.top for b in bbs)
    y_gnd = y_bot - 6.0
    y_sup0 = y_top + 6.0
    y_ring_n = y_top + 4.0
    y_ring_s = y_bot - 4.0
    x_face_w = x_left - 3.0
    y_face_s = y_bot - 4.0
    y_face_n = y_top + 3.0

    def nearest_face(tag, pname):
        bb = placed[tag]["bb"]
        p = placed[tag]["pins"][pname]
        dists = {
            "W": abs(p[0] - bb.left), "E": abs(p[0] - bb.right),
            "S": abs(p[1] - bb.bottom), "N": abs(p[1] - bb.top),
        }
        return min(dists, key=dists.get)

    def h_clear(x0, y, x1, skip=None):
        """True if M2 H at y from x0→x1 only face-kisses children [GUARD]."""
        from assembly_guard import penetration_depth
        lo, hi = min(x0, x1) - HW, max(x0, x1) + HW
        class _B:
            pass
        b = _B()
        b.left, b.right, b.bottom, b.top = lo, hi, y - HW, y + HW
        for cname, cbb in guard.children:
            if skip and cname == skip:
                continue
            if penetration_depth(b, cbb) > guard.face_allow:
                return False
        return True

    def v_clear(x, y0, y1, skip=None):
        """True if vertical at x from y0→y1 only face-kisses children [GUARD]."""
        from assembly_guard import penetration_depth
        lo, hi = min(y0, y1) - HW, max(y0, y1) + HW
        class _B:
            pass
        b = _B()
        b.left, b.right, b.bottom, b.top = x - HW, x + HW, lo, hi
        for cname, cbb in guard.children:
            if skip and cname == skip:
                continue
            if penetration_depth(b, cbb) > guard.face_allow:
                return False
        return True

    def escape_to_rail(pin, face, tag, y_rail, cx, own=None, track=0):
        """Face stub → private ring track → corridor M3 → rail [GUARD/LVS].

        Always climb to a *north* private track when the face is N/E (never
        drop M2 through the stack). South/west may jog locally if clear.
        track: distinct M2 ring Y so domains never share a jog [LVS].
        """
        vx, vy = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        y_r = y_ring_n + track * BUS  # private north track always for climbs

        def via_corridor_from(x, y):
            if abs(x - cx) > 0.01:
                m2_h(x, y, cx, f"{tag}_jog")
            m2_to_m3(cx, y, f"{tag}_u")
            m3_v(cx, y, y_rail, f"{tag}_v")

        # M2 H ring tracks at y_ring_n+k*BUS — M2 V through that band
        # shorts domains (gnd H × vbuf V). Use private Y above all. [LVS]
        y_safe = y_ring_n + (12 + track) * BUS

        if face == "N":
            m2_to_m3(vx, vy, f"{tag}_u0")
            m3_v(vx, vy, y_safe, f"{tag}_m3up")
            m2_to_m3(vx, y_safe, f"{tag}_d0")
            via_corridor_from(vx, y_safe)
        elif face == "S":
            # Never M2 H at pin Y (dff S: vdv+qp/qn/dp/dn → qp|vdv) [LVS]
            # Never M3 down through southern children at pin X [GUARD]
            # Short M3 into own south channel, M2 H to cx, M3 to apron/rail.
            bb = placed[own]["bb"] if own else None
            y_apron = y_bot - 6.0 - track * BUS
            y_jog = (bb.bottom - 1.5 - track * BUS) if bb else (vy - 2.0)
            m2_to_m3(vx, vy, f"{tag}_u0")
            m3_v(vx, vy, y_jog, f"{tag}_m3dn")
            m2_to_m3(vx, y_jog, f"{tag}_d0")
            if abs(vx - cx) > 0.01:
                m2_h(vx, y_jog, cx, f"{tag}_jog")
                m2_to_m3(cx, y_jog, f"{tag}_u1")
            m3_v(cx, y_jog, y_apron, f"{tag}_m3ap")
            m3_v(cx, y_apron, y_rail, f"{tag}_v")
        elif face == "W":
            # Only direct H if corridor is on the same (west) side [LVS]
            if cx <= vx and h_clear(vx, vy, cx, skip=own):
                m2_h(vx, vy, cx, f"{tag}_jog")
                m2_to_m3(cx, vy, f"{tag}_u")
                m3_v(cx, vy, y_rail, f"{tag}_v")
            else:
                x_w = min(vx, x_left - 3.0 - track * BUS)
                if abs(vx - x_w) > 0.01:
                    m2_h(vx, vy, x_w, f"{tag}_w")
                m2_to_m3(x_w, vy, f"{tag}_u0")
                m3_v(x_w, vy, y_r, f"{tag}_m3up")
                m2_to_m3(x_w, y_r, f"{tag}_d0")
                via_corridor_from(x_w, y_r)
        else:  # E — only on private corridor cx (x_right+3 is vdd's cx) [LVS]
            if h_clear(vx, vy, cx, skip=own):
                m2_h(vx, vy, cx, f"{tag}_e")
                m2_to_m3(cx, vy, f"{tag}_u")
                m3_v(cx, vy, y_rail, f"{tag}_v")
            else:
                bb = placed[own]["bb"] if own else None
                y_n = (bb.top + VIA_GAP) if bb else y_r
                if v_clear(vx, vy, y_n, skip=own):
                    m2_v(vx, vy, y_n, f"{tag}_up")
                    vy = y_n
                if h_clear(vx, vy, cx, skip=own):
                    m2_h(vx, vy, cx, f"{tag}_e")
                    m2_to_m3(cx, vy, f"{tag}_u")
                    m3_v(cx, vy, y_rail, f"{tag}_v")
                else:
                    m2_to_m3(vx, vy, f"{tag}_u0")
                    m3_v(vx, vy, y_r, f"{tag}_m3up")
                    m2_to_m3(vx, y_r, f"{tag}_d0")
                    via_corridor_from(vx, y_r)
        via(vs34, cx, y_rail, f"{tag}_v34")
        box(m4, cx - HW, y_rail - HW, cx + HW, y_rail + HW, f"{tag}_m4", "M4")

    # ---- power ----
    if stage_ge(stage, "power"):
        print("power: shared gnd + separate supplies", flush=True)
        m4_h(x_left - 6.0, y_gnd, x_right + 6.0, "gnd_rail")
        # gnd taps share the net — one ring track (0); distinct X corridors
        for i, tag in enumerate(("bias", "buf", "dff", "conv", "john")):
            face = nearest_face(tag, "gnd")
            cx = x_left - 3.0 - i * BUS
            escape_to_rail(placed[tag]["pins"]["gnd"], face, f"{tag}_gnd",
                           y_gnd, cx, own=tag, track=0)
        # Each supply domain: private ring track + private M4 Y + private X [LVS]
        for i, (tag, pin) in enumerate((
                ("bias", "vdd"), ("buf", "vbuf"), ("dff", "vdv"),
                ("conv", "vcv"), ("john", "vdg"),
        )):
            face = nearest_face(tag, pin)
            y_rail = y_sup0 + i * BUS
            cx = x_right + 3.0 + i * BUS
            m4_h(x_left - 2.0, y_rail, x_right + 6.0 + i * BUS, f"{tag}_{pin}_rail")
            escape_to_rail(placed[tag]["pins"][pin], face, f"{tag}_{pin}",
                           y_rail, cx, own=tag, track=1 + i)

    # ---- bias nb_lo ----
    if stage_ge(stage, "bias"):
        print("bias nb_lo → dff (via north ring)", flush=True)
        a = placed["bias"]["pins"]["nb_lo"]
        b = placed["dff"]["pins"]["nb_lo"]
        fa = nearest_face("bias", "nb_lo")  # E
        fb = nearest_face("dff", "nb_lo")   # E after R180
        xa, ya = lift_to_m2(a[0], a[1], "nb_a", face=fa)
        xb, ybb = lift_to_m2(b[0], b[1], "nb_b", face=fb)
        # M3 verticals to a bus Y above all supply/gnd M2 ring tracks.
        # x_de must NOT be dff.right+2 — that column is vdv S-escape [LVS]
        y_nb = y_ring_n + 8 * BUS
        # Channel cols: bias.right+BUS = nb_lo; +2BUS = tp; +3BUS = tn [M3.b]
        x_nb = placed["bias"]["bb"].right + BUS
        x_de = placed["dff"]["bb"].right + 2.0 + 3 * BUS
        m2_h(xa, ya, x_nb, "nb_ag")
        m2_to_m3(x_nb, ya, "nb_au")
        m3_v(x_nb, ya, y_nb, "nb_av")
        m2_to_m3(x_nb, y_nb, "nb_ad")
        m2_h(xb, ybb, x_de, "nb_be")
        m2_to_m3(x_de, ybb, "nb_bu")
        m3_v(x_de, ybb, y_nb, "nb_bv")
        m2_to_m3(x_de, y_nb, "nb_bd")
        m2_h(x_nb, y_nb, x_de, "nb_bus")

    # ---- buffer ck → dff ck ----
    if stage_ge(stage, "buffer"):
        print("buffer ckp/ckn → dff", flush=True)
        # Stay in buf↔dff GAP only — do not drop into conv Y (M2.b) [DRC]
        y_gap_lo = max(placed["buf"]["bb"].bottom, placed["dff"]["bb"].bottom)
        y_gap_hi = min(placed["buf"]["bb"].top, placed["dff"]["bb"].top)
        # Mid-gap horizontal buses (above conv.top)
        y0 = 0.5 * (y_gap_lo + y_gap_hi)
        for i, name in enumerate(("ckp", "ckn")):
            yb = y0 + (i - 0.5) * BUS
            pa = placed["buf"]["pins"][name]
            pb = placed["dff"]["pins"][name]
            xa, ya = lift_to_m2(pa[0], pa[1], f"{name}_a", face="E")
            xb, ybb = lift_to_m2(pb[0], pb[1], f"{name}_b", face="W")
            xg = 0.5 * (placed["buf"]["bb"].right + placed["dff"]["bb"].left)
            xg = xg + (i - 0.5) * BUS
            # Face → gap X at pin Y, then M3 to bus Y, meet in gap [GUARD]
            m2_h(xa, ya, xg, f"{name}_ae")
            m2_to_m3(xg, ya, f"{name}_au")
            m3_v(xg, ya, yb, f"{name}_av")
            m2_to_m3(xg, yb, f"{name}_ad")
            m2_h(xb, ybb, xg, f"{name}_be")
            m2_to_m3(xg, ybb, f"{name}_bu")
            m3_v(xg, ybb, yb, f"{name}_bv")
            m2_to_m3(xg, yb, f"{name}_bd")

    # ---- dff ÷2 feedback + qp/qn → conv dp/dn ----
    if stage_ge(stage, "divider"):
        print("dff ÷2 feedback (S face) + qp/qn → conv", flush=True)
        # Xdiv qn qp ckp ckn qp qn → dp=qn, dn=qp; Xconv qp qn → dp=qp, dn=qn [SCH]
        # Per net: M3 at pin X to private gap Y, M2 H to east spine [LVS]
        for i, (q, d_in, c_pin) in enumerate((
                ("qn", "dp", "dn"),
                ("qp", "dn", "dp"),
        )):
            y_bus = placed["conv"]["bb"].top + 1.5 + i * BUS
            x_col = placed["dff"]["bb"].right + 2.0 + i * BUS
            for pname, face, cell in (
                    (q, "S", "dff"), (d_in, "S", "dff"), (c_pin, "N", "conv")):
                px, py = placed[cell]["pins"][pname]
                vx, vy = lift_to_m2(px, py, f"div_{q}_{pname}", face=face)
                tag = f"div_{q}_{pname}"
                m2_to_m3(vx, vy, f"{tag}_u")
                m3_v(vx, vy, y_bus, f"{tag}_v")
                m2_to_m3(vx, y_bus, f"{tag}_d")
                if abs(vx - x_col) > 0.01:
                    m2_h(vx, y_bus, x_col, f"{tag}_bus")
            box(m2, x_col - HW, y_bus - HW, x_col + HW, y_bus + HW,
                f"div_{q}_cap", "M2")

    # ---- y abut ----
    if stage_ge(stage, "y"):
        print("y: conv.y(S) → john.x_clk(N)", flush=True)
        pa = placed["conv"]["pins"]["y"]
        pb = placed["john"]["pins"]["x_clk"]
        xa, ya = lift_to_m2(pa[0], pa[1], "y_a", face="S")
        xb, yb = lift_to_m2(pb[0], pb[1], "y_b", face="N")
        # M3 V on private X east of pins (away from john gnd) — no M2 V [LVS]
        x_y = max(xa, xb) + BUS
        if abs(xa - x_y) > 0.01:
            m2_h(xa, ya, x_y, "y_a_jog")
        m2_to_m3(x_y, ya, "y_au")
        m3_v(x_y, ya, yb, "y_v")
        m2_to_m3(x_y, yb, "y_bd")
        if abs(xb - x_y) > 0.01:
            m2_h(x_y, yb, xb, "y_b_jog")

    # ---- LO outs: already on S — short matched stubs ----
    if stage_ge(stage, "lo_out"):
        print("LO outs x_p* on S (matched stubs)", flush=True)
        names = ["x_p0", "x_p1", "x_p2", "x_p3"]
        pins = [placed["john"]["pins"][n] for n in names]
        # equal stub length south
        y_pin = min(p[1] for p in pins) - 4.0
        # match X = pin X (no jog) → equal length if pins share Y; pad if not
        ys = [p[1] for p in pins]
        L = [p[1] - y_pin for p in pins]
        Lmax = max(L)
        for i, name in enumerate(names):
            px, py = pins[i]
            xa, ya = lift_to_m2(px, py, f"{name}_p", face="S")
            # Matched M3 stubs south (no M2 V; no gnd straps — they ate x_p3) [LVS]
            m2_to_m3(xa, ya, f"{name}_u")
            m3_v(xa, ya, y_pin, f"{name}_v")
            m2_to_m3(xa, y_pin, f"{name}_d")
            via(vs12, xa, y_pin, f"{name}_p12")
            box(m1, xa - 0.25, y_pin - 0.25, xa + 0.25, y_pin + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, xa, y_pin, name)

    # ---- top ports (supplies from power; signals as stages complete) ----
    if stage_ge(stage, "power"):
        print("top supply ports", flush=True)
        # Order MUST match escape_to_rail supply loop (bias vdd first) [LVS]
        for i, (name, tag, pin) in enumerate((
                ("vdd", "bias", "vdd"), ("vbuf", "buf", "vbuf"),
                ("vdv", "dff", "vdv"), ("vcv", "conv", "vcv"),
                ("vdg", "john", "vdg"),
        )):
            cx = x_right + 3.0 + i * BUS
            y_rail = y_sup0 + i * BUS
            y_pin = y_rail
            PF.place_pin(top, m1, m1pin, m1txt, cx, y_pin, name)
            via(vs12, cx, y_pin, f"{name}_p12")
            via(vs23, cx, y_pin, f"{name}_p23")
            via(vs34, cx, y_pin, f"{name}_p34")
        PF.place_pin(top, m1, m1pin, m1txt, x_left - 3.0, y_gnd, "gnd")
        via(vs12, x_left - 3.0, y_gnd, "gnd12")
        via(vs23, x_left - 3.0, y_gnd, "gnd23")
        via(vs34, x_left - 3.0, y_gnd, "gnd34")

    if stage_ge(stage, "bias"):
        # Private climb X + bus Y — same W-face vx shorted en|nbias [LVS]
        for i, name in enumerate(("nbias", "en_lodiv")):
            p = placed["bias"]["pins"][name]
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face="W")
            x_col = x_left - 3.0 - 6 * BUS - i * BUS
            x_up = vx - i * BUS
            y_bus = y_ring_n + (10 + i) * BUS
            if abs(x_up - vx) > 0.01:
                m2_h(vx, vy, x_up, f"{name}_off")
            m2_to_m3(x_up, vy, f"{name}_u")
            m3_v(x_up, vy, y_bus, f"{name}_up")
            m2_to_m3(x_up, y_bus, f"{name}_d")
            m2_h(x_up, y_bus, x_col, f"{name}_bus")
            m2_to_m3(x_col, y_bus, f"{name}_cu")
            m3_v(x_col, y_bus, vy, f"{name}_dn")
            m2_to_m3(x_col, vy, f"{name}_cd")
            box(m2, x_col - HW, vy - HW, x_col + HW, vy + HW,
                f"{name}_m2p", "M2")
            via(vs12, x_col, vy, f"{name}_p12")
            box(m1, x_col - 0.25, vy - 0.25, x_col + 0.25, vy + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_col, vy, name)

    if stage_ge(stage, "buffer") or stage_ge(stage, "full"):
        # tp/tn: channel M3 (bias.right+2/3*BUS), H north of bias, west climb.
        # Never share X with bias vdd escape; never M2 under bias [LVS]
        for i, name in enumerate(("tp", "tn")):
            p = placed["buf"]["pins"][name]
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face="W")
            x_col = x_left - 3.0 - 8 * BUS - i * BUS
            y_pin = y_ring_n + (20 + i) * BUS
            y_bus = placed["bias"]["bb"].top + 2.0 + i * BUS
            x_up = placed["bias"]["bb"].right + (2 + i) * BUS
            if abs(vx - x_up) > 0.01:
                m2_h(vx, vy, x_up, f"{name}_to_up")
            m2_to_m3(x_up, vy, f"{name}_u0")
            m3_v(x_up, vy, y_bus, f"{name}_up0")
            m2_to_m3(x_up, y_bus, f"{name}_d0")
            m2_h(x_up, y_bus, x_col, f"{name}_north")
            m2_to_m3(x_col, y_bus, f"{name}_u1")
            m3_v(x_col, y_bus, y_pin, f"{name}_up")
            m2_to_m3(x_col, y_pin, f"{name}_d1")
            via(vs12, x_col, y_pin, f"{name}_p12")
            via(vs23, x_col, y_pin, f"{name}_p23")
            box(m2, x_col - HW, y_pin - HW, x_col + HW, y_pin + HW,
                f"{name}_m2p", "M2")
            box(m1, x_col - 0.25, y_pin - 0.25, x_col + 0.25, y_pin + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_col, y_pin, name)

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

    parts = []
    for leaf in ("lo_bias", "lo_buffer", "cml_dff_uhf", "cml_conv",
                 "lo_johnson_uhf"):
        parts.append(open(os.path.join(OUT, f"{leaf}.spice")).read().rstrip())
    parts.append(
        f"* {CELL} hierarchical LVS compact [SCH]\n"
        f".subckt {CELL} tp tn nbias en_lodiv "
        f"x_p0 x_p1 x_p2 x_p3 vbuf vdv vcv vdg vdd gnd\n"
        f"Xbias nbias en_lodiv nb_lo vdd gnd lo_bias\n"
        f"Xbuf tp tn ckp ckn vbuf gnd lo_buffer\n"
        f"Xdiv qn qp ckp ckn qp qn nb_lo vdv gnd cml_dff_uhf\n"
        f"Xconv qp qn x_clk vcv gnd cml_conv\n"
        f"Xjohn x_clk x_p0 x_p1 x_p2 x_p3 vdg gnd lo_johnson_uhf\n"
        f".ends\n"
    )
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write("\n".join(parts) + "\n")
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage={stage}\narea={area:.5f}\nbb={bb}\ncompact=1\n")
    return area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
