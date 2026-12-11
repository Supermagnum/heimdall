#!/usr/bin/env python3
"""pll_vtune_mon — D20 window comparators [compact leaf].

cmp_lo: PMOS pair, out high when vin is below vlo (~0.28 V).
cmp_hi: NMOS pair after matched 200 kΩ dividers, out high when vin
is above vhi (~0.78 V). Tails are ports (ideal sources in the sim).
Ports: vin vlo vhi vlo_out vhi_out tlo thi vdd gnd.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from pll_rows import Rows, expect_ng, write_spice  # noqa: E402

CELL = "pll_vtune_mon"
PORTS = ["vin", "vlo", "vhi", "vlo_out", "vhi_out", "tlo", "thi", "vdd", "gnd"]


def devices():
    m = []

    def add(name, kind, d, g, s, b, w, l, ng=1):
        m.append((name, kind, d, g, s, b, float(w), float(l), int(ng)))

    # Low comparator. Tail source is the port tlo.
    add("lo1", "pmos", "loa", "losoft", "tlo", "vdd", 8.0, 0.5, 2)
    add("lo2", "pmos", "lob", "vin", "tlo", "vdd", 8.0, 0.5, 2)
    add("lon1", "nmos", "loa", "loa", "gnd", "gnd", 1.0, 2.0, 1)
    add("lon2", "nmos", "lob", "loa", "gnd", "gnd", 1.0, 2.0, 1)
    add("loip", "pmos", "lox", "lob", "vdd", "vdd", 0.5, 0.13, 1)
    add("loin", "nmos", "lox", "lob", "gnd", "gnd", 1.5, 0.13, 1)
    add("lobp", "pmos", "vlo_out", "lox", "vdd", "vdd", 1.0, 0.13, 1)
    add("lobn", "nmos", "vlo_out", "lox", "gnd", "gnd", 0.5, 0.13, 1)
    # High comparator after the dividers. Tail is the port thi.
    add("hi1", "nmos", "hia", "hivin", "thi", "gnd", 4.0, 0.5, 2)
    add("hi2", "nmos", "hib", "hithd", "thi", "gnd", 4.0, 0.5, 2)
    add("hip1", "pmos", "hia", "hia", "vdd", "vdd", 2.0, 2.0, 1)
    add("hip2", "pmos", "hib", "hia", "vdd", "vdd", 2.0, 2.0, 1)
    add("hiip", "pmos", "hix", "hib", "vdd", "vdd", 1.0, 0.13, 1)
    add("hiin", "nmos", "hix", "hib", "gnd", "gnd", 0.5, 0.13, 1)
    add("hibp", "pmos", "vhi_out", "hix", "vdd", "vdd", 1.0, 0.13, 1)
    add("hibn", "nmos", "vhi_out", "hix", "gnd", "gnd", 0.5, 0.13, 1)
    add("hifbp", "pmos", "hifb", "vhi_out", "vdd", "vdd", 1.0, 0.13, 1)
    add("hifbn", "nmos", "hifb", "vhi_out", "gnd", "gnd", 0.5, 0.13, 1)
    return m


# 80 kΩ and 200 kΩ are straight (L about 29 µm and 74 µm). 2 MΩ and
# 5 MΩ are folded so the leaf stays small.
RES = [
    ("los", "losoft", "vlo", 80e3, 0.5, 0),
    ("lof", "losoft", "vlo_out", 2e6, 0.5, 32),
    ("hiv1", "vin", "hivin", 200e3, 0.5, 0),
    ("hiv2", "hivin", "gnd", 200e3, 0.5, 0),
    ("hit1", "vhi", "hithd", 200e3, 0.5, 0),
    ("hit2", "hithd", "gnd", 200e3, 0.5, 0),
    ("hif", "hithd", "hifb", 5e6, 0.5, 48),
]


def main():
    mos = devices()
    b = Rows()
    cid = b.build(
        CELL, mos, PORTS, RES, ring=True,
        cmims=[("lox", "lox", "gnd", 20.0), ("hout", "vhi_out", "gnd", 20.0)],
    )
    # KLayout reads straight w=0.5 short of CbResCalc, and the folded
    # segment a few tenths off. Spice follows the extract.
    lines = []
    for line in b.spice_lines:
        line = (line.replace("l=29.412u", "l=28.19u")
                    .replace("l=73.529u", "l=70.66u")
                    .replace("l=21.583u", "l=21.945u")
                    .replace("l=36.809u", "l=36.61u"))
        lines.append(line)
    write_spice(CELL, PORTS, lines)
    gds, area, bb = b.write_cell(CELL, cid)
    ng = expect_ng(mos)
    text = (
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"mos={len(mos)}\nmethod=compact leaf, M2 faces, one p+ ring\n"
    )
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(text)
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    print(text, flush=True)
    if os.environ.get("SKIP_PROVE"):
        print("SKIP_PROVE", flush=True)
        return 0
    return subprocess.call([
        sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
        "--cell", CELL, "--expect-ng", ",".join(str(n) for n in ng),
    ])


if __name__ == "__main__":
    raise SystemExit(main())
