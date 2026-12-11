#!/usr/bin/env python3
"""pll_bias — step4 biasgen + I_cp DAC [compact leaf].

Rail-to-rail OTA (b=1) regulates vx = vref across Rb = 40 kOhm.
Start-up devices, nbias mirror, 2 µA tails into the OTA, and the
I_cp DAC (25+25+50+100 µA, PMOS switches). Always-on segment gate
is gnd. Ports: vref pbias nbias iout sw1 sw2 sw3 vdd gnd.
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
from gen_pll_cp_leaves import ota_devices  # noqa: E402
from pll_rows import Rows, expect_ng, write_spice  # noqa: E402

CELL = "pll_bias"
PORTS = ["vref", "pbias", "nbias", "iout", "sw1", "sw2", "sw3", "vdd", "gnd"]


def _pm(k):
    return (2.0 * k, 2.0, k)


def _nm(k):
    return (float(k), 2.0, k)


def devices():
    mos = []
    for name, kind, d, g, s, b, w, l, ng in ota_devices(1):
        mos.append((name, kind, d, g, s, b, w, l, ng))
    # OTA input is vx, reference is vref, output is pbias.
    # Rename the OTA ports onto the bias nets.
    ren = {"inp": "vx", "inn": "vref", "out": "pbias"}
    mapped = []
    for name, kind, d, g, s, b, w, l, ng in mos:
        mapped.append((
            name, kind,
            ren.get(d, d), ren.get(g, g), ren.get(s, s), b, w, l, ng,
        ))
    w, l, ng = _pm(10)
    mapped += [
        ("mb0", "pmos", "vx", "pbias", "vdd", "vdd", w, l, ng),
        ("mnf", "pmos", "nbias", "pbias", "vdd", "vdd", w, l, ng),
    ]
    w, l, ng = _nm(10)
    mapped.append(("mnd", "nmos", "nbias", "nbias", "gnd", "gnd", w, l, ng))
    # pmos_maxL is 10 µm. The 20 µm start-up pull-up is two series 10 µm
    # devices, gates on gnd (same weak device, pcell limit).
    mapped += [
        ("msu1a", "pmos", "xsun", "gnd", "xsuna", "vdd", 0.15, 10.0, 1),
        ("msu1b", "pmos", "xsuna", "gnd", "vdd", "vdd", 0.15, 10.0, 1),
        ("msu2", "nmos", "xsun", "nbias", "gnd", "gnd", 4.0, 1.0, 1),
        ("msu3", "nmos", "pbias", "xsun", "gnd", "gnd", 1.0, 0.5, 1),
    ]
    w, l, ng = _pm(2)
    mapped.append(("mtbn", "pmos", "ibn", "pbias", "vdd", "vdd", w, l, ng))
    w, l, ng = _nm(2)
    mapped.append(("mtbp", "nmos", "ibp", "nbias", "gnd", "gnd", w, l, ng))
    for j, (m, sw) in enumerate(((1, None), (1, "sw1"), (2, "sw2"), (4, "sw3"))):
        w, l, ng = _pm(25 * m)
        mapped.append((
            f"mdac{j}", "pmos", f"xd{j}", "pbias", "vdd", "vdd", w, l, ng))
        gate = "gnd" if sw is None else sw
        mapped.append((
            f"msw{j}", "pmos", "iout", gate, f"xd{j}", "vdd",
            float(2 * m), 0.13, 1))
    return mapped


RES = [("rb", "vx", "gnd", 40e3, 0.5)]


def main():
    mos = devices()
    b = Rows()
    cid = b.build(CELL, mos, PORTS, RES, ring=True)
    path = write_spice(CELL, PORTS, b.spice_lines)
    # Straight w=0.5 rhigh extracts 0.67 µm shorter than CbResCalc [TOOL].
    txt = open(path).read().replace("l=14.786u", "l=14.04u")
    open(path, "w").write(txt)
    gds, area, bb = b.write_cell(CELL, cid)
    ng = expect_ng(mos)
    text = (
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"mos={len(mos)} fingers={len(ng)}\n"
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
