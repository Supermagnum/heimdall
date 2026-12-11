#!/usr/bin/env python3
"""PFD transistor netlist for P2.7.5a leaves [SCH].

Sizes and topology are analog/pll/step2/run_step2.py inv / tg / nor2 /
nand2 / dff_r / pfd. Ground is the port gnd (step2 uses node 0). The
behavioural vpor source is not part of the transistor cell; porb is a port.

L = 0.13 um, one finger, on every device.
"""
from __future__ import annotations


def _mos(name, kind, d, g, s, b, w, l=0.13):
    return (name, kind, d, g, s, b, float(w), float(l))


def inv_devs(n, a, y, wn=0.5, wp=1.0):
    return [
        _mos(f"{n}n", "nmos", y, a, "gnd", "gnd", wn),
        _mos(f"{n}p", "pmos", y, a, "vdd", "vdd", wp),
    ]


def tg_devs(n, a, b, cn, cp, wn=1.0, wp=2.0):
    """On when cn is high and cp is low. Terminal a is the step2 drain side."""
    return [
        _mos(f"{n}n", "nmos", a, cn, b, "gnd", wn),
        _mos(f"{n}p", "pmos", a, cp, b, "vdd", wp),
    ]


def nor_devs(n, a, b, y):
    mid = f"x_{n}m"
    return [
        _mos(f"{n}pa", "pmos", mid, a, "vdd", "vdd", 2.0),
        _mos(f"{n}pb", "pmos", y, b, mid, "vdd", 2.0),
        _mos(f"{n}na", "nmos", y, a, "gnd", "gnd", 0.5),
        _mos(f"{n}nb", "nmos", y, b, "gnd", "gnd", 0.5),
    ]


def nand_devs(n, a, b, y):
    mid = f"x_{n}m"
    return [
        _mos(f"{n}pa", "pmos", y, a, "vdd", "vdd", 1.0),
        _mos(f"{n}pb", "pmos", y, b, "vdd", "vdd", 1.0),
        _mos(f"{n}na", "nmos", y, a, mid, "gnd", 1.0),
        _mos(f"{n}nb", "nmos", mid, b, "gnd", "gnd", 1.0),
    ]


def dff_devs(n, ck, r, q):
    """Static master-slave DFF, D tied to vdd, async reset active high."""
    c, cb = f"x_{n}c", f"x_{n}cb"
    x, xb, v, y, yb = (f"x_{n}{s}" for s in ("x", "xb", "v", "y", "yb"))
    return (
        inv_devs(f"{n}c1", ck, cb)
        + inv_devs(f"{n}c2", cb, c)
        + tg_devs(f"{n}t1", "vdd", x, cb, c)
        + tg_devs(f"{n}t2", v, x, c, cb)
        + inv_devs(f"{n}i1", x, xb)
        + nor_devs(f"{n}n1", xb, r, v)
        + tg_devs(f"{n}t3", v, y, c, cb)
        + tg_devs(f"{n}t4", q, y, cb, c)
        + inv_devs(f"{n}i2", y, yb)
        + nor_devs(f"{n}n2", yb, r, q)
    )


def buf_devs():
    return (
        inv_devs("rb1", "ref0", "ref1", 1.0, 2.0)
        + inv_devs("rb2", "ref1", "ref", 2.0, 4.0)
        + inv_devs("db1", "div0", "div1", 1.0, 2.0)
        + inv_devs("db2", "div1", "div", 2.0, 4.0)
    )


def rst_devs():
    return (
        nand_devs("ra", "up", "dn", "x_r0")
        + inv_devs("rd0", "x_r0", "x_r1")
        + inv_devs("rd1", "x_r1", "x_r2")
        + nand_devs("rd2", "x_r2", "porb", "rst")
    )


def pfd_devs():
    return (
        buf_devs()
        + dff_devs("fu", "ref", "rst", "up")
        + dff_devs("fd", "div", "rst", "dn")
        + rst_devs()
    )


# name -> (ports, devices, title)
LEAVES = {
    "pll_pfd_inv05": (
        ["a", "y", "vdd", "gnd"],
        inv_devs("i", "a", "y", 0.5, 1.0),
        "P2.7.5a PFD inverter 0.5/1",
    ),
    "pll_pfd_inv12": (
        ["a", "y", "vdd", "gnd"],
        inv_devs("i", "a", "y", 1.0, 2.0),
        "P2.7.5a PFD inverter 1/2",
    ),
    "pll_pfd_inv24": (
        ["a", "y", "vdd", "gnd"],
        inv_devs("i", "a", "y", 2.0, 4.0),
        "P2.7.5a PFD inverter 2/4",
    ),
    "pll_pfd_nand2": (
        ["a", "b", "y", "vdd", "gnd"],
        nand_devs("n", "a", "b", "y"),
        "P2.7.5a PFD NAND2",
    ),
    "pll_pfd_nor2": (
        ["a", "b", "y", "vdd", "gnd"],
        nor_devs("n", "a", "b", "y"),
        "P2.7.5a PFD NOR2",
    ),
    "pll_pfd_tg": (
        ["a", "b", "cn", "cp", "vdd", "gnd"],
        tg_devs("t", "a", "b", "cn", "cp"),
        "P2.7.5a PFD transmission gate",
    ),
    "pll_pfd_dff": (
        ["ck", "r", "q", "vdd", "gnd"],
        dff_devs("u", "ck", "r", "q"),
        "P2.7.5a PFD reset DFF (D=1)",
    ),
    "pll_pfd_buf": (
        ["ref0", "div0", "ref", "div", "vdd", "gnd"],
        buf_devs(),
        "P2.7.5a PFD ref/div input buffers",
    ),
    "pll_pfd_rst": (
        ["up", "dn", "porb", "rst", "vdd", "gnd"],
        rst_devs(),
        "P2.7.5a PFD reset delay",
    ),
    "pll_pfd": (
        ["ref0", "div0", "porb", "up", "dn", "vdd", "gnd"],
        pfd_devs(),
        "P2.7.5a phase-frequency detector",
    ),
}


def spice_text(name, ports, devs):
    lines = [
        f"* {name} P2.7.5a PFD [SCH]\n",
        f".subckt {name} {' '.join(ports)}\n",
    ]
    for nm, kind, d, g, s, b, w, l in devs:
        model = "sg13_lv_nmos" if kind == "nmos" else "sg13_lv_pmos"
        lines.append(
            f"M{nm} {d} {g} {s} {b} {model} w={w:g}u l={l:g}u ng=1\n"
        )
    lines.append(".ends\n")
    return "".join(lines)


def check():
    """Every internal net is driven by at least two terminals. Ports may be one."""
    errors = []
    for name, (ports, devs, _title) in LEAVES.items():
        seen = {}
        names = []
        for nm, _k, d, g, s, b, _w, _l in devs:
            names.append(nm)
            for net in (d, g, s, b):
                seen[net] = seen.get(net, 0) + 1
        if len(names) != len(set(names)):
            errors.append(f"{name} duplicate device name")
        ports = set(ports)
        if "vdd" not in ports or "gnd" not in ports:
            errors.append(f"{name} missing supply port")
        for net, n in seen.items():
            if net not in ports and n < 2:
                errors.append(f"{name} dangling {net} ({n})")
        for p in ports:
            if p not in seen:
                errors.append(f"{name} port {p} has no device")
    n_pfd = len(LEAVES["pll_pfd"][1])
    if n_pfd != 68:
        errors.append(f"pll_pfd has {n_pfd} MOS, expected 68")
    n_dff = len(LEAVES["pll_pfd_dff"][1])
    if n_dff != 24:
        errors.append(f"pll_pfd_dff has {n_dff} MOS, expected 24")
    if errors:
        raise RuntimeError("pfd netlist\n  " + "\n  ".join(errors))
    return {k: len(v[1]) for k, v in LEAVES.items()}


if __name__ == "__main__":
    counts = check()
    for name, n in counts.items():
        print(f"{name}: {n} MOS")
