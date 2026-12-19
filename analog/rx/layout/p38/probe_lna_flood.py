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
    "Via3": (49, 0),
    "M4": (50, 0),
    "Via4": (66, 0),
    "M5": (67, 0),
    "TopVia1": (125, 0),
    "TM1": (126, 0),
    "TopVia2": (133, 0),
    "TM2": (134, 0),
}
STACK = [
    "Activ", "Poly", "Cont", "M1", "Via1", "M2", "Via2", "M3",
    "Via3", "M4", "Via4", "M5", "TopVia1", "TM1", "TopVia2", "TM2",
]
METALS = {"Activ", "Poly", "M1", "M2", "M3", "M4", "M5", "TM1", "TM2"}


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
        # Face pins are M2. A seed box on every metal also hits a strap
        # that only crosses above the pin [P3.8m].
        cur["M2"] = regs["M2"].interacting(seed)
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
            v3 = regs["Via3"].interacting(m3 + cur["M4"])
            m4 = regs["M4"].interacting(cur["M4"] + v3)
            v4 = regs["Via4"].interacting(m4 + cur["M5"])
            m5 = regs["M5"].interacting(cur["M5"] + v4)
            tv1 = regs["TopVia1"].interacting(m5 + cur["TM1"])
            tm1 = regs["TM1"].interacting(cur["TM1"] + tv1)
            tv2 = regs["TopVia2"].interacting(tm1 + cur["TM2"])
            tm2 = regs["TM2"].interacting(cur["TM2"] + tv2)
            # Vias conduct both ways. Stopping at the upper metal left an
            # M4 short invisible to the pin-M2 hit test [P3.8n].
            m5 = regs["M5"].interacting(m5 + tv1)
            m4 = regs["M4"].interacting(m4 + regs["Via4"].interacting(m4 + m5))
            m3 = regs["M3"].interacting(m3 + regs["Via3"].interacting(m3 + m4))
            m2 = regs["M2"].interacting(m2 + regs["Via2"].interacting(m2 + m3))
            m1 = regs["M1"].interacting(m1 + regs["Via1"].interacting(m1 + m2))
            for key, val in (
                ("Activ", a), ("Poly", p), ("M1", m1), ("M2", m2), ("M3", m3),
                ("Via3", v3), ("M4", m4), ("Via4", v4), ("M5", m5),
                ("TopVia1", tv1), ("TM1", tm1), ("TopVia2", tv2), ("TM2", tm2),
            ):
                if val.area() != cur[key].area():
                    cur[key] = val
                    changed = True
            if not changed:
                break
        hit = []
        for qn, (qx, qy) in pins.items():
            s = seed_box(dbu, qx, qy)
            if cur["M2"].interacting(s).area() > 0:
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
    print("Cont..TM2 flood, Activ cut under Poly [TOOL]")
    for name in sorted(pins):
        hit = got[name]
        ok = hit == [name]
        bad = bad or not ok
        print(f"  {name}: {hit} {'PASS' if ok else 'FAIL'}")
    print("ISOLATED" if not bad else "MERGED")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
