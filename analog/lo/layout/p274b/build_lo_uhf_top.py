#!/usr/bin/env python3
"""P2.7.4c — mesh lo_uhf_top [SCH / decisions 2026-11-27].

Placement (N=VCO, S=mixer): bias|buffer north of dff; dff R180; conv R270;
johnson R270. Supplies: M4 mesh over cells; channels sized by track count.
y: conv.y(S) ↔ john.x_clk(N). Phases on johnson S.
Stages: power|bias|buffer|divider|converter|y|lo_out|full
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
Y_GAP = 4.0
MW = 0.40
HW = 0.5 * MW
M1_PAD = 0.50
VIA_GAP = 0.70
BUS = 2.0  # M3 pitch [DRC M3.b]
# Track-count channels [HAND mesh plan]
DFF_CONV_GAP = 2 * BUS + 2.0   # ÷2 buses
BIAS_BUF_GAP = BUS + 1.0       # nb_lo
EAST_CH = 2 * 3.0 + 1.0        # ckp/ckn at SUP_VIA_PITCH [M3.b]
BUF_DFF_GAP = 2 * 3.0 + 2.0    # 2 ck tracks @ 3 µm pitch [M3.b]
TM2_W = 2.0                    # TopMetal2 min width [DS]
TM2_HW = 0.5 * TM2_W
TM2_PITCH = 5.0                # supply stripe pitch (> TM2 space) [HAND]
# Metal3→TM2 via_stack bbox ≈ 2×2 µm; pitch must keep vias from kissing [LVS]
SUP_VIA_PITCH = 3.0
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


def rot_bb_extents(bb0, rot):
    corners = [(bb0.left, bb0.bottom), (bb0.right, bb0.bottom),
               (bb0.left, bb0.top), (bb0.right, bb0.top)]
    rc = [rot_xy(x, y, rot) for x, y in corners]
    return (min(x for x, _ in rc), min(y for _, y in rc),
            max(x for x, _ in rc), max(y for _, y in rc))


def build(stage: str) -> float:
    print(f"=== build {CELL} stage={stage} mesh ===", flush=True)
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
    # Mesh on TopMetal2 — leaves use M4/TM1; no leaf TM2 [GDS/_leaf_metal]
    vs3tm2 = pcell("via_stack", {
        "b_layer": "Metal3", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m3 = ly.layer(30, 0)
    m4 = ly.layer(50, 0)
    tm2 = ly.layer(134, 0)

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

    def m3_h(x0, y, x1, tag):
        box(m3, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M3")

    def m4_h(x0, y, x1, tag):
        box(m4, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M4")

    def tm2_h(x0, y, x1, tag):
        box(tm2, min(x0, x1) - TM2_HW, y - TM2_HW,
            max(x0, x1) + TM2_HW, y + TM2_HW, tag, "TM2")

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

    # ---- mesh place: john R270; stack north; buffer N of dff ----
    j = leaves["john"]
    placed = {}
    placed["john"] = place(j["cid"], 0.0, 0.0, "john", j["pins0"], rot=270)

    c = leaves["conv"]
    jclk = placed["john"]["pins"]["x_clk"]
    y_off = rot_xy(*c["pins0"]["y"], 270)
    _, c_ymin, _, _ = rot_bb_extents(c["bb0"], 270)
    cy = placed["john"]["bb"].top + Y_GAP - c_ymin
    cx = jclk[0] - y_off[0]
    placed["conv"] = place(c["cid"], cx, cy, "conv", c["pins0"], rot=270)

    d = leaves["dff"]
    d_xmin, d_ymin, d_xmax, _ = rot_bb_extents(d["bb0"], 180)
    conv_cx = 0.5 * (placed["conv"]["bb"].left + placed["conv"]["bb"].right)
    dx = conv_cx - 0.5 * (d_xmin + d_xmax)
    dy = placed["conv"]["bb"].top + DFF_CONV_GAP - d_ymin
    placed["dff"] = place(d["cid"], dx, dy, "dff", d["pins0"], rot=180)

    # buffer north of dff (VCO)
    b = leaves["buf"]
    dff_bb = placed["dff"]["bb"]
    bx = dff_bb.left - b["bb0"].left
    by = dff_bb.top + BUF_DFF_GAP - b["bb0"].bottom
    placed["buf"] = place(b["cid"], bx, by, "buf", b["pins0"], rot=0)

    # bias north of buffer (same width budget; nb_lo south into buf/dff) [HAND]
    bi = leaves["bias"]
    bix = placed["buf"]["bb"].left - bi["bb0"].left
    biy = placed["buf"]["bb"].top + BIAS_BUF_GAP - bi["bb0"].bottom
    placed["bias"] = place(bi["cid"], bix, biy, "bias", bi["pins0"], rot=0)

    bbs = [p["bb"] for p in placed.values()]
    x_left = min(bb.left for bb in bbs)
    x_right = max(bb.right for bb in bbs)
    y_bot = min(bb.bottom for bb in bbs)
    y_top = max(bb.top for bb in bbs)
    # Channels OUTSIDE the union bbox so M3 climbs never hit children [GUARD]
    x_east0 = x_right + 1.0          # ck channel (2 tracks)
    x_east1 = x_east0 + EAST_CH
    x_sup0 = x_east1 + 1.0          # supply via columns (east of ck)
    x_west0 = x_left - 1.0

    def nearest_face(tag, pname):
        bb = placed[tag]["bb"]
        p = placed[tag]["pins"][pname]
        dists = {
            "W": abs(p[0] - bb.left), "E": abs(p[0] - bb.right),
            "S": abs(p[1] - bb.bottom), "N": abs(p[1] - bb.top),
        }
        return min(dists, key=dists.get)

    def tap_to_mesh(pin, face, tag, y_m, x_ch, x_edge):
        """Face → walk own perimeter to channel → M3 to mesh Y → via34 → M4.

        Stay in the 1.5 µm apron of *this* child only, then enter the global
        outside channel. No M4 verticals across foreign mesh Y.
        """
        own = tag.split("_")[0]
        bb = placed[own]["bb"]
        vx, vy = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        # Target corner of own apron toward the channel
        if x_ch < bb.left:
            x_ap = bb.left - 1.5
        else:
            x_ap = bb.right + 1.5
        if face == "S":
            y_ap = bb.bottom - 1.5
        elif face == "N":
            y_ap = bb.top + 1.5
        else:
            # E/W: prefer the apron toward y_m to shorten the later climb
            y_ap = bb.top + 1.5 if y_m >= 0.5 * (bb.top + bb.bottom) else (
                bb.bottom - 1.5)
        # Along-face then out: M3 only in own-apron / channel (not through body)
        if face in ("N", "S"):
            if abs(vy - y_ap) > 0.01:
                m2_to_m3(vx, vy, f"{tag}_u0")
                m3_v(vx, vy, y_ap, f"{tag}_ap")
                m2_to_m3(vx, y_ap, f"{tag}_d0")
                vy = y_ap
            if abs(vx - x_ap) > 0.01:
                m2_h(vx, vy, x_ap, f"{tag}_along")
                vx = x_ap
        else:
            if abs(vx - x_ap) > 0.01:
                m2_h(vx, vy, x_ap, f"{tag}_out")
                vx = x_ap
            if abs(vy - y_ap) > 0.01:
                m2_to_m3(vx, vy, f"{tag}_u0")
                m3_v(vx, vy, y_ap, f"{tag}_ap")
                m2_to_m3(vx, y_ap, f"{tag}_d0")
                vy = y_ap
        # Now (vx,vy) is at own corner apron — H/V into global channel
        if abs(vx - x_ch) > 0.01:
            m2_h(vx, vy, x_ch, f"{tag}_to_ch")
        m2_to_m3(x_ch, vy, f"{tag}_u")
        m3_v(x_ch, vy, y_m, f"{tag}_m3")
        via(vs3tm2, x_ch, y_m, f"{tag}_v3tm2")
        tm2_h(x_ch, y_m, x_edge, f"{tag}_tm2feed")

    # TM2 mesh stripes spanning cell X (over children; no leaf TM2) [HAND]
    domains = [
        ("gnd", None, "gnd"),
        ("vdd", "bias", "vdd"),
        ("vbuf", "buf", "vbuf"),
        ("vdv", "dff", "vdv"),
        ("vcv", "conv", "vcv"),
        ("vdg", "john", "vdg"),
    ]
    y_mesh = {}
    n_dom = len(domains)
    span = max(y_top - y_bot, (n_dom + 1) * TM2_PITCH)
    for i, (net, _tag, _pin) in enumerate(domains):
        y_mesh[net] = y_bot + (i + 1) * (span / (n_dom + 1))

    # ---- power: TM2 mesh + outside-channel taps ----
    if stage_ge(stage, "power"):
        print("power: TM2 mesh over cells + channel taps", flush=True)
        for net, _tag, _pin in domains:
            tm2_h(x_left, y_mesh[net], x_right, f"{net}_mesh")
        x_gnd = x_west0 - 0.5 * BUS
        for tag in ("bias", "buf", "dff", "conv", "john"):
            face = nearest_face(tag, "gnd")
            tap_to_mesh(placed[tag]["pins"]["gnd"], face, f"{tag}_gnd",
                        y_mesh["gnd"], x_gnd, x_left)
        for i, (net, tag, pin) in enumerate(domains[1:]):
            face = nearest_face(tag, pin)
            x_ch = x_sup0 + (0.5 + i) * SUP_VIA_PITCH
            tap_to_mesh(placed[tag]["pins"][pin], face, f"{tag}_{pin}",
                        y_mesh[net], x_ch, x_right)

    # ---- bias nb_lo → dff (east of ck channel; keep clear of gnd west spine) ----
    if stage_ge(stage, "bias"):
        print("bias nb_lo → dff", flush=True)
        a = placed["bias"]["pins"]["nb_lo"]
        bpin = placed["dff"]["pins"]["nb_lo"]
        fa = nearest_face("bias", "nb_lo")
        fb = nearest_face("dff", "nb_lo")
        xa, ya = lift_to_m2(a[0], a[1], "nb_a", face=fa)
        xb, yb = lift_to_m2(bpin[0], bpin[1], "nb_b", face=fb)
        # private column east of ck, west of supply vias
        x_nb = x_east1 + 0.5 * BUS
        y_north = max(placed["bias"]["bb"].top, placed["buf"]["bb"].top) + 1.5
        y_gap = placed["dff"]["bb"].top + 1.5
        if fb == "E":
            x_ent = placed["dff"]["bb"].right + 1.5
        elif fb == "W":
            x_ent = placed["dff"]["bb"].left - 1.5
        else:
            x_ent = x_nb
        # bias face → north → east to x_nb → down to dff gap → into dff face
        m2_to_m3(xa, ya, "nb_au0")
        m3_v(xa, ya, y_north, "nb_ap")
        m2_to_m3(xa, y_north, "nb_ad0")
        m2_h(xa, y_north, x_nb, "nb_to_ch")
        m2_to_m3(x_nb, y_north, "nb_au")
        m3_v(x_nb, y_north, y_gap, "nb_av")
        m2_to_m3(x_nb, y_gap, "nb_ad")
        if abs(x_nb - x_ent) > 0.01:
            m2_h(x_nb, y_gap, x_ent, "nb_gap")
        m2_to_m3(x_ent, y_gap, "nb_eu")
        m3_v(x_ent, y_gap, yb, "nb_edn")
        m2_to_m3(x_ent, yb, "nb_ed")
        if abs(x_ent - xb) > 0.01:
            m2_h(x_ent, yb, xb, "nb_be")

    # ---- buffer ck → dff: east ch → dff-conv gap → west face (no H through dff) ----
    if stage_ge(stage, "buffer"):
        print("buffer ckp/ckn → dff (east channel + gap)", flush=True)
        for i, name in enumerate(("ckp", "ckn")):
            x_ch = x_east0 + (0.5 + i) * SUP_VIA_PITCH
            pa = placed["buf"]["pins"][name]
            pb = placed["dff"]["pins"][name]
            xa, ya = lift_to_m2(pa[0], pa[1], f"{name}_a", face="E")
            xb, yb = lift_to_m2(pb[0], pb[1], f"{name}_b", face="W")
            # use buf↔dff gap (not dff↔conv — reserved for ÷2) [LVS]
            y_bus = placed["dff"]["bb"].top + 1.5 + i * SUP_VIA_PITCH
            x_w = placed["dff"]["bb"].left - 1.5
            m2_h(xa, ya, x_ch, f"{name}_ae")
            m2_to_m3(x_ch, ya, f"{name}_au")
            m3_v(x_ch, ya, y_bus, f"{name}_av")
            m2_to_m3(x_ch, y_bus, f"{name}_ad")
            m2_h(x_ch, y_bus, x_w, f"{name}_gap")
            m2_to_m3(x_w, y_bus, f"{name}_wu")
            m3_v(x_w, y_bus, yb, f"{name}_wv")
            m2_to_m3(x_w, yb, f"{name}_wd")
            m2_h(x_w, yb, xb, f"{name}_be")

    # ---- dff ÷2 + qp/qn → conv ----
    if stage_ge(stage, "divider"):
        print("dff ÷2 feedback + qp/qn → conv", flush=True)
        for i, (q, d_in, c_pin) in enumerate((
                ("qn", "dp", "dn"),
                ("qp", "dn", "dp"),
        )):
            y_bus = placed["conv"]["bb"].top + 1.5 + i * BUS
            x_col = placed["dff"]["bb"].right + 1.0 + i * BUS
            # keep ÷2 cols out of east ck channel if possible
            if x_col >= x_east0:
                x_col = placed["dff"]["bb"].left - 1.0 - i * BUS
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

    # ---- converter stage placeholder (cells already placed) ----
    if stage_ge(stage, "converter"):
        print("converter placed (dp/dn wired in divider)", flush=True)

    # ---- y abut ----
    if stage_ge(stage, "y"):
        print("y: conv.y(S) → john.x_clk(N)", flush=True)
        pa = placed["conv"]["pins"]["y"]
        pb = placed["john"]["pins"]["x_clk"]
        xa, ya = lift_to_m2(pa[0], pa[1], "y_a", face="S")
        xb, yb = lift_to_m2(pb[0], pb[1], "y_b", face="N")
        x_y = max(xa, xb) + BUS
        # keep y col clear of john body
        if x_y < placed["john"]["bb"].right + 1.0:
            x_y = placed["john"]["bb"].right + 1.0 + BUS
        if abs(xa - x_y) > 0.01:
            m2_h(xa, ya, x_y, "y_a_jog")
        m2_to_m3(x_y, ya, "y_au")
        m3_v(x_y, ya, yb, "y_v")
        m2_to_m3(x_y, yb, "y_bd")
        if abs(xb - x_y) > 0.01:
            m2_h(x_y, yb, xb, "y_b_jog")

    # ---- LO outs ----
    if stage_ge(stage, "lo_out"):
        print("LO outs x_p* on S (matched stubs)", flush=True)
        names = ["x_p0", "x_p1", "x_p2", "x_p3"]
        pins = [placed["john"]["pins"][n] for n in names]
        y_pin = min(p[1] for p in pins) - 4.0
        for i, name in enumerate(names):
            px, py = pins[i]
            xa, ya = lift_to_m2(px, py, f"{name}_p", face="S")
            m2_to_m3(xa, ya, f"{name}_u")
            m3_v(xa, ya, y_pin, f"{name}_v")
            m2_to_m3(xa, y_pin, f"{name}_d")
            via(vs12, xa, y_pin, f"{name}_p12")
            box(m1, xa - 0.25, y_pin - 0.25, xa + 0.25, y_pin + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, xa, y_pin, name)

    # ---- top ports ----
    if stage_ge(stage, "power"):
        print("top supply ports on mesh", flush=True)
        for i, net in enumerate(("vdd", "vbuf", "vdv", "vcv", "vdg")):
            x_ch = x_sup0 + (0.5 + i) * SUP_VIA_PITCH
            cx = x_sup0 + (0.5 + 5) * SUP_VIA_PITCH + 2.0 + i * BUS
            yy = y_mesh[net]
            tm2_h(x_ch, yy, cx, f"{net}_port_tm2")
            via(vs3tm2, cx, yy, f"{net}_p3tm2")
            via(vs23, cx, yy, f"{net}_p23")
            via(vs12, cx, yy, f"{net}_p12")
            box(m1, cx - 0.25, yy - 0.25, cx + 0.25, yy + 0.25,
                f"{net}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, cx, yy, net)
        gx = x_west0 - 3 * BUS - 2.0
        gy = y_mesh["gnd"]
        tm2_h(gx, gy, x_west0 - 0.5 * BUS, "gnd_port_tm2")
        via(vs3tm2, gx, gy, "gnd_p3tm2")
        via(vs23, gx, gy, "gnd_p23")
        via(vs12, gx, gy, "gnd_p12")
        box(m1, gx - 0.25, gy - 0.25, gx + 0.25, gy + 0.25, "gnd_m1p", "M1")
        PF.place_pin(top, m1, m1pin, m1txt, gx, gy, "gnd")

    if stage_ge(stage, "bias"):
        for i, name in enumerate(("nbias", "en_lodiv")):
            p = placed["bias"]["pins"][name]
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face="W")
            x_col = x_left - 3.0 - (2 + i) * BUS
            m2_h(vx, vy, x_col, f"{name}_bus")
            via(vs12, x_col, vy, f"{name}_p12")
            box(m1, x_col - 0.25, vy - 0.25, x_col + 0.25, vy + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_col, vy, name)

    if stage_ge(stage, "buffer") or stage_ge(stage, "full"):
        for i, name in enumerate(("tp", "tn")):
            p = placed["buf"]["pins"][name]
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face="W")
            # private west columns + private north Y (was tn|tp + M3.b) [LVS]
            x_up = placed["buf"]["bb"].left - 1.5 - i * SUP_VIA_PITCH
            x_col = x_west0 - (4 + i) * SUP_VIA_PITCH
            y_pin = y_top + 3.0 + i * SUP_VIA_PITCH
            if abs(vx - x_up) > 0.01:
                m2_h(vx, vy, x_up, f"{name}_to_up")
            m2_to_m3(x_up, vy, f"{name}_u0")
            m3_v(x_up, vy, y_pin, f"{name}_up")
            m2_to_m3(x_up, y_pin, f"{name}_d0")
            m2_h(x_up, y_pin, x_col, f"{name}_bus")
            via(vs12, x_col, y_pin, f"{name}_p12")
            via(vs23, x_col, y_pin, f"{name}_p23")
            box(m2, x_col - HW, y_pin - HW, x_col + HW, y_pin + HW,
                f"{name}_m2p", "M2")
            box(m1, x_col - 0.25, y_pin - 0.25, x_col + 0.25, y_pin + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, x_col, y_pin, name)

    guard.check_top_shapes(top, [(m1, "M1"), (m2, "M2"), (m3, "M3"),
                                 (m4, "M4"), (tm2, "TM2")])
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
        f"* {CELL} hierarchical LVS mesh [SCH]\n"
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
        f"stage={stage}\narea={area:.5f}\nbb={bb}\nmesh=1\n")
    return area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
