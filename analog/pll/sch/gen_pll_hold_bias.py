#!/usr/bin/env python3
"""xschem for pll_hold and pll_bias from the layout LVS spice."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAY_OUT = os.path.abspath(os.path.join(HERE, "..", "layout", "p275a", "out"))
sys.path.insert(0, HERE)
from gen_pll_cp_leaves import write_leaf  # noqa: E402
from xsch_lib import Sch  # noqa: E402


def parse(path):
    ports, mos, resistors = [], [], []
    for ln in open(path):
        s = ln.strip()
        if s.startswith(".subckt"):
            ports = s.split()[2:]
        elif s.startswith("M"):
            p = s.split()
            kind = "nmos" if "nmos" in p[5] else "pmos"
            kv = dict(x.split("=", 1) for x in p[6:] if "=" in x)
            mos.append((
                p[0][1:], kind, p[1], p[2], p[3], p[4],
                float(kv["w"].replace("u", "")),
                float(kv["l"].replace("u", "")),
                int(kv["ng"]),
            ))
        elif s.startswith("R"):
            p = s.split()
            kv = dict(x.split("=", 1) for x in p[5:] if "=" in x)
            resistors.append((
                p[0][1:], p[1], p[2],
                float(kv["w"].replace("u", "")),
                float(kv["l"].replace("u", "")),
            ))
    return ports, mos, resistors


def write_block(name, title):
    ports, mos, resistors = parse(os.path.join(LAY_OUT, f"{name}.spice"))
    write_leaf(name, ports, mos, title)
    if not resistors:
        print(f"wrote {name} ({len(mos)} MOS)")
        return
    sch = Sch(name, os.path.join(HERE, f"{name}.sch"))
    extra = []
    for nm, a, b, w_um, l_um in resistors:
        sch.rhigh(nm, a, b, "gnd", w=f"{w_um:g}u", l=f"{l_um:.3f}u", bends=0)
        extra.append(
            f"R{nm} {a} {b} gnd rhigh w={w_um:g}u l={l_um:.3f}u ps=0u b=0 m=1\n")
    with open(os.path.join(HERE, f"{name}.sch"), "a") as fh:
        fh.writelines(sch.lines[1:])
    path = os.path.join(HERE, "netlists", f"{name}.spice")
    body = open(path).read().replace(".ends\n", "".join(extra) + ".ends\n")
    open(path, "w").write(body)
    print(f"wrote {name} ({len(mos)} MOS, {len(resistors)} R)")


def main():
    write_block("pll_hold", "P2.7.5 hold switch (step4)")
    write_block("pll_bias", "P2.7.5 bias generator + I_cp DAC (step4)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
