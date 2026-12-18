#!/usr/bin/env python3
"""P3.8l — Cont..M3 flood of joined rx_lna with transistor channels cut.

Activ under Poly is removed so a gate does not merge source and drain.
Each top port must flood only itself. Cont..M3 merges are not waived.
"""
from __future__ import annotations

import os
import sys

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

LAYERS = {
    "Activ": (1, 0),
    "Poly": (5, 0),
    "Cont": (6, 0),
    "M1": (8, 0),
    "Via1": (19, 0),
    "M2": (10, 0),
    "Via2": (29, 0),
    "M3": (30, 0),
}
STACK = ["Activ", "Poly", "Cont", "M1", "Via1", "M2", "Via2", "M3"]
METALS = {"Activ", "Poly", "M1", "M2", "M3"}


def load_pins(path: str) -> dict[str, tuple[float, float]]:
    out = {}
    with open(path) as fh:
        for line in fh:
            n, xs, ys = line.split()
            out[n] = (float(xs), float(ys))
    return out


def region(ly, top, name: str) -> pya.Region:
    layer, dt = LAYERS[name]
    return pya.Region(top.begin_shapes_rec(ly.layer(layer, dt)))


def seed_box(dbu, x, y, r=0.6) -> pya.Region:
    return pya.Region(pya.Box(pya.DBox(x - r, y - r, x + r, y + r).to_itype(dbu)))


def flood(ly, top, pins: dict) -> dict[str, list[str]]:
    dbu = ly.dbu
    regs = {n: region(ly, top, n) for n in STACK}
    # Cut the MOS channel: Activ under the gate is not a short.
    regs["Activ"] = regs["Activ"] - regs["Poly"]
    results = {}
    for pname, (px, py) in pins.items():
        cur = {n: pya.Region() for n in STACK}
        seed = seed_box(dbu, px, py)
        for n in METALS:
            cur[n] = regs[n].interacting(seed)
        for _ in range(400):
            changed = False
            cont = regs["Cont"].interacting(cur["Activ"] + cur["Poly"] + cur["M1"])
            if cont.area() != cur["Cont"].area():
                cur["Cont"] = cont
                changed = True
            a = regs["Activ"].interacting(cur["Activ"] + cont)
            p = regs["Poly"].interacting(cur["Poly"] + cont)
            m1 = regs["M1"].interacting(cur["M1"] + cont)
            v1 = regs["Via1"].interacting(cur["M1"] + cur["M2"] + m1)
            if v1.area() != cur["Via1"].area():
                cur["Via1"] = v1
                changed = True
            m1 = regs["M1"].interacting(m1 + v1)
            m2 = regs["M2"].interacting(cur["M2"] + v1)
            v2 = regs["Via2"].interacting(m2 + cur["M3"])
            if v2.area() != cur["Via2"].area():
                cur["Via2"] = v2
                changed = True
            m2 = regs["M2"].interacting(m2 + v2)
            m3 = regs["M3"].interacting(cur["M3"] + v2)
            for key, val in (
                ("Activ", a), ("Poly", p), ("M1", m1), ("M2", m2), ("M3", m3),
            ):
                if val.area() != cur[key].area():
                    cur[key] = val
                    changed = True
            if not changed:
                break
        hit = []
        for qn, (qx, qy) in pins.items():
            s = seed_box(dbu, qx, qy)
            if any(cur[n].interacting(s).area() > 0 for n in METALS):
                hit.append(qn)
        results[pname] = sorted(hit)
    return results


def main() -> int:
    gds = os.path.join(OUT, "rx_lna.gds")
    pins = load_pins(os.path.join(OUT, "rx_lna_pins.txt"))
    ly = pya.Layout()
    ly.read(gds)
    top = ly.cell("rx_lna")
    got = flood(ly, top, pins)
    bad = False
    print("Cont..M3 flood, Activ cut under Poly [TOOL]")
    for name in sorted(pins):
        hit = got[name]
        ok = hit == [name]
        bad = bad or not ok
        print(f"  {name}: {hit} {'PASS' if ok else 'FAIL'}")
    print("ISOLATED" if not bad else "MERGED")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
