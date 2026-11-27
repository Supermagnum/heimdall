#!/usr/bin/env python3
"""P2.7.4c — lo_uhf_top abut + TM2 face-via mesh [SCH / decisions 2026-11-27].

Placement: buffer R0 against dff R180 (ck gap stubs); conv R270; john R270.
Supplies: TM2 mesh over cells; vias on supply face pins (no via columns).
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
BUS = 2.0
DFF_CONV_GAP = 2 * BUS + 2.0
BUF_DFF_GAP = GAP          # ck gap stubs only
BIAS_BUF_GAP = GAP
TM2_W = 2.0
TM2_HW = 0.5 * TM2_W
TM2_PITCH = 5.0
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
    print(f"=== build {CELL} stage={stage} abut-mesh ===", flush=True)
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
    vs3tm2 = pcell("via_stack", {
        "b_layer": "Metal3", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m3 = ly.layer(30, 0)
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

    def m2_to_m3(x, y, tag):
        via(vs23, x, y, f"{tag}_v23")

    def tm2_h(x0, y, x1, tag):
        box(tm2, min(x0, x1) - TM2_HW, y - TM2_HW,
            max(x0, x1) + TM2_HW, y + TM2_HW, tag, "TM2")

    def tm2_v(x, y0, y1, tag):
        box(tm2, x - TM2_HW, min(y0, y1) - TM2_HW,
            x + TM2_HW, max(y0, y1) + TM2_HW, tag, "TM2")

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

    # ---- place: john; conv; dff; buffer WEST (ck abut); bias north of buf ----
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

    # buffer west of dff: E face ck against dff W ck
    b = leaves["buf"]
    dff_bb = placed["dff"]["bb"]
    # align ckp Y: buf ckp leaf y → place so pin Y matches dff ckp
    dck = placed["dff"]["pins"]["ckp"]
    bck0 = b["pins0"]["ckp"]
    by = dck[1] - bck0[1]
    bx = dff_bb.left - BUF_DFF_GAP - b["bb0"].right
    placed["buf"] = place(b["cid"], bx, by, "buf", b["pins0"], rot=0)

    bi = leaves["bias"]
    bix = placed["buf"]["bb"].left - bi["bb0"].left
    biy = placed["buf"]["bb"].top + BIAS_BUF_GAP - bi["bb0"].bottom
    placed["bias"] = place(bi["cid"], bix, biy, "bias", bi["pins0"], rot=0)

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

    # Domains: one face via each; TM2 stripe at that pin Y (no TM2 V across
    # foreign stripes — that shorted domains / TM2.b) [LVS/DRC].
    domains = [
        ("vdd", "bias", "vdd"),
        ("vbuf", "buf", "vbuf"),
        ("vdv", "dff", "vdv"),
        ("vcv", "conv", "vcv"),
        ("vdg", "john", "vdg"),
    ]
    face_ports = {}
    gnd_via_xy = []  # collect for west TM2 spine

    def face_via_tm2(pin, face, tag):
        """Face stub → jog out → TM2 via [GUARD].

        Returns (pin_x, pin_y, via_x, via_y): M1 pin stays at face stub;
        large TM2 via is jogged out.
        """
        px, py = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        vx, vy = px, py
        out = 1.2
        if face == "N":
            m2_to_m3(vx, vy, f"{tag}_u0")
            m3_v(vx, vy, vy + out, f"{tag}_out")
            vy = vy + out
        elif face == "S":
            m2_to_m3(vx, vy, f"{tag}_u0")
            m3_v(vx, vy, vy - out, f"{tag}_out")
            vy = vy - out
        elif face == "E":
            m2_h(vx, vy, vx + out, f"{tag}_out")
            vx = vx + out
            m2_to_m3(vx, vy, f"{tag}_u")
        else:
            m2_h(vx, vy, vx - out, f"{tag}_out")
            vx = vx - out
            m2_to_m3(vx, vy, f"{tag}_u")
        via(vs3tm2, vx, vy, f"{tag}_v3tm2")
        return px, py, vx, vy

    # ---- power ----
    if stage_ge(stage, "power"):
        print("power: TM2 face vias + per-pin-Y stripes", flush=True)
        # Unique mesh Y + private west spine X per domain [LVS].
        # Face via → that spine → mesh Y → H over cells.
        x_mesh0 = x_left + TM2_HW + 0.5
        x_mesh1 = x_right - TM2_HW - 0.5
        y_track = {}
        x_sp = {}
        all_nets = ["gnd"] + [n for n, _, _ in domains]
        for i, net in enumerate(all_nets):
            y_track[net] = y_bot + (i + 1) * TM2_PITCH
            x_sp[net] = x_left - (i + 1) * TM2_PITCH
            tm2_h(x_mesh0, y_track[net], x_mesh1, f"{net}_mesh")

        def feed_to_mesh(vx, vy, net, tag):
            # M3 from face via → north apron → private spine → mesh [LVS]
            xs = x_sp[net]
            y_ap = y_top + 1.5 + all_nets.index(net) * BUS
            m2_to_m3(vx, vy, f"{tag}_u1")
            m3_v(vx, vy, y_ap, f"{tag}_to_ap")
            box(m3, min(vx, xs) - HW, y_ap - HW,
                max(vx, xs) + HW, y_ap + HW, f"{tag}_ap_h", "M3")
            m3_v(xs, y_ap, y_track[net], f"{tag}_sp_v")
            via(vs3tm2, xs, y_track[net], f"{tag}_sp_via")
            tm2_h(xs, y_track[net], x_mesh0, f"{tag}_to_mesh")

        for net, tag, pin in domains:
            face = nearest_face(tag, pin)
            px, py, vx, vy = face_via_tm2(
                placed[tag]["pins"][pin], face, f"{tag}_{pin}")
            feed_to_mesh(vx, vy, net, f"{tag}_{pin}")
            face_ports[net] = (px, py)
        for tag in ("bias", "buf", "dff", "conv", "john"):
            face = nearest_face(tag, "gnd")
            px, py, vx, vy = face_via_tm2(
                placed[tag]["pins"]["gnd"], face, f"{tag}_gnd")
            feed_to_mesh(vx, vy, "gnd", f"{tag}_gnd")
            gnd_via_xy.append((vx, vy, px, py))
        face_ports["gnd"] = (gnd_via_xy[0][2], gnd_via_xy[0][3])

    # ---- bias nb_lo: bias E/S → dff W/S via west apron of dff only ----
    if stage_ge(stage, "bias"):
        print("bias nb_lo → dff", flush=True)
        a = placed["bias"]["pins"]["nb_lo"]
        bpin = placed["dff"]["pins"]["nb_lo"]
        fa = nearest_face("bias", "nb_lo")
        fb = nearest_face("dff", "nb_lo")
        xa, ya = lift_to_m2(a[0], a[1], "nb_a", face=fa)
        xb, yb = lift_to_m2(bpin[0], bpin[1], "nb_b", face=fb)
        # north of bias → west of stack → dff west face
        y_n = placed["bias"]["bb"].top + 1.5
        x_w = min(placed["bias"]["bb"].left, placed["dff"]["bb"].left) - 1.5
        m2_to_m3(xa, ya, "nb_u0")
        m3_v(xa, ya, y_n, "nb_ap")
        m2_to_m3(xa, y_n, "nb_d0")
        m2_h(xa, y_n, x_w, "nb_n")
        m2_to_m3(x_w, y_n, "nb_u1")
        m3_v(x_w, y_n, yb, "nb_v")
        m2_to_m3(x_w, yb, "nb_d1")
        m2_h(x_w, yb, xb, "nb_in")

    # ---- buffer ck gap stubs ----
    if stage_ge(stage, "buffer"):
        print("buffer ckp/ckn gap stubs", flush=True)
        for name in ("ckp", "ckn"):
            pa = placed["buf"]["pins"][name]
            pb = placed["dff"]["pins"][name]
            xa, ya = lift_to_m2(pa[0], pa[1], f"{name}_a", face="E")
            xb, yb = lift_to_m2(pb[0], pb[1], f"{name}_b", face="W")
            # gap is clear — M2 H at each pin Y, M3 jog if Y differs
            if abs(ya - yb) < 0.05:
                m2_h(xa, ya, xb, f"{name}_stub")
            else:
                x_mid = 0.5 * (placed["buf"]["bb"].right
                               + placed["dff"]["bb"].left)
                m2_h(xa, ya, x_mid, f"{name}_a_gap")
                m2_to_m3(x_mid, ya, f"{name}_u")
                m3_v(x_mid, ya, yb, f"{name}_jog")
                m2_to_m3(x_mid, yb, f"{name}_d")
                m2_h(x_mid, yb, xb, f"{name}_b_gap")

    # ---- divider ÷2 + qp/qn → conv ----
    if stage_ge(stage, "divider"):
        print("dff ÷2 + qp/qn → conv", flush=True)
        for i, (q, d_in, c_pin) in enumerate((
                ("qn", "dp", "dn"),
                ("qp", "dn", "dp"),
        )):
            y_bus = placed["conv"]["bb"].top + 1.5 + i * BUS
            x_col = max(placed["dff"]["bb"].right,
                        placed["conv"]["bb"].right) + 1.0 + i * BUS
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

    if stage_ge(stage, "converter"):
        print("converter placed", flush=True)

    # ---- y ----
    if stage_ge(stage, "y"):
        print("y: conv.y(S) → john.x_clk(N)", flush=True)
        pa = placed["conv"]["pins"]["y"]
        pb = placed["john"]["pins"]["x_clk"]
        xa, ya = lift_to_m2(pa[0], pa[1], "y_a", face="S")
        xb, yb = lift_to_m2(pb[0], pb[1], "y_b", face="N")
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
        print("LO outs x_p* S stubs", flush=True)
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

    # ---- top ports: labels at face-via landings (no extra columns) ----
    if stage_ge(stage, "power"):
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
            # short stub north of bias for top pin (face apron)
            y_p = placed["bias"]["bb"].top + 1.5 + i * BUS
            m2_to_m3(vx, vy, f"{name}_u")
            m3_v(vx, vy, y_p, f"{name}_up")
            m2_to_m3(vx, y_p, f"{name}_d")
            via(vs12, vx, y_p, f"{name}_p12")
            box(m1, vx - 0.25, y_p - 0.25, vx + 0.25, y_p + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, vx, y_p, name)

    if stage_ge(stage, "buffer") or stage_ge(stage, "full"):
        for i, name in enumerate(("tp", "tn")):
            p = placed["buf"]["pins"][name]
            face = nearest_face("buf", name)
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face=face)
            # west face of buffer — pin stays at face (VCO side)
            box(m1, vx - 0.25, vy - 0.25, vx + 0.25, vy + 0.25,
                f"{name}_m1p", "M1")
            PF.place_pin(top, m1, m1pin, m1txt, vx, vy, name)

    guard.check_top_shapes(top, [(m1, "M1"), (m2, "M2"), (m3, "M3"),
                                 (tm2, "TM2")])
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
        f"* {CELL} hierarchical LVS abut-mesh [SCH]\n"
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
        f"stage={stage}\narea={area:.5f}\nbb={bb}\nabut_mesh=1\n")
    return area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
