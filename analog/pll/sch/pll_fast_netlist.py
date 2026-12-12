#!/usr/bin/env python3
"""Shared device list for the PLL fast digital cells [SCH].

pll_mmd23: P2.5 step-1 divide-by-2/3 (two inverting TSPC, size 2, plus the
AOI21). An AND of modin and p drives the AOI mc pin so the cell matches
rtl/afe/mmd.sv ports. fo is the step-1 q1; modout is q2. On the prescaler
the second cell has p tied 0, where q2 is the RTL modout.

pll_bandcal_rip: two TSPC synchronisers each for gate and clr (g1/g2, k1/k2)
and a 3-bit TSPC ripple counter (÷8 prefix). Counting enable is g2 & ~k2,
same polarity as the RTL after two inverting flops. div8 rises when q2 falls
(every 8 enabled f1 edges) and clocks bandcal_hi at ≈ f1/8. The first ripple
bit (b0) is sized for full swing at ss / 2.2 GHz (mmd23-class TSPC drive
under the TG + clear + next-clock load); later bits stay at sz=2.
"""
from __future__ import annotations


def _tspc(n, d, ck, q, sz=2.0, pq=1.0):
    """Inverting TSPC. q = NOT d after the rising edge. Size sz (NMOS 0.5*sz).
    pq scales the Q pull-up (xp4), same as lo tspc_dff_r."""
    a, b = f"n{n}_a", f"n{n}_b"
    x1, x2, x3 = f"n{n}_x1", f"n{n}_x2", f"n{n}_x3"
    wp, wn, wp4 = 1.0 * sz, 0.5 * sz, 1.0 * sz * pq
    # Keep the Q pull-down pair as strong as the pull-up when pq > 1.
    wn_q = 0.5 * sz * pq
    devs = [
        (f"x{n}p1", "pmos", wp, x1, d, "vdd", "vdd"),
        (f"x{n}p2", "pmos", wp, a, ck, x1, "vdd"),
        (f"x{n}n1", "nmos", wn, a, d, "gnd", "gnd"),
        (f"x{n}p3", "pmos", wp, b, ck, "vdd", "vdd"),
        (f"x{n}n2", "nmos", wn, b, a, x2, "gnd"),
        (f"x{n}n3", "nmos", wn, x2, ck, "gnd", "gnd"),
        (f"x{n}p4", "pmos", wp4, q, b, "vdd", "vdd"),
        (f"x{n}n4", "nmos", wn_q, q, ck, x3, "gnd"),
        (f"x{n}n5", "nmos", wn_q, x3, b, "gnd", "gnd"),
    ]
    return devs


def _inv(n, a, y, wn=0.5, wp=1.0):
    return [
        (f"x{n}p", "pmos", wp, y, a, "vdd", "vdd"),
        (f"x{n}n", "nmos", wn, y, a, "gnd", "gnd"),
    ]


def _nand2(n, a, b, y, wn=1.0, wp=2.0):
    return [
        (f"x{n}pa", "pmos", wp, y, a, "vdd", "vdd"),
        (f"x{n}pb", "pmos", wp, y, b, "vdd", "vdd"),
        (f"x{n}na", "nmos", wn, y, a, f"n{n}_m", "gnd"),
        (f"x{n}nb", "nmos", wn, f"n{n}_m", b, "gnd", "gnd"),
    ]


def _tg(n, a, y, sel, sel_n, wn=1.0, wp=2.0):
    """CMOS transmission gate, a -> y when sel is high."""
    return [
        (f"x{n}n", "nmos", wn, y, sel, a, "gnd"),
        (f"x{n}p", "pmos", wp, y, sel_n, a, "vdd"),
    ]


def mmd23_devices():
    """Step-1 2/3 cell plus AND(modin, p). Supply node is vdd (step-1 vdg)."""
    d = []
    # Clock buffer, same sizes as analog/pll/step1/run_step1.py mmd_cell.
    d += [
        ("xck1p", "pmos", 2.0, "ckb", "fin", "vdd", "vdd"),
        ("xck1n", "nmos", 1.0, "ckb", "fin", "gnd", "gnd"),
        ("xck2p", "pmos", 6.0, "ck", "ckb", "vdd", "vdd"),
        ("xck2n", "nmos", 3.0, "ck", "ckb", "gnd", "gnd"),
    ]
    # mc = modin AND p. Step 1 drove mc from a DC source.
    d += _nand2("an", "modin", "p", "nand_y", wn=1.0, wp=2.0)
    d += _inv("ai_mc", "nand_y", "mc", wn=1.0, wp=2.0)
    # AOI21: aoi = NOT(fo OR (modout AND mc)). Widths from step 1.
    d += [
        ("xa1", "pmos", 2.0, "aoi_m", "modout", "vdd", "vdd"),
        ("xa2", "pmos", 2.0, "aoi_m", "mc", "vdd", "vdd"),
        ("xa3", "pmos", 2.0, "aoi", "fo", "aoi_m", "vdd"),
        ("xa4", "nmos", 1.0, "aoi", "fo", "gnd", "gnd"),
        ("xa5", "nmos", 1.0, "aoi", "modout", "x_an", "gnd"),
        ("xa6", "nmos", 1.0, "x_an", "mc", "gnd", "gnd"),
    ]
    d += _inv("id", "aoi", "d1", wn=0.5, wp=1.0)
    d += _tspc("f1", "d1", "ck", "fo", sz=2.0)
    d += _inv("iq", "fo", "q1b", wn=0.5, wp=1.0)
    d += _tspc("f2", "q1b", "ck", "modout", sz=2.0)
    ports = ["fin", "modin", "p", "fo", "modout", "vdd", "gnd"]
    return ports, d


def bandcal_rip_devices():
    """Fast measure front-end. See module docstring."""
    d = []
    # Local clock buffer. Five TSPC clocks on ck (g1/g2/k1/k2/b0). Second
    # stage is stronger than a pure mmd23 scale-up so the first ripple bit
    # still sees a full-swing ck at ss / 2.2 GHz.
    d += [
        ("xck1p", "pmos", 4.0, "ckb", "f1", "vdd", "vdd"),
        ("xck1n", "nmos", 2.0, "ckb", "f1", "gnd", "gnd"),
        ("xck2p", "pmos", 20.0, "ck", "ckb", "vdd", "vdd"),
        ("xck2n", "nmos", 10.0, "ck", "ckb", "gnd", "gnd"),
    ]
    d += _tspc("g1", "gate", "ck", "g1", sz=2.0)
    d += _tspc("g2", "g1", "ck", "g2", sz=2.0)
    d += _tspc("k1", "clr", "ck", "k1", sz=2.0)
    d += _tspc("k2", "k1", "ck", "k2", sz=2.0)
    # Select fanout is three TG pairs (bits 0..2). Size like a clocked
    # mmd23-class driver so sel_t/sel_h still swing fully at ss / 2.2 GHz.
    d += _inv("ig", "g2", "g2n", wn=2.0, wp=4.0)
    d += _inv("ik", "k2", "k2n", wn=2.0, wp=4.0)
    # sel_t = g2 & ~k2 (toggle). sel_h = ~g2 & ~k2 (hold). Clear wins: D pulled high.
    d += _nand2("st", "g2", "k2n", "sel_tn", wn=4.0, wp=8.0)
    d += _inv("ist", "sel_tn", "sel_t", wn=4.0, wp=8.0)
    d += _nand2("sh", "g2n", "k2n", "sel_hn", wn=4.0, wp=8.0)
    d += _inv("ish", "sel_hn", "sel_h", wn=4.0, wp=8.0)
    # Bit 0, clock ck (buffered f1). First stage: same TSPC topology as
    # pll_mmd23, sized sz=6 (UHF-class drive). A two-inv restore after the
    # TG gives a sharp D like mmd23's inverter-driven D, so every enabled
    # edge toggles at ss/tt / 2.2 GHz. Clear devices stay modest.
    d += _inv("q0n", "q0", "q0n", wn=3.0, wp=6.0)
    d += _tg("t0", "q0", "d0x", "sel_t", "sel_tn", wn=2.0, wp=4.0)
    d += _tg("h0", "q0n", "d0x", "sel_h", "sel_hn", wn=2.0, wp=4.0)
    d += _inv("d0a", "d0x", "d0y", wn=2.0, wp=4.0)
    d += _inv("d0b", "d0y", "d0", wn=2.0, wp=4.0)
    d += [("xclr0", "pmos", 2.0, "d0", "k2n", "vdd", "vdd")]
    d += [("xrb0", "pmos", 2.0, "nb0_b", "k2n", "vdd", "vdd")]
    d += [("xrq0", "nmos", 4.0, "q0", "k2", "gnd", "gnd")]
    d += _tspc("b0", "d0", "ck", "q0", sz=6.0, pq=2.0)
    # Bit 1, clock is q0 falling (q0n rising).
    d += _inv("q1n", "q1", "q1n", wn=1.0, wp=2.0)
    d += _tg("t1", "q1", "d1", "sel_t", "sel_tn")
    d += _tg("h1", "q1n", "d1", "sel_h", "sel_hn")
    d += [("xclr1", "pmos", 2.0, "d1", "k2n", "vdd", "vdd")]
    d += [("xrb1", "pmos", 2.0, "nb1_b", "k2n", "vdd", "vdd")]
    d += [("xrq1", "nmos", 4.0, "q1", "k2", "gnd", "gnd")]
    d += _tspc("b1", "d1", "q0n", "q1", sz=2.0)
    # Bit 2, clock is q1 falling (q1n rising). div8 = NOT q2.
    d += _inv("q2n", "q2", "div8", wn=1.0, wp=2.0)
    d += _tg("t2", "q2", "d2", "sel_t", "sel_tn")
    d += _tg("h2", "div8", "d2", "sel_h", "sel_hn")
    d += [("xclr2", "pmos", 2.0, "d2", "k2n", "vdd", "vdd")]
    d += [("xrb2", "pmos", 2.0, "nb2_b", "k2n", "vdd", "vdd")]
    d += [("xrq2", "nmos", 4.0, "q2", "k2", "gnd", "gnd")]
    d += _tspc("b2", "d2", "q1n", "q2", sz=2.0)
    ports = ["f1", "gate", "clr", "q0", "q1", "q2", "div8", "vdd", "gnd"]
    return ports, d


CELLS = {
    "pll_mmd23": mmd23_devices,
    "pll_bandcal_rip": bandcal_rip_devices,
}


def spice_subckt(cell):
    ports, devs = CELLS[cell]()
    lines = [
        f"* {cell} LVS [SCH]\n",
        f".subckt {cell} {' '.join(ports)}\n",
    ]
    for name, kind, w, nd, ng, ns, nb in devs:
        model = "sg13_lv_pmos" if kind == "pmos" else "sg13_lv_nmos"
        lines.append(
            f"M{name} {nd} {ng} {ns} {nb} {model} w={w:g}u l=0.13u\n")
    lines.append(".ends\n")
    return "".join(lines)


def vacask_body(cell, prefix="", port_map=None):
    """X-instance body. port_map renames nodes (supplies stay global)."""
    _ports, devs = CELLS[cell]()
    port_map = port_map or {}
    globals_ = {"vdd", "gnd", "0"}

    def nn(node):
        if node in port_map:
            return port_map[node]
        if node in globals_:
            return node
        return f"{prefix}{node}" if prefix else node

    lines = []
    for name, kind, w, nd, ng, ns, nb in devs:
        model = "sg13_lv_pmos" if kind == "pmos" else "sg13_lv_nmos"
        inst = f"{prefix}{name}" if prefix else name
        lines.append(
            f"{inst} ({nn(nd)} {nn(ng)} {nn(ns)} {nn(nb)}) {model} "
            f"w={w:g}u l=0.13u\n")
    return "".join(lines)


def leak_nodes(cell, prefix="", port_map=None):
    """Internal nodes that float in some clock phases (1 Gohm to 0 in sim)."""
    ports, devs = CELLS[cell]()
    port_map = port_map or {}
    skip = {"vdd", "gnd", "0"}
    # Driven pins are still leaked: TSPC outputs float in one phase.
    nodes = []
    seen = set()
    for _name, _k, _w, nd, ng, ns, nb in devs:
        for node in (nd, ng, ns, nb):
            if node in skip or node in (
                    "fin", "f1", "modin", "p", "gate", "clr",
                    "q0", "q1", "q2", "div8", "fo", "modout"):
                continue
            name = port_map.get(node, f"{prefix}{node}" if prefix else node)
            if name in seen or name in ("vdd", "gnd"):
                continue
            seen.add(name)
            nodes.append(name)
    return nodes


def leak_text(nodes, tag):
    return "".join(f"rk{tag}{i} ({n} 0) resistor r=1G\n" for i, n in enumerate(nodes))
