#!/usr/bin/env python3
"""pll_hold — V_tune hold switch [step4 hold_net, compact leaf].

Transmission gates on n1 and n2 to an internal vmid, an inverter on
hold, and a 2 x 1 kOhm divider that is on only while hold is high.
Ports: n1 n2 hold vdd gnd.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from pll_rows import Rows, expect_ng, write_spice  # noqa: E402

CELL = "pll_hold"
PORTS = ["n1", "n2", "hold", "vdd", "gnd"]
# step2 inv(1, 2) + tg(10, 20) + divider FETs. l=0.13, ng=1.
MOS = [
    ("hin", "nmos", "holdb", "hold", "gnd", "gnd", 1.0, 0.13, 1),
    ("hip", "pmos", "holdb", "hold", "vdd", "vdd", 2.0, 0.13, 1),
    # pmos_maxW is 10 µm per finger. w=20 uses ng=3 (odd, so S and D
    # are not on one X). Total width stays 20 µm.
    ("h1n", "nmos", "n1", "hold", "vmid", "gnd", 10.0, 0.13, 1),
    # 20/3 snaps to 19.98 on the device grid [PDK extract].
    ("h1p", "pmos", "n1", "holdb", "vmid", "vdd", 19.98, 0.13, 3),
    ("h2n", "nmos", "n2", "hold", "vmid", "gnd", 10.0, 0.13, 1),
    ("h2p", "pmos", "n2", "holdb", "vmid", "vdd", 19.98, 0.13, 3),
    ("mdt", "pmos", "xdt", "holdb", "vdd", "vdd", 10.0, 0.13, 1),
    ("mdb", "nmos", "xdb", "hold", "gnd", "gnd", 5.0, 0.13, 1),
]
# 1 kOhm is below the w=0.5 rhigh minimum length. w=6.8, L=5.0 is 1.000 kOhm.
RES = [
    ("rd1", "xdt", "vmid", 1000.0, 6.8),
    ("rd2", "vmid", "xdb", 1000.0, 6.8),
]


def main():
    b = Rows()
    cid = b.build(CELL, MOS, PORTS, RES, ring=True)
    write_spice(CELL, PORTS, b.spice_lines)
    gds, area, bb = b.write_cell(CELL, cid)
    ng = expect_ng(MOS)
    text = (
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"mos={len(MOS)} fingers={ng}\n"
        f"method=compact single leaf, one p+ ring, M2 face pins\n"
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
