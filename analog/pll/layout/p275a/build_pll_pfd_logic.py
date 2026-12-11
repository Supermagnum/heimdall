#!/usr/bin/env python3
"""Flat PFD logic leaves: buffer, reset chain, DFF.

Built from the same ng=1 MOS rules as the proven gate leaves. Internal
signal is M2. Supplies are M1 plus one Via12 each. Face pins on M2.

    python3 build_pll_pfd_logic.py pll_pfd_buf
    python3 build_pll_pfd_logic.py all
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
from pfd_dig import GAP_NP, Dig, q  # noqa: E402

# Column pitch. A west gate M1 pad ends 2.80 um left of the device
# origin; an east gate pad ends 3.60 um right. 0.50 um between those
# pads is above M1.e (0.22). Series pairs keep a 6 um channel so the
# mid strap (M2 0.56 wide) clears both S/D via pads.
NOR_P = 6.0
WEST_REACH = 2.80
EAST_SRC = 1.05
EAST_GATE = 3.60
COL_GAP = 0.50


class _Cur:
    def __init__(self):
        self.right = 0.0

    def inv(self):
        x = q(self.right + COL_GAP + WEST_REACH)
        self.right = q(x + EAST_SRC)
        return x

    def tg(self):
        x = q(self.right + COL_GAP + WEST_REACH)
        self.right = q(x + EAST_GATE)
        return x

    def pair(self):
        x = q(self.right + COL_GAP + WEST_REACH)
        x2 = q(x + NOR_P)
        self.right = q(x2 + EAST_GATE)
        return x, x2


def _check(cell, dig):
    _ports, devs, _title = nl.LEAVES[cell]
    exp = {
        nm: (kind, d, g, s, round(w, 3))
        for nm, kind, d, g, s, _b, w, _l in devs
    }
    got = {
        nm: (h["kind"], h["nd"], h["ngate"], h["ns"], round(h["w"], 3))
        for nm, h in dig.dev.items()
    }
    if got != exp:
        missing = set(exp) - set(got)
        extra = set(got) - set(exp)
        bad = [k for k in set(exp) & set(got) if exp[k] != got[k]]
        raise RuntimeError(
            f"{cell} mismatch missing={sorted(missing)} "
            f"extra={sorted(extra)} bad={bad[:6]}")


class Bus:
    """One horizontal M2 track. Taps drop onto it at their own X."""

    def __init__(self, dig, net, y):
        self.d = dig
        self.net = net
        self.y = q(y)
        self.xs = []

    def tap(self, x_via, y_via, x_drop):
        x_via, y_via, x_drop = q(x_via), q(y_via), q(x_drop)
        if abs(x_via - x_drop) > 0.05:
            self.d.m2h(self.net, x_via, x_drop, y_via)
        self.d.m2v(self.net, x_drop, y_via, self.y)
        self.d.via23(self.net, x_drop, self.y)
        self.xs.append(x_drop)

    def finish(self):
        if not self.xs:
            raise RuntimeError(f"{self.net} bus has no taps")
        # The run between taps is M3 so it can cross other M2 drops.
        self.d.m3h(self.net, min(self.xs), max(self.xs), self.y)
        self.d.cover.append((min(self.xs), self.y))
        self.d.cover.append((max(self.xs), self.y))
        return min(self.xs), max(self.xs)


def _yp(y_n, w_n):
    return q(y_n + w_n + GAP_NP)


def _tie_gates(d, nname, pname):
    hn, hp = d.dev[nname], d.dev[pname]
    net = hn["ngate"]
    if hp["ngate"] != net:
        raise RuntimeError(f"gate net {nname}/{pname}")
    if abs(hn["gx"] - hp["gx"]) > 0.05:
        raise RuntimeError(f"{net} gate X {hn['gx']} {hp['gx']}")
    d.m2v(net, hn["gx"], hn["gy"], hp["gy"])


def _tie_drains(d, nname, pname):
    hn, hp = d.dev[nname], d.dev[pname]
    net = hn["nd"]
    if hp["nd"] != net:
        raise RuntimeError(f"drain net {nname}/{pname}")
    if abs(hn["dx"] - hp["dx"]) > 0.05:
        raise RuntimeError(f"{net} drain X")
    d.m2v(net, hn["dx"], hn["dy"], hp["dy"])
    d.via_sd(nname, "D")
    d.via_sd(pname, "D")
    return q(0.5 * (hn["dy"] + hp["dy"]))


def place_inv(d, n, wn, wp, x, y_n, a, ynet):
    d.mos(f"{n}n", "nmos", wn, x, y_n, ynet, a, "gnd")
    d.mos(f"{n}p", "pmos", wp, x, _yp(y_n, wn), ynet, a, "vdd")
    d.gate(f"{n}n", "west")
    d.gate(f"{n}p", "west")
    _tie_gates(d, f"{n}n", f"{n}p")
    y_m = _tie_drains(d, f"{n}n", f"{n}p")
    return {"y": y_m, "n": f"{n}n", "p": f"{n}p"}


def place_tg(d, n, x, y_n, a, b, cn, cp):
    """Drain strap on `a`. Source net `b` tied beside the device, above
    the PMOS source, clear of both gates."""
    d.mos(f"{n}n", "nmos", 1.0, x, y_n, a, cn, b)
    d.mos(f"{n}p", "pmos", 2.0, x, _yp(y_n, 1.0), a, cp, b)
    d.gate(f"{n}n", "west")
    d.gate(f"{n}p", "east")
    hn, hp = d.dev[f"{n}n"], d.dev[f"{n}p"]
    y_m = _tie_drains(d, f"{n}n", f"{n}p")
    chan = q(0.5 * (hn["sx"] + hp["gx"]))
    top = q(hp["sy"] + 1.0)
    d.m2h(b, hn["sx"], chan, hn["sy"])
    d.m2v(b, chan, hn["sy"], top)
    d.m2h(b, chan, hp["sx"], top)
    d.m2v(b, hp["sx"], top, hp["sy"])
    d.via_sd(f"{n}n", "S")
    d.via_sd(f"{n}p", "S")
    return {
        "y": y_m, "n": f"{n}n", "p": f"{n}p",
        "chan": chan, "top": top, "slot": q(hn["gx"] + 1.20),
    }


def place_nand(d, n, x, y_n, a, b, ynet):
    """a west, b east. Series NMOS mid stays on the centre channel
    only up to the upper NMOS drain. Output metal is the PMOS drain Y."""
    xb = q(x + NOR_P)
    mid = f"x_{n}m"
    y_p = _yp(y_n, 1.0)
    d.mos(f"{n}na", "nmos", 1.0, x, y_n, ynet, a, mid)
    d.mos(f"{n}nb", "nmos", 1.0, xb, y_n, mid, b, "gnd")
    d.mos(f"{n}pa", "pmos", 1.0, x, y_p, ynet, a, "vdd")
    d.mos(f"{n}pb", "pmos", 1.0, xb, y_p, ynet, b, "vdd")
    d.gate(f"{n}na", "west")
    d.gate(f"{n}pa", "west")
    d.gate(f"{n}nb", "east")
    d.gate(f"{n}pb", "east")
    _tie_gates(d, f"{n}na", f"{n}pa")
    _tie_gates(d, f"{n}nb", f"{n}pb")
    na, nb = d.dev[f"{n}na"], d.dev[f"{n}nb"]
    pa, pb = d.dev[f"{n}pa"], d.dev[f"{n}pb"]
    chan = q(0.5 * (na["ar"] + nb["al"]))
    d.m2v(ynet, na["dx"], na["dy"], pa["dy"])
    d.m2h(ynet, pa["dx"], pb["dx"], pa["dy"])
    for nm in (f"{n}na", f"{n}pa", f"{n}pb"):
        d.via_sd(nm, "D")
    d.m2h(mid, na["sx"], chan, na["sy"])
    d.m2v(mid, chan, na["sy"], nb["dy"])
    d.m2h(mid, chan, nb["dx"], nb["dy"])
    d.via_sd(f"{n}na", "S")
    d.via_sd(f"{n}nb", "D")
    return {
        "y": pa["dy"], "na": f"{n}na", "nb": f"{n}nb",
        "pa": f"{n}pa", "pb": f"{n}pb",
        "chan": chan, "slot": q(na["gx"] + 1.20), "x": pb["dx"],
    }


def place_nor(d, n, x, y_n, a, b, ynet):
    """a west, b east. Series PMOS mid uses the west slot and a hop
    above the PMOS sources. Output strap is column B plus the NMOS drains."""
    xb = q(x + NOR_P)
    mid = f"x_{n}m"
    y_p = _yp(y_n, 0.5)
    d.mos(f"{n}na", "nmos", 0.5, x, y_n, ynet, a, "gnd")
    d.mos(f"{n}nb", "nmos", 0.5, xb, y_n, ynet, b, "gnd")
    d.mos(f"{n}pa", "pmos", 2.0, x, y_p, mid, a, "vdd")
    d.mos(f"{n}pb", "pmos", 2.0, xb, y_p, ynet, b, mid)
    d.gate(f"{n}na", "west")
    d.gate(f"{n}pa", "west")
    d.gate(f"{n}nb", "east")
    d.gate(f"{n}pb", "east")
    _tie_gates(d, f"{n}na", f"{n}pa")
    _tie_gates(d, f"{n}nb", f"{n}pb")
    na, nb = d.dev[f"{n}na"], d.dev[f"{n}nb"]
    pa, pb = d.dev[f"{n}pa"], d.dev[f"{n}pb"]
    chan = q(0.5 * (na["ar"] + nb["al"]))
    d.m2h(ynet, na["dx"], nb["dx"], na["dy"])
    d.m2v(ynet, nb["dx"], nb["dy"], pb["dy"])
    for nm in (f"{n}na", f"{n}nb", f"{n}pb"):
        d.via_sd(nm, "D")
    slot = q(pa["gx"] + 1.20)
    top = q(pb["sy"] + 1.0)
    d.m2h(mid, pa["dx"], slot, pa["dy"])
    d.m2v(mid, slot, pa["dy"], top)
    d.m2h(mid, slot, pb["sx"], top)
    d.m2v(mid, pb["sx"], top, pb["sy"])
    d.via_sd(f"{n}pa", "D")
    d.via_sd(f"{n}pb", "S")
    return {
        "y": na["dy"], "na": f"{n}na", "nb": f"{n}nb",
        "pa": f"{n}pa", "pb": f"{n}pb",
        "chan": chan, "top": top,
    }


def link_mid_to_gate(d, src_n, y_mid, dst_n, net):
    """Output strap of an inverter/TG to the next device's west gate.

    Stops on the gate X, so it does not run through that device's drain.
    """
    hs, hd = d.dev[src_n], d.dev[dst_n]
    if hs["nd"] != net or hd["ngate"] != net:
        raise RuntimeError(f"link {net}")
    d.m2h(net, hs["dx"], hd["gx"], y_mid)


def _emit(cell, dig):
    os.makedirs(OUT, exist_ok=True)
    ports, devs, _title = nl.LEAVES[cell]
    open(os.path.join(OUT, f"{cell}.spice"), "w").write(
        nl.spice_text(cell, ports, devs))
    gds, area, bb = dig.write_cell(cell, dig._c.cell_index())
    open(os.path.join(OUT, f"summary_build_{cell}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.6f}\nbbox={bb}\nfaces={dig.faces}\n"
        f"mos={len(devs)}\n")
    open(os.path.join(HERE, f"build_log_{cell}.txt"), "w").write(
        "\n".join(dig.log) + "\n")
    print(f"AREA {cell} {area:.6f} mm2", flush=True)
    return area


def build_buf(ring=True):
    cell = "pll_pfd_buf"
    d = Dig(ring=ring)
    d.start(cell, ["ref0", "div0", "ref", "div", "vdd", "gnd"])
    y_n = 20.0
    cur = _Cur()
    rb1 = place_inv(d, "rb1", 1.0, 2.0, cur.inv(), y_n, "ref0", "ref1")
    rb2 = place_inv(d, "rb2", 2.0, 4.0, cur.inv(), y_n, "ref1", "ref")
    db1 = place_inv(d, "db1", 1.0, 2.0, cur.inv(), y_n, "div0", "div1")
    db2 = place_inv(d, "db2", 2.0, 4.0, cur.inv(), y_n, "div1", "div")
    link_mid_to_gate(d, "rb1n", rb1["y"], "rb2n", "ref1")
    link_mid_to_gate(d, "db1n", db1["y"], "db2n", "div1")
    d.rails()
    # ref leaves north in the slot beside rb2's input gate.
    slot = q(d.dev["rb2n"]["gx"] + 1.20)
    d.m2h("ref", d.dev["rb2n"]["dx"], slot, rb2["y"])
    d.exit("ref0", d.dev["rb1n"]["gx"], d.dev["rb1n"]["gy"], "W")
    d.exit("ref", slot, rb2["y"], "N")
    d.exit("div0", d.dev["db1n"]["gx"], d.dev["db1n"]["gy"], "S")
    d.exit("div", d.dev["db2n"]["dx"], db2["y"], "E")
    _check(cell, d)
    d.seal(d._tap_x, d.dev["rb1n"]["sx"])
    return d


def build_rst(ring=True):
    cell = "pll_pfd_rst"
    d = Dig(ring=ring)
    d.start(cell, ["up", "dn", "porb", "rst", "vdd", "gnd"])
    y_n = 20.0
    cur = _Cur()
    xa, _xb = cur.pair()
    ra = place_nand(d, "ra", xa, y_n, "up", "dn", "x_r0")
    rd0 = place_inv(d, "rd0", 0.5, 1.0, cur.inv(), y_n, "x_r0", "x_r1")
    rd1 = place_inv(d, "rd1", 0.5, 1.0, cur.inv(), y_n, "x_r1", "x_r2")
    x2, _x2b = cur.pair()
    rd2 = place_nand(d, "rd2", x2, y_n, "x_r2", "porb", "rst")
    link_mid_to_gate(d, "rd0n", rd0["y"], "rd1n", "x_r1")
    link_mid_to_gate(d, "rd1n", rd1["y"], "rd2na", "x_r2")
    d.rails()
    # NAND output cannot cross its own east gate in the gap. Drop in
    # the west slot (parallel to the up gate) onto a track under the rail.
    tr = q(d._y_gnd - 1.6)
    bus = Bus(d, "x_r0", tr)
    bus.tap(d.dev["rana"]["dx"], d.dev["rana"]["dy"], ra["slot"])
    bus.tap(d.dev["rd0n"]["gx"], d.dev["rd0n"]["gy"], d.dev["rd0n"]["gx"])
    bus.finish()
    # Second NAND output to the east pin. Its east gate is porb, so the
    # pin leaves from the drain X at the PMOS-drain Y (stops before the gate
    # is not required: the gate is east of the drain, and the pin is further
    # east — route above the gate instead).
    hop = q(d.dev["rd2pa"]["sy"] + 1.0)
    d.m2v("rst", rd2["chan"], rd2["y"], hop)
    d.exit("rst", rd2["chan"], hop, "E")
    d.exit("up", d.dev["rana"]["gx"], d.dev["rana"]["gy"], "W")
    d.exit("dn", d.dev["ranb"]["gx"], d.dev["ranb"]["gy"], "N")
    d.exit("porb", d.dev["rd2nb"]["gx"], d.dev["rd2nb"]["gy"], "S")
    _check(cell, d)
    d.seal(d._tap_x, d.dev["ranb"]["sx"])
    return d


def _join_tg_sources(d, net, tgs, gate_n, gate_gy):
    """Tie TG source hops (already at `top`) and rise/fall to a gate."""
    tops = [t["top"] for t in tgs]
    if max(tops) - min(tops) > 0.05:
        raise RuntimeError(f"{net} TG tops {tops}")
    y = tops[0]
    xs = [t["chan"] for t in tgs]
    d.m2h(net, min(xs), max(xs), y)
    # Continue to the receiving inverter gate, which is to the right.
    gx = d.dev[gate_n]["gx"]
    d.m2h(net, max(xs), gx, y)
    d.m2v(net, gx, y, gate_gy)


def build_dff(ring=True):
    cell = "pll_pfd_dff"
    d = Dig(ring=ring)
    d.start(cell, ["ck", "r", "q", "vdd", "gnd"])
    y_n = 30.0
    cur = _Cur()
    c1 = place_inv(d, "uc1", 0.5, 1.0, cur.inv(), y_n, "ck", "x_ucb")
    c2 = place_inv(d, "uc2", 0.5, 1.0, cur.inv(), y_n, "x_ucb", "x_uc")
    t1 = place_tg(d, "ut1", cur.tg(), y_n, "vdd", "x_ux", "x_ucb", "x_uc")
    t2 = place_tg(d, "ut2", cur.tg(), y_n, "x_uv", "x_ux", "x_uc", "x_ucb")
    i1 = place_inv(d, "ui1", 0.5, 1.0, cur.inv(), y_n, "x_ux", "x_uxb")
    nx, _nxb = cur.pair()
    n1 = place_nor(d, "un1", nx, y_n, "x_uxb", "r", "x_uv")
    t3 = place_tg(d, "ut3", cur.tg(), y_n, "x_uv", "x_uy", "x_uc", "x_ucb")
    t4 = place_tg(d, "ut4", cur.tg(), y_n, "q", "x_uy", "x_ucb", "x_uc")
    i2 = place_inv(d, "ui2", 0.5, 1.0, cur.inv(), y_n, "x_uy", "x_uyb")
    n2x, _n2b = cur.pair()
    n2 = place_nor(d, "un2", n2x, y_n, "x_uyb", "r", "q")

    link_mid_to_gate(d, "uc1n", c1["y"], "uc2n", "x_ucb")
    link_mid_to_gate(d, "ui1n", i1["y"], "un1na", "x_uxb")
    link_mid_to_gate(d, "ui2n", i2["y"], "un2na", "x_uyb")
    _join_tg_sources(d, "x_ux", (t1, t2), "ui1n", d.dev["ui1n"]["gy"])
    _join_tg_sources(d, "x_uy", (t3, t4), "ui2n", d.dev["ui2n"]["gy"])

    d.rails()
    # t1 drain is vdd (D tied high). Slot beside the clock gate, then
    # along the vdd rail to the tap. The rail via is placed in seal.
    d.m2h("vdd", d.dev["ut1n"]["dx"], t1["slot"], t1["y"])
    d.m2v("vdd", t1["slot"], t1["y"], d._y_vdd)
    d.m2h("vdd", t1["slot"], d._tap_x, d._y_vdd)

    yb = d._y_gnd
    # Track pitch 1.0 um: M2 drawn 0.56, Mn.e parallel space 0.24.
    tr_cb, tr_c = q(yb - 1.6), q(yb - 2.6)
    tr_v, tr_q, tr_r = q(yb - 3.6), q(yb - 4.6), q(yb - 5.6)

    cb = Bus(d, "x_ucb", tr_cb)
    cb.tap(d.dev["uc2n"]["gx"], d.dev["uc2n"]["gy"], d.dev["uc2n"]["gx"])
    cb.tap(d.dev["ut1n"]["gx"], d.dev["ut1n"]["gy"], d.dev["ut1n"]["gx"])
    cb.tap(d.dev["ut2p"]["gx"], d.dev["ut2p"]["gy"], d.dev["ut2p"]["gx"])
    cb.tap(d.dev["ut3p"]["gx"], d.dev["ut3p"]["gy"], d.dev["ut3p"]["gx"])
    cb.tap(d.dev["ut4n"]["gx"], d.dev["ut4n"]["gy"], d.dev["ut4n"]["gx"])
    cb.finish()

    cc = Bus(d, "x_uc", tr_c)
    cc.tap(d.dev["uc2n"]["dx"], c2["y"], q(d.dev["uc2n"]["gx"] + 1.20))
    cc.tap(d.dev["ut1p"]["gx"], d.dev["ut1p"]["gy"], d.dev["ut1p"]["gx"])
    cc.tap(d.dev["ut2n"]["gx"], d.dev["ut2n"]["gy"], d.dev["ut2n"]["gx"])
    cc.tap(d.dev["ut3n"]["gx"], d.dev["ut3n"]["gy"], d.dev["ut3n"]["gx"])
    cc.tap(d.dev["ut4p"]["gx"], d.dev["ut4p"]["gy"], d.dev["ut4p"]["gx"])
    cc.finish()

    vv = Bus(d, "x_uv", tr_v)
    vv.tap(d.dev["ut2n"]["dx"], t2["y"], t2["slot"])
    vv.tap(n1["chan"], n1["y"], n1["chan"])
    vv.tap(d.dev["ut3n"]["dx"], t3["y"], t3["slot"])
    vv.finish()

    qq = Bus(d, "q", tr_q)
    qq.tap(d.dev["ut4n"]["dx"], t4["y"], t4["slot"])
    qq.tap(n2["chan"], n2["y"], n2["chan"])
    _x0, xq = qq.finish()

    rr = Bus(d, "r", tr_r)
    rr.tap(d.dev["un1nb"]["gx"], d.dev["un1nb"]["gy"], d.dev["un1nb"]["gx"])
    rr.tap(d.dev["un2nb"]["gx"], d.dev["un2nb"]["gy"], d.dev["un2nb"]["gx"])
    xr0, _xr1 = rr.finish()

    # q's east M2 must start clear of the reset gate, which drops through
    # tr_q on its way to the lower r track. The run past that gate is M3.
    xq_pin = q(d.dev["un2nb"]["gx"] + 1.6)
    d.m3h("q", xq, xq_pin, tr_q)
    d.via23("q", xq_pin, tr_q)
    # r crosses the cell on M3. The gnd pin drops on M2 through these
    # tracks, so the west M2 stub starts only once r is clear of that drop.
    x_rw = q(d.dev["uc1n"]["gx"] - 2.2)
    d.m3h("r", xr0, x_rw, tr_r)
    d.via23("r", x_rw, tr_r)
    d.exit("ck", d.dev["uc1n"]["gx"], d.dev["uc1n"]["gy"], "W")
    d.exit("r", x_rw, tr_r, "W")
    d.exit("q", xq_pin, tr_q, "E")
    _check(cell, d)
    d.seal(d._tap_x, d.dev["uc1n"]["sx"])
    return d


BUILD = {
    "pll_pfd_buf": build_buf,
    "pll_pfd_rst": build_rst,
    "pll_pfd_dff": build_dff,
}


def main():
    nl.check()
    arg = sys.argv[1] if len(sys.argv) > 1 else "pll_pfd_buf"
    cells = list(BUILD) if arg == "all" else [arg]
    rc = 0
    for cell in cells:
        if cell not in BUILD:
            raise SystemExit(f"unknown {cell}")
        dig = BUILD[cell]()
        _emit(cell, dig)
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
