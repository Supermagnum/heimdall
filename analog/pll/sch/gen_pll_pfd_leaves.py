#!/usr/bin/env python3
"""P2.7.5a xschem leaves for the phase-frequency detector [SCH].

Device sizes and nets match analog/pll/step2/run_step2.py pfd().
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "vco", "sch")))
import pfd_netlist as nl  # noqa: E402
from xsch_lib import Sch, write_sym  # noqa: E402

OUT_NL = os.path.join(HERE, "netlists")
OUT = os.path.join(HERE, "out")


def main():
    os.makedirs(OUT_NL, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    nl.check()
    lines = ["# P2.7.5a pll_pfd xschem leaves\n\n"]
    for name, (ports, devs, title) in nl.LEAVES.items():
        sch = Sch(name, os.path.join(HERE, f"{name}.sch"))
        for p in ports:
            sch.iopin(p)
        sch.title(title.replace("(", "").replace(")", ""))
        for nm, kind, d, g, s, b, w, l in devs:
            ww, ll = f"{w:g}u", f"{l:g}u"
            if kind == "nmos":
                sch.nmos(nm, d, g, s, b, ww, ll, 1)
            else:
                sch.pmos(nm, d, g, s, b, ww, ll, 1)
        sch.write()
        write_sym(os.path.join(HERE, f"{name}.sym"), name, ports)
        open(os.path.join(OUT_NL, f"{name}.spice"), "w").write(
            nl.spice_text(name, ports, devs))
        lines.append(f"- `{name}`: {len(devs)} MOS, {len(ports)} ports [SCH]\n")
        print(f"wrote {name} ({len(devs)} MOS)", flush=True)
    open(os.path.join(OUT, "summary_gen_pll_pfd_leaves.txt"), "w").write(
        "".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
