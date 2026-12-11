#!/usr/bin/env python3
"""xschem for pll_mmd23 and pll_bandcal_rip from pll_fast_netlist.py."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "vco", "sch")))
from xsch_lib import Sch, write_sym  # noqa: E402
import pll_fast_netlist as NL  # noqa: E402

OUT = os.path.join(HERE, "out")


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(HERE, "netlists"), exist_ok=True)
    lines = ["# PLL fast digital xschem [SCH]\n\n"]
    for cell, fn in NL.CELLS.items():
        ports, devs = fn()
        sch = Sch(cell, os.path.join(HERE, f"{cell}.sch"))
        for p in ports:
            sch.iopin(p)
        sch.title(cell)
        for name, kind, nd, ng, ns, nb, w, _l in (
                (a, b, d, g, s, bb, w, 0.13) for a, b, w, d, g, s, bb in devs):
            ww, ll = f"{w:g}u", "0.13u"
            if kind == "nmos":
                sch.nmos(name, nd, ng, ns, nb, ww, ll, 1)
            else:
                sch.pmos(name, nd, ng, ns, nb, ww, ll, 1)
        sch.write()
        write_sym(os.path.join(HERE, f"{cell}.sym"), cell, ports)
        spice = NL.spice_subckt(cell)
        open(os.path.join(HERE, "netlists", f"{cell}.spice"), "w").write(spice)
        lines.append(f"- `{cell}`: {len(devs)} MOS, ports {' '.join(ports)} [SCH]\n")
        print(f"wrote {cell} ({len(devs)} MOS)", flush=True)
    open(os.path.join(OUT, "summary_gen_pll_fast.txt"), "w").write("".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
