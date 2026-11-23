#!/usr/bin/env python3
"""P2.7.4c — assemble lo_uhf_top from proved leaves [SCH].

Children: lo_bias, lo_buffer, cml_dff_uhf, cml_conv, lo_johnson_uhf.
Stages: power | bias | buffer | divider | converter | y | lo_out | full
Plan: out/summary_p274c_bandtop_plan.txt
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
Y_GAP = 2.0  # conv.y ↔ john.x_clk [HAND short]
MW = 0.40
HW = 0.5 * MW
M1_PAD = 0.50
FACE_IN = 0.25
BUS = 1.0
VIA_GAP = 0.70  # outside-face via clearance [DRC M2.b]
STAGES = ("power", "bias", "buffer", "divider", "converter", "y",
          "lo_out", "full")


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
    ly.cell(cid).name = name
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
    print(f"=== build {CELL} stage={stage} ===", flush=True)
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
        # Mostly outside the face; leaf pins can sit ~0.5 µm inset [GDS]
        h = 0.5 * M1_PAD
        # End at pin center so inset pins stay ≤ face_allow 0.55 [GUARD]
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
        # M1 to pin; via12 + M2 only in the gap outside the face [GUARD]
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
            box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2pin", "M2")
            via(vs12, x, y, f"{tag}_v12")
            return x, y
        # M1 jog pin → outside via; do not extend past pin into child [GUARD]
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

    def m3_h(x0, y, x1, tag):
        box(m3, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M3")

    def m4_h(x0, y, x1, tag):
        box(m4, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M4")

    def m2_to_m3(x, y, tag):
        via(vs23, x, y, f"{tag}_v23")
        return x, y

    def place(cid, ox, oy, tag, pins0, strip=True):
        tr = pya.Trans(pya.Trans.R0, um(ox), um(oy))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_child(tag, bb)
        if strip:
            PF.strip_pin_texts(ly.cell(cid), m1txt)
        pins = {k: (ox + v[0], oy + v[1]) for k, v in pins0.items()}
        print(f"  place {tag} bb=({bb.left:.2f},{bb.bottom:.2f};"
              f"{bb.right:.2f},{bb.top:.2f})", flush=True)
        return {"bb": bb, "pins": pins, "ox": ox, "oy": oy}

    # ---- load leaves ----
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
        print(f"  leaf {key} bb0=({bb0.left:.2f},{bb0.bottom:.2f};"
              f"{bb0.right:.2f},{bb0.top:.2f}) "
              f"pins={sorted(pins0)}", flush=True)

    # ---- place: johnson at origin; conv west abutting y/x_clk ----
    j = leaves["john"]
    c = leaves["conv"]
    # Align conv.y to john.x_clk; GAP between conv.right and john.left
    jx, jy = 0.0, 0.0
    y_clk0 = j["pins0"]["x_clk"]
    y_y0 = c["pins0"]["y"]
    # world x_clk after place = (jx+y_clk0[0], jy+y_clk0[1])
    # world y after place = (cx+y_y0[0], cy+y_y0[1])
    # Want cy+y_y0[1] = jy+y_clk0[1]
    cy = jy + y_clk0[1] - y_y0[1]
    # Want cx + bb0.right + Y_GAP = jx + bb0.left  (faces)
    cx = jx + j["bb0"].left - Y_GAP - c["bb0"].right

    placed = {}
    placed["john"] = place(j["cid"], jx, jy, "john", j["pins0"])
    placed["conv"] = place(c["cid"], cx, cy, "conv", c["pins0"])

    # dff west of conv; align bottoms roughly, leave GAP
    d = leaves["dff"]
    dx = placed["conv"]["bb"].left - GAP - d["bb0"].right
    # raise dff so qp/qn (N) sit near conv mid height for short N→W
    # Align dff.top near conv.vcv / mid
    dy = placed["conv"]["bb"].bottom - d["bb0"].bottom
    placed["dff"] = place(d["cid"], dx, dy, "dff", d["pins0"])

    # buffer west of dff
    b = leaves["buf"]
    bx = placed["dff"]["bb"].left - GAP - b["bb0"].right
    by = placed["dff"]["bb"].bottom - b["bb0"].bottom
    placed["buf"] = place(b["cid"], bx, by, "buf", b["pins0"])

    # bias NW of buffer
    bi = leaves["bias"]
    bix = placed["buf"]["bb"].left - GAP - bi["bb0"].right
    biy = placed["buf"]["bb"].top - bi["bb0"].top
    placed["bias"] = place(bi["cid"], bix, biy, "bias", bi["pins0"])

    child_bbs = [p["bb"] for p in placed.values()]
    x_left = min(b.left for b in child_bbs)
    x_right = max(b.right for b in child_bbs)
    y_bot = min(b.bottom for b in child_bbs)
    y_top = max(b.top for b in child_bbs)
    y_gnd = y_bot - 8.0
    y_vdd = y_top + 8.0
    x_face_w = x_left - 4.0 + FACE_IN
    x_face_e = x_right + 4.0 - FACE_IN
    y_face_s = y_bot - 20.0  # LO outs corridor
    y_face_n = y_top + 4.0

    def tap_rail(pin, y_rail, tag, face):
        vx, vy = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_to_m3(vx, vy, f"{tag}_u")
        m3_v(vx, vy, y_rail, f"{tag}_v")
        via(vs34, vx, y_rail, f"{tag}_v34")
        box(m3, vx - HW, y_rail - HW, vx + HW, y_rail + HW,
            f"{tag}_m3", "M3")
        box(m4, vx - HW, y_rail - HW, vx + HW, y_rail + HW,
            f"{tag}_m4", "M4")

    # ---- power: shared gnd only; each supply domain stays separate [LVS] ----
    if stage_ge(stage, "power"):
        print("power M4 gnd + per-domain supply stubs", flush=True)
        m4_h(x_left - 2.0, y_gnd, x_right + 2.0, "gnd_rail")
        for tag, face in (("bias", "S"), ("buf", "S"), ("dff", "S"),
                          ("conv", "S"), ("john", "S")):
            tap_rail(placed[tag]["pins"]["gnd"], y_gnd, f"{tag}_gnd", face)
        # Separate N-rail Y per domain so vbuf/vdv/vcv/vdg/vdd never merge
        for i, (tag, pin, face) in enumerate((
                ("bias", "vdd", "N"),
                ("buf", "vbuf", "N"),
                ("dff", "vdv", "N"),
                ("conv", "vcv", "N"),
                ("john", "vdg", "E"),
        )):
            p = placed[tag]["pins"][pin]
            y_rail = y_vdd + i * 2.0
            m4_h(p[0] - 2.0, y_rail, p[0] + 2.0, f"{tag}_{pin}_rail")
            if face == "E":
                vx, vy = lift_to_m2(p[0], p[1], f"{tag}_{pin}_p", face="E")
                xj = vx + 2.0 + i * 0.5
                m2_h(vx, vy, xj, f"{tag}_{pin}_jog")
                m2_to_m3(xj, vy, f"{tag}_{pin}_u")
                m3_v(xj, vy, y_rail, f"{tag}_{pin}_v")
                via(vs34, xj, y_rail, f"{tag}_{pin}_v34")
                box(m4, xj - HW, y_rail - HW, xj + HW, y_rail + HW,
                    f"{tag}_{pin}_m4", "M4")
            else:
                tap_rail(p, y_rail, f"{tag}_{pin}", face)

    # ---- bias: nb_lo bias→dff ----
    if stage_ge(stage, "bias"):
        print("bias nb_lo", flush=True)
        a = placed["bias"]["pins"]["nb_lo"]
        b = placed["dff"]["pins"]["nb_lo"]
        y_bus = min(a[1], b[1]) - 3.0
        # clear of children: south of both
        y_bus = min(placed["bias"]["bb"].bottom,
                    placed["dff"]["bb"].bottom) - 3.0
        xa, ya = lift_to_m2(a[0], a[1], "nb_a", face="E")
        xb, yb = lift_to_m2(b[0], b[1], "nb_b", face="W")
        m2_to_m3(xa, ya, "nb_au")
        m3_v(xa, ya, y_bus, "nb_av")
        m2_to_m3(xa, y_bus, "nb_ad")
        m2_to_m3(xb, yb, "nb_bu")
        m3_v(xb, yb, y_bus, "nb_bv")
        m2_to_m3(xb, y_bus, "nb_bd")
        m2_h(xa, y_bus, xb, "nb_bus")

    # ---- buffer ck → dff ck (south U-bus, matched; no child cross) ----
    if stage_ge(stage, "buffer"):
        print("buffer ckp/ckn → dff", flush=True)
        y0 = min(placed["buf"]["bb"].bottom,
                 placed["dff"]["bb"].bottom) - 4.0
        x_e = max(placed["buf"]["bb"].right,
                  placed["dff"]["bb"].right) + 3.0
        for i, name in enumerate(("ckp", "ckn")):
            yb = y0 - i * BUS
            xe = x_e + i * BUS
            pa = placed["buf"]["pins"][name]
            pb = placed["dff"]["pins"][name]
            # E-face stub east, drop M3 to south bus (clear of children)
            xa, ya = lift_to_m2(pa[0], pa[1], f"{name}_a", face="E")
            xb, ybb = lift_to_m2(pb[0], pb[1], f"{name}_b", face="E")
            xa2 = placed["buf"]["bb"].right + 1.0 + i * 0.5
            xb2 = placed["dff"]["bb"].right + 1.0 + i * 0.5
            m2_h(xa, ya, xa2, f"{name}_ae")
            m2_to_m3(xa2, ya, f"{name}_au")
            m3_v(xa2, ya, yb, f"{name}_av")
            m2_to_m3(xa2, yb, f"{name}_ad")
            m2_h(xb, ybb, xb2, f"{name}_be")
            m2_to_m3(xb2, ybb, f"{name}_bu")
            m3_v(xb2, ybb, yb, f"{name}_bv")
            m2_to_m3(xb2, yb, f"{name}_bd")
            m2_h(min(xa2, xb2), yb, max(xa2, xb2, xe), f"{name}_bus")

    # ---- divider qp/qn → conv dp/dn ----
    # SCH: Xconv qp qn x_clk → dp=qp, dn=qn (DFF feedback cross is inside leaf)
    if stage_ge(stage, "divider"):
        print("dff qp/qn → conv dp/dn", flush=True)
        pairs = (("qp", "dp"), ("qn", "dn"))
        y_top_bus = max(placed["dff"]["bb"].top,
                        placed["conv"]["bb"].top) + 3.0
        for i, (src, dst) in enumerate(pairs):
            yb = y_top_bus + i * BUS
            pa = placed["dff"]["pins"][src]
            pb = placed["conv"]["pins"][dst]
            xa, ya = lift_to_m2(pa[0], pa[1], f"{src}_a", face="N")
            xb, ybb = lift_to_m2(pb[0], pb[1], f"{dst}_b", face="W")
            m2_to_m3(xa, ya, f"{src}_au")
            m3_v(xa, ya, yb, f"{src}_av")
            m2_to_m3(xa, yb, f"{src}_ad")
            # west of conv: drop to pin y then east to pin
            x_w = placed["conv"]["bb"].left - 2.0 - i * BUS
            m2_h(xa, yb, x_w, f"{src}_bus")
            m2_to_m3(x_w, yb, f"{src}_tu")
            m3_v(x_w, yb, ybb, f"{src}_tv")
            m2_to_m3(x_w, ybb, f"{src}_td")
            m2_h(x_w, ybb, xb, f"{src}_to")

    # ---- converter already placed; y net ----
    if stage_ge(stage, "y"):
        print("y: conv.y → john.x_clk (short)", flush=True)
        pa = placed["conv"]["pins"]["y"]
        pb = placed["john"]["pins"]["x_clk"]
        # same Y by construction; short M2 H in the gap
        xa, ya = lift_to_m2(pa[0], pa[1], "y_a", face="E")
        xb, yb = lift_to_m2(pb[0], pb[1], "y_b", face="W")
        # if Y differs slightly, M3 jog
        if abs(ya - yb) > 0.05:
            m2_to_m3(xa, ya, "y_au")
            m3_v(xa, ya, yb, "y_av")
            m2_to_m3(xa, yb, "y_ad")
            m2_h(xa, yb, xb, "y_bus")
        else:
            m2_h(xa, ya, xb, "y_bus")

    # ---- LO outs: johnson E → top S, matched Manhattan ----
    if stage_ge(stage, "lo_out"):
        print("LO outs x_p* matched to S", flush=True)
        names = ["x_p0", "x_p1", "x_p2", "x_p3"]
        pins = [placed["john"]["pins"][n] for n in names]
        # target S-face X equally spaced under johnson
        n = len(names)
        span = placed["john"]["bb"].right - placed["john"]["bb"].left
        x0 = placed["john"]["bb"].left + 0.15 * span
        x1 = placed["john"]["bb"].right - 0.15 * span
        targets = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
        y_pin = y_face_s
        # Per-phase east spine (do not share one M3 X — that shorts phases) [LVS]
        x_sp0 = placed["john"]["bb"].right + 3.0
        # Corridor south of johnson (not mid-cell) [GUARD]
        y_turn = placed["john"]["bb"].bottom - 5.0
        y_pin = min(y_face_s, y_turn - 8.0)
        spines = [x_sp0 + i * 2.0 for i in range(n)]
        # Match Manhattan lengths with pad jogs on M2 at y_turn
        base = []
        for i, (px, py) in enumerate(pins):
            sp = spines[i]
            Li = abs(sp - px) + abs(py - y_turn) + abs(targets[i] - sp) + abs(
                y_turn - y_pin)
            base.append(Li)
        Lmax = max(base)
        for i, name in enumerate(names):
            px, py = pins[i]
            sp = spines[i]
            pad = Lmax - base[i]
            xa, ya = lift_to_m2(px, py, f"{name}_p", face="E")
            m2_h(xa, ya, sp, f"{name}_e")
            m2_to_m3(sp, ya, f"{name}_u")
            m3_v(sp, ya, y_turn, f"{name}_sd")
            m2_to_m3(sp, y_turn, f"{name}_d")
            xt = targets[i]
            if pad > 0.1:
                x_pad = max(sp, xt) + pad / 2.0
                m2_h(sp, y_turn, x_pad, f"{name}_pad1")
                m2_h(x_pad, y_turn, xt, f"{name}_pad2")
            else:
                m2_h(sp, y_turn, xt, f"{name}_h")
            m2_to_m3(xt, y_turn, f"{name}_tu")
            m3_v(xt, y_turn, y_pin, f"{name}_tv")
            m2_to_m3(xt, y_pin, f"{name}_td")
            lift_to_m2(xt, y_pin, f"{name}_pin", face="S")
            PF.place_pin(top, m1, m1pin, m1txt, xt, y_pin, name)
            if i < n - 1:
                xs = 0.5 * (xt + targets[i + 1])
                # shield tied to gnd rail
                m2_v(xs, y_turn, y_gnd, f"sh_{name}")
                via(vs23, xs, y_gnd, f"sh_{name}_v23")
                via(vs34, xs, y_gnd, f"sh_{name}_v34")

    # ---- top pins ----
    if stage_ge(stage, "full") or stage_ge(stage, "lo_out"):
        print("top ports", flush=True)
        # tp/tn from buffer W → top W (route from outside via)
        for name in ("tp", "tn"):
            p = placed["buf"]["pins"][name]
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face="W")
            PF.place_pin(top, m1, m1pin, m1txt, x_face_w, vy, name)
            m2_h(vx, vy, x_face_w, f"{name}_to")
            lift_to_m2(x_face_w, vy, f"{name}_f", face="E")
        for name in ("nbias", "en_lodiv"):
            p = placed["bias"]["pins"][name]
            vx, vy = lift_to_m2(p[0], p[1], f"{name}_l", face="W")
            PF.place_pin(top, m1, m1pin, m1txt, x_face_w, vy, name)
            m2_h(vx, vy, x_face_w, f"{name}_to")
            lift_to_m2(x_face_w, vy, f"{name}_f", face="E")
        # supply pins on N — each domain's own Y (no shared via stack)
        for i, (name, tag, pin) in enumerate((
                ("vbuf", "buf", "vbuf"),
                ("vdv", "dff", "vdv"),
                ("vcv", "conv", "vcv"),
                ("vdg", "john", "vdg"),
                ("vdd", "bias", "vdd"),
        )):
            x = placed[tag]["pins"][pin][0]
            y_rail = y_vdd + i * 2.0
            y_pin = y_face_n + i * 2.0
            PF.place_pin(top, m1, m1pin, m1txt, x, y_pin, name)
            via(vs12, x, y_pin, f"{name}_pv12")
            via(vs23, x, y_pin, f"{name}_pv23")
            via(vs34, x, y_pin, f"{name}_pv34")
            m3_v(x, y_rail, y_pin, f"{name}_up")
        PF.place_pin(top, m1, m1pin, m1txt, x_face_w, y_gnd, "gnd")
        via(vs12, x_face_w, y_gnd, "gnd_p12")
        via(vs23, x_face_w, y_gnd, "gnd_p23")
        via(vs34, x_face_w, y_gnd, "gnd_p34")

    guard.check_top_shapes(top, [(m1, "M1"), (m2, "M2"), (m3, "M3"),
                                 (m4, "M4")])
    print(f"GUARD PASS: children={len(guard.children)} "
          f"parent_boxes={len(guard.parent_boxes)} "
          f"face_allow={guard.face_allow}", flush=True)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)
    print(f"{CELL} stage={stage} bbox {bb}; area {area:.5f} mm² [GDS]",
          flush=True)

    # hierarchical LVS spice
    parts = []
    for leaf in ("lo_bias", "lo_buffer", "cml_dff_uhf", "cml_conv",
                 "lo_johnson_uhf"):
        sp = os.path.join(OUT, f"{leaf}.spice")
        parts.append(open(sp).read().rstrip() + "\n")
    # top: match SCH connectivity; gnd not "0"
    parts.append(
        f"* {CELL} hierarchical LVS [SCH≡layout]\n"
        f".subckt {CELL} tp tn nbias en_lodiv "
        f"x_p0 x_p1 x_p2 x_p3 vbuf vdv vcv vdg vdd gnd\n"
        f"Xbias nbias en_lodiv nb_lo vdd gnd lo_bias\n"
        f"Xbuf tp tn ckp ckn vbuf gnd lo_buffer\n"
        f"Xdiv qn qp ckp ckn qp qn nb_lo vdv gnd cml_dff_uhf\n"
        f"Xconv qp qn x_clk vcv gnd cml_conv\n"
        f"Xjohn x_clk x_p0 x_p1 x_p2 x_p3 vdg gnd lo_johnson_uhf\n"
        f".ends\n"
    )
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write("\n".join(parts))
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage={stage}\narea={area:.5f}\nbb={bb}\n")
    return area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="full", choices=STAGES)
    args = ap.parse_args()
    build(args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
