#!/usr/bin/env python3
"""P2.7.4b — clock buffer leaf: cascade inv_s1 → inv_s2 [SCH].

UHF: lo_inv_3_6 → lo_inv_6_12. VHF: lo_inv_1_2 → lo_inv_2_4.
M1 gap stubs only (same method as lo_inv_6_12 parallel join).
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

DBU = 0.001
GAP = 3.0


def um(x):
    return int(round(float(x) / DBU))


def parse_pins(ly, cid, m1txt):
    pins = {}
    for s in ly.cell(cid).shapes(m1txt).each():
        if not s.is_text():
            continue
        raw = s.text
        name = raw[0] if isinstance(raw, tuple) else str(raw)
        m = re.match(r"\('([^']+)'", name)
        if m:
            name = m.group(1)
        pins[name] = (s.text_dtrans.disp.x, s.text_dtrans.disp.y)
    return pins


def load_cell(ly, gds_name, cell_name, as_name=None):
    src = pya.Layout()
    src.read(os.path.join(OUT, gds_name))
    src_top = None
    for c in src.each_cell():
        if c.name == cell_name:
            src_top = c
            break
    if src_top is None:
        src_top = src.top_cell()
    cid = ly.add_cell(as_name or (cell_name + "_lib"))
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = as_name or cell_name
    return cid


PRESETS = {
    "uhf": ("lo_ckbuf_uhf", "lo_inv_3_6", "lo_inv_6_12"),
    "vhf": ("lo_ckbuf_vhf", "lo_inv_1_2", "lo_inv_2_4"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--band", choices=sorted(PRESETS), default="uhf")
    args = ap.parse_args()
    cell, c1, c2 = PRESETS[args.band]

    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)

    c1_cid = load_cell(ly, f"{c1}.gds", c1, as_name=c1)
    c2_cid = load_cell(ly, f"{c2}.gds", c2, as_name=c2 + "_s2")
    p1 = parse_pins(ly, c1_cid, m1txt)
    p2 = parse_pins(ly, c2_cid, m1txt)
    PF.strip_pin_texts(ly.cell(c1_cid), m1txt)
    PF.strip_pin_texts(ly.cell(c2_cid), m1txt)
    bb1_0 = ly.cell(c1_cid).bbox().to_dtype(ly.dbu)
    bb2_0 = ly.cell(c2_cid).bbox().to_dtype(ly.dbu)

    top = ly.create_cell(cell)

    def m1b(x0, y0, x1, y1):
        top.shapes(m1).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    ox1 = -bb1_0.left
    oy1 = -bb1_0.bottom
    top.insert(pya.CellInstArray(
        c1_cid, pya.Trans(pya.Trans.R0, um(ox1), um(oy1))))
    q1 = {n: (ox1 + x, oy1 + y) for n, (x, y) in p1.items()}
    b1 = ly.cell(c1_cid).bbox().transformed(
        pya.Trans(pya.Trans.R0, um(ox1), um(oy1))).to_dtype(ly.dbu)

    ox2 = b1.right + GAP - bb2_0.left
    oy2 = q1["y"][1] - p2["a"][1]
    top.insert(pya.CellInstArray(
        c2_cid, pya.Trans(pya.Trans.R0, um(ox2), um(oy2))))
    q2 = {n: (ox2 + x, oy2 + y) for n, (x, y) in p2.items()}
    b2 = ly.cell(c2_cid).bbox().transformed(
        pya.Trans(pya.Trans.R0, um(ox2), um(oy2))).to_dtype(ly.dbu)
    assert abs(q1["y"][1] - q2["a"][1]) < 0.05, (q1["y"], q2["a"])

    # Mid M1 gap stub (Y-aligned)
    ya = q1["y"][1]
    m1b(q1["y"][0], ya - 0.20, q2["a"][0], ya + 0.20)

    # vcv/gnd M1 stubs between stages (may need jog)
    for net_a, net_b in (
            (q1.get("vcv", q1.get("vdg")), q2.get("vcv", q2.get("vdg"))),
            (q1["gnd"], q2["gnd"])):
        xa, ya_ = net_a
        xb, yb_ = net_b
        ym = 0.5 * (ya_ + yb_)
        m1b(min(xa, xb) - 0.20, ym - 0.20, max(xa, xb) + 0.20, ym + 0.20)
        m1b(xa - 0.20, min(ya_, ym) - 0.20, xa + 0.20, max(ya_, ym) + 0.20)
        m1b(xb - 0.20, min(yb_, ym) - 0.20, xb + 0.20, max(yb_, ym) + 0.20)

    bb = top.bbox().to_dtype(ly.dbu)
    PF.connect_and_pin_on_face(
        top, m1, m1pin, m1txt, "a", "W", q1["a"][0], q1["a"][1], bb=bb)
    bb = top.bbox().to_dtype(ly.dbu)
    PF.connect_and_pin_on_face(
        top, m1, m1pin, m1txt, "y", "E", q2["y"][0], q2["y"][1], bb=bb)
    bb = top.bbox().to_dtype(ly.dbu)
    v = q1.get("vcv", q1.get("vdg"))
    PF.connect_and_pin_on_face(
        top, m1, m1pin, m1txt, "vdg", "N", v[0], v[1], bb=bb)
    bb = top.bbox().to_dtype(ly.dbu)
    PF.connect_and_pin_on_face(
        top, m1, m1pin, m1txt, "gnd", "S", q1["gnd"][0], q1["gnd"][1], bb=bb)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    gds = os.path.join(OUT, f"{cell}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)

    sp1 = open(os.path.join(OUT, f"{c1}.spice")).read().strip()
    sp2 = open(os.path.join(OUT, f"{c2}.spice")).read().strip()
    # Parent uses vdg; leaf inv ports say vcv — positional OK
    open(os.path.join(OUT, f"{cell}.spice"), "w").write(
        f"* P2.7.4b {cell} = {c1} → {c2} [SCH]\n"
        f"{sp1}\n{sp2}\n"
        f".subckt {cell} a y vdg gnd\n"
        f"X1 a mid vdg gnd {c1}\n"
        f"X2 mid y vdg gnd {c2}\n"
        f".ends\n"
    )
    open(os.path.join(OUT, f"summary_build_{cell}.txt"), "w").write(
        f"band={args.band} gap={GAP} area_mm2={area:.5f}\n")
    print(f"WROTE {gds} area={area:.5f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
