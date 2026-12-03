#!/usr/bin/env python3
"""Finger checks for P2.7.4 VR_LO [TOOL]."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/pycell4klayout-api/source/python",
]
import pya  # noqa: E402

EXPECT = {
    "mp": 40, "m1": 80, "m2": 80, "m3": 25, "m4": 25,
    "mn_bp": 4, "mp_bp": 4, "mb": 2, "mt": 2, "mpib": 4,
}


def poly_gate_count(cell) -> int:
    poly = cell.layout().layer(5, 0)
    dbu = cell.layout().dbu
    xs = set()
    for s in cell.shapes(poly).each():
        if not s.is_box():
            continue
        b = s.bbox().to_dtype(dbu)
        if b.height() < 0.08:
            continue
        xs.add(round(0.5 * (b.left + b.right), 3))
    return len(xs)


def load(name):
    gds = os.path.join(OUT, f"{name}.gds")
    if not os.path.exists(gds):
        return None
    ly = pya.Layout()
    ly.read(gds)
    return ly


def mos_fingers(ly, kind):
    found = []
    pred = (lambda n: kind in n.lower())
    def walk(cell):
        for inst in cell.each_inst():
            child = ly.cell(inst.cell_index)
            if pred(child.name):
                found.append(child)
            walk(child)
    walk(ly.top_cell())
    return [poly_gate_count(c) for c in found if poly_gate_count(c) > 0]


def main():
    ly = load("vr_lo")
    lines = ["# Finger check — P2.7.4 VR_LO [TOOL]\n\n",
             "| device class | observed ngs | expect | PASS |\n|---|---|---|---|\n"]
    ok_all = True
    if ly is None:
        lines.append("| vr_lo | missing gds | — | NO |\n")
        ok_all = False
    else:
        n_ngs = sorted(mos_fingers(ly, "nmos"))
        p_ngs = sorted(mos_fingers(ly, "pmos"))
        ok_n = any(x == 80 for x in n_ngs) and n_ngs.count(2) >= 2
        ok_p = 40 in p_ngs and 25 in p_ngs and 4 in p_ngs
        ok_all = ok_n and ok_p
        lines.append(f"| nmos | {n_ngs} | pair ng=80 + mb/mt ng=2 + TG ng=4 | "
                     f"{'yes' if ok_n else 'NO'} |\n")
        lines.append(f"| pmos | {p_ngs} | pass ng=40 + mir ng=25 + TG ng=4 | "
                     f"{'yes' if ok_p else 'NO'} |\n")
        print("nmos", n_ngs, "PASS" if ok_n else "FAIL")
        print("pmos", p_ngs, "PASS" if ok_p else "FAIL")
    lines.append(f"\nAll match: {'yes' if ok_all else 'NO'}\n")
    path = os.path.join(OUT, "summary_finger_check.txt")
    open(path, "w").writelines(lines)
    print(f"Wrote {path}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())