#!/usr/bin/env python3
"""pll_window — one step4 mono() delay cell [compact leaf].

Input buffer, pll_pfd-style DFF (D tied high), ramp NMOS, 4 µA PMOS
charger, 4.7 µm cmim (~33 fF), threshold inverters, self-reset.
Ports: inp strobe pbias vdd gnd.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCH = os.path.abspath(os.path.join(HERE, "..", "..", "sch"))
sys.path.insert(0, HERE)
sys.path.insert(0, SCH)
import pfd_netlist as nl  # noqa: E402
from pll_rows import Rows, expect_ng, write_spice  # noqa: E402

CELL = "pll_window"
PORTS = ["inp", "strobe", "pbias", "vdd", "gnd"]
# 4.7 µm side at 1.5 fF/µm².
RAMP_FF = 4.7 * 4.7 * 1.5


def _ng(devs):
    out = []
    for name, kind, d, g, s, b, w, l in devs:
        out.append((name, kind, d, g, s, b, float(w), float(l), 1))
    return out


def devices():
    mos = []
    mos += _ng(nl.inv_devs("b1", "inp", "i1", 1.0, 2.0))
    mos += _ng(nl.inv_devs("b2", "i1", "ib", 2.0, 4.0))
    mos += _ng(nl.dff_devs("f", "ib", "rs", "q"))
    mos += _ng(nl.inv_devs("qi", "q", "qb", 1.0, 2.0))
    mos.append(("rsn", "nmos", "rp", "qb", "gnd", "gnd", 1.0, 0.13, 1))
    # pm(4): w=8 µm, l=2 µm, ng=4. Finger width 2 µm.
    mos.append(("ch", "pmos", "rp", "pbias", "vdd", "vdd", 8.0, 2.0, 4))
    mos += _ng(nl.inv_devs("c1", "rp", "c1n", 0.5, 1.0))
    mos += _ng(nl.inv_devs("c2", "c1n", "strobe", 1.0, 2.0))
    mos += _ng(nl.inv_devs("d1", "strobe", "d1n"))
    mos += _ng(nl.inv_devs("d2", "d1n", "rs"))
    return mos


def main():
    mos = devices()
    b = Rows()
    cid = b.build(
        CELL, mos, PORTS, ring=True,
        cmims=[("cr", "rp", "gnd", RAMP_FF)],
    )
    write_spice(CELL, PORTS, b.spice_lines)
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
