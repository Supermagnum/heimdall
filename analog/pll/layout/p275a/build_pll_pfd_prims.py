#!/usr/bin/env python3
"""PFD gate leaves: inv 0.5/1, 1/2, 2/4, NAND2, NOR2, TG.

Each leaf is flat MOS, M2 face pins, p+ ring on gnd. Spice matches
analog/pll/sch/pfd_netlist.py. Prove with run_prove_leaf.py.

    python3 build_pll_pfd_prims.py pll_pfd_inv05
    python3 build_pll_pfd_prims.py all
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
from pfd_dig import Dig, row_ys, q  # noqa: E402

X_A = 8.0
Y_N = 16.0
PITCH = 6.0

PRIM = (
    "pll_pfd_inv05",
    "pll_pfd_inv12",
    "pll_pfd_inv24",
    "pll_pfd_nand2",
    "pll_pfd_nor2",
    "pll_pfd_tg",
)


def _expect(devs):
    got = {}
    for nm, h in devs.items():
        got[nm] = (h["kind"], h["nd"], h["ngate"], h["ns"], round(h["w"], 3))
    return got


def _check(cell, dig):
    _ports, devs, _title = nl.LEAVES[cell]
    exp = {
        nm: (kind, d, g, s, round(w, 3))
        for nm, kind, d, g, s, _b, w, _l in devs
    }
    got = _expect(dig.dev)
    if got != exp:
        raise RuntimeError(f"{cell} placed != netlist\n  {got}\n  {exp}")


def _tie_gates(d, na, pa, net):
    hn, hp = d.dev[na], d.dev[pa]
    if abs(hn["gx"] - hp["gx"]) > 0.05:
        raise RuntimeError(f"{net} gate X {hn['gx']} vs {hp['gx']}")
    d.m2v(net, hn["gx"], hn["gy"], hp["gy"])


def _inv(cell, wn, wp):
    d = Dig()
    d.start(cell, ["a", "y", "vdd", "gnd"])
    y_n, y_p = row_ys(Y_N, wn, wp)
    d.mos("in", "nmos", wn, X_A, y_n, "y", "a", "gnd")
    d.mos("ip", "pmos", wp, X_A, y_p, "y", "a", "vdd")
    d.gate("in", "west")
    d.gate("ip", "west")
    _tie_gates(d, "in", "ip", "a")
    hn, hp = d.dev["in"], d.dev["ip"]
    if abs(hn["dx"] - hp["dx"]) > 0.05:
        raise RuntimeError("inv drain X split")
    d.m2v("y", hn["dx"], hn["dy"], hp["dy"])
    d.via_sd("in", "D")
    d.via_sd("ip", "D")
    y_m = q(0.5 * (hn["dy"] + hp["dy"]))
    d.exit("a", hn["gx"], hn["gy"], "W")
    d.exit("y", hn["dx"], y_m, "E")
    d.rails()
    d.seal(d._tap_x, hn["sx"])
    _check(cell, d)
    return d


def _nand():
    cell = "pll_pfd_nand2"
    d = Dig()
    d.start(cell, ["a", "b", "y", "vdd", "gnd"])
    y_n, y_p = row_ys(Y_N, 1.0, 1.0)
    xb = X_A + PITCH
    # Series NMOS: na drain y, source mid; nb drain mid, source gnd.
    d.mos("nna", "nmos", 1.0, X_A, y_n, "y", "a", "x_nm")
    d.mos("nnb", "nmos", 1.0, xb, y_n, "x_nm", "b", "gnd")
    d.mos("npa", "pmos", 1.0, X_A, y_p, "y", "a", "vdd")
    d.mos("npb", "pmos", 1.0, xb, y_p, "y", "b", "vdd")
    d.gate("nna", "west")
    d.gate("npa", "west")
    d.gate("nnb", "east")
    d.gate("npb", "east")
    _tie_gates(d, "nna", "npa", "a")
    _tie_gates(d, "nnb", "npb", "b")
    na, nb = d.dev["nna"], d.dev["nnb"]
    pa, pb = d.dev["npa"], d.dev["npb"]
    chan = q(0.5 * (na["ar"] + nb["al"]))
    # y: column A drain strap, both PMOS drains. Stays above nb's drain.
    d.m2v("y", na["dx"], na["dy"], pa["dy"])
    d.m2h("y", pa["dx"], pb["dx"], pa["dy"])
    for nm in ("nna", "npa", "npb"):
        d.via_sd(nm, "D")
    # mid: na source (below) up the channel only as far as nb's drain.
    d.m2h("x_nm", na["sx"], chan, na["sy"])
    d.m2v("x_nm", chan, na["sy"], nb["dy"])
    d.m2h("x_nm", chan, nb["dx"], nb["dy"])
    d.via_sd("nna", "S")
    d.via_sd("nnb", "D")
    d.exit("a", na["gx"], na["gy"], "W")
    d.exit("b", nb["gx"], nb["gy"], "E")
    d.exit("y", chan, pa["dy"], "N")
    d.rails()
    d.seal(d._tap_x, nb["sx"])
    _check(cell, d)
    return d


def _nor():
    cell = "pll_pfd_nor2"
    d = Dig()
    d.start(cell, ["a", "b", "y", "vdd", "gnd"])
    y_n, y_p = row_ys(Y_N, 0.5, 2.0)
    xb = X_A + PITCH
    d.mos("nna", "nmos", 0.5, X_A, y_n, "y", "a", "gnd")
    d.mos("nnb", "nmos", 0.5, xb, y_n, "y", "b", "gnd")
    # Series PMOS: pa drain mid source vdd; pb drain y source mid.
    d.mos("npa", "pmos", 2.0, X_A, y_p, "x_nm", "a", "vdd")
    d.mos("npb", "pmos", 2.0, xb, y_p, "y", "b", "x_nm")
    d.gate("nna", "west")
    d.gate("npa", "west")
    d.gate("nnb", "east")
    d.gate("npb", "east")
    _tie_gates(d, "nna", "npa", "a")
    _tie_gates(d, "nnb", "npb", "b")
    na, nb = d.dev["nna"], d.dev["nnb"]
    pa, pb = d.dev["npa"], d.dev["npb"]
    chan = q(0.5 * (na["ar"] + nb["al"]))
    # y on the NMOS drains and column B up to pb. Pin leaves south in
    # the channel, clear of the gnd source vias.
    d.m2h("y", na["dx"], nb["dx"], na["dy"])
    d.m2v("y", nb["dx"], nb["dy"], pb["dy"])
    for nm in ("nna", "nnb", "npb"):
        d.via_sd(nm, "D")
    # mid stays west of column A (slot beside the gate) and above the
    # PMOS, so it never shares an X with the y strap.
    slot = q(pa["gx"] + 1.20)
    top = q(pb["sy"] + 1.8)
    d.m2h("x_nm", pa["dx"], slot, pa["dy"])
    d.m2v("x_nm", slot, pa["dy"], top)
    d.m2h("x_nm", slot, pb["sx"], top)
    d.m2v("x_nm", pb["sx"], top, pb["sy"])
    d.via_sd("npa", "D")
    d.via_sd("npb", "S")
    d.exit("a", na["gx"], na["gy"], "W")
    d.exit("b", nb["gx"], nb["gy"], "E")
    d.exit("y", chan, na["dy"], "S")
    d.rails()
    # gnd pin on column A source; y is on the channel.
    d.seal(d._tap_x, na["sx"])
    _check(cell, d)
    return d


def _tg():
    cell = "pll_pfd_tg"
    d = Dig()
    d.start(cell, ["a", "b", "cn", "cp", "vdd", "gnd"])
    y_n, y_p = row_ys(Y_N, 1.0, 2.0)
    d.mos("tn", "nmos", 1.0, X_A, y_n, "a", "cn", "b")
    d.mos("tp", "pmos", 2.0, X_A, y_p, "a", "cp", "b")
    d.gate("tn", "west")
    d.gate("tp", "east")
    hn, hp = d.dev["tn"], d.dev["tp"]
    if abs(hn["dx"] - hp["dx"]) > 0.05:
        raise RuntimeError("tg drain X split")
    d.m2v("a", hn["dx"], hn["dy"], hp["dy"])
    d.via_sd("tn", "D")
    d.via_sd("tp", "D")
    # a leaves north in the slot between the west gate and the drain.
    slot = q(hn["gx"] + 1.20)
    y_a = q(0.5 * (hn["dy"] + hp["dy"]))
    d.m2h("a", hn["dx"], slot, y_a)
    # b (both sources) uses the gap between the source via and the
    # east gate, so it does not cross cn or cp.
    chan = q(0.5 * (hn["sx"] + hp["gx"]))
    top = q(hp["sy"] + 1.8)
    d.m2h("b", hn["sx"], chan, hn["sy"])
    d.m2v("b", chan, hn["sy"], top)
    d.m2h("b", chan, hp["sx"], top)
    d.m2v("b", hp["sx"], top, hp["sy"])
    d.via_sd("tn", "S")
    d.via_sd("tp", "S")
    d.exit("cn", hn["gx"], hn["gy"], "W")
    d.exit("cp", hp["gx"], hp["gy"], "E")
    d.exit("a", slot, y_a, "N")
    d.exit("b", chan, hn["sy"], "S")
    d.rails()
    # No device source is a supply. Park gnd on the west end of the rail,
    # clear of the south b pin (pins must be 1.2 um apart).
    gnd_x = q(d._gnd_span[0] + 1.2)
    d.seal(d._tap_x, gnd_x)
    _check(cell, d)
    return d


BUILD = {
    "pll_pfd_inv05": lambda: _inv("pll_pfd_inv05", 0.5, 1.0),
    "pll_pfd_inv12": lambda: _inv("pll_pfd_inv12", 1.0, 2.0),
    "pll_pfd_inv24": lambda: _inv("pll_pfd_inv24", 2.0, 4.0),
    "pll_pfd_nand2": _nand,
    "pll_pfd_nor2": _nor,
    "pll_pfd_tg": _tg,
}


def build_one(cell):
    os.makedirs(OUT, exist_ok=True)
    d = BUILD[cell]()
    ports, devs, _title = nl.LEAVES[cell]
    open(os.path.join(OUT, f"{cell}.spice"), "w").write(
        nl.spice_text(cell, ports, devs))
    gds, area, bb = d.write_cell(cell, d._c.cell_index())
    open(os.path.join(OUT, f"summary_build_{cell}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.6f}\nbbox={bb}\nfaces={d.faces}\n"
        f"mos={len(devs)}\n")
    open(os.path.join(HERE, f"build_log_{cell}.txt"), "w").write(
        "\n".join(d.log) + "\n")
    print(f"AREA {cell} {area:.6f} mm2 faces={d.faces}", flush=True)
    return d, area


def main():
    nl.check()
    arg = sys.argv[1] if len(sys.argv) > 1 else "pll_pfd_inv05"
    cells = list(PRIM) if arg == "all" else [arg]
    for cell in cells:
        if cell not in BUILD:
            raise SystemExit(f"unknown {cell}; choose from {PRIM} or all")
    rc = 0
    for cell in cells:
        _d, _area = build_one(cell)
        if os.environ.get("SKIP_PROVE"):
            print("SKIP_PROVE", cell, flush=True)
            continue
        n = len(nl.LEAVES[cell][1])
        expect = ",".join(["1"] * n)
        r = subprocess.call(
            [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
             "--cell", cell, "--expect-ng", expect])
        rc = rc or r
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
