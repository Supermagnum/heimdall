#!/usr/bin/env python3
"""P2.7.5a — xschem leaves for pll_cp [SCH].

I_cp=100 µA sizes from analog/pll/step2/run_step2.py.
Leaves: switch core, current mirrors, reference branch, drivers, pll_rr_ota.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "analog", "vco", "sch"))
from xsch_lib import Sch, write_sym  # noqa: E402

OUT_NL = os.path.join(HERE, "netlists")
os.makedirs(OUT_NL, exist_ok=True)


def fn(w, wf):
    return max(1, round(w / wf))


def spice_mos(name, d, g, s, b, model, w, l, ng):
    return (f"M{name} {d} {g} {s} {b} {model} "
            f"w={w:g}u l={l:g}u ng={ng}\n")


def write_leaf(name, ports, devices, title):
    """devices: list of (name, kind, d,g,s,b, w,l,ng)."""
    sch = Sch(name, os.path.join(HERE, f"{name}.sch"))
    for p in ports:
        sch.iopin(p)
    sch.title(title)
    lines = []
    for (nm, kind, d, g, s, b, w, l, ng) in devices:
        if kind == "nmos":
            sch.nmos(nm, d, g, s, b, f"{w:g}u", f"{l:g}u", ng)
            lines.append(spice_mos(nm, d, g, s, b, "sg13_lv_nmos", w, l, ng))
        else:
            sch.pmos(nm, d, g, s, b, f"{w:g}u", f"{l:g}u", ng)
            lines.append(spice_mos(nm, d, g, s, b, "sg13_lv_pmos", w, l, ng))
    sch.write()
    write_sym(os.path.join(HERE, f"{name}.sym"), name, ports)
    ports_sp = " ".join(ports)
    open(os.path.join(OUT_NL, f"{name}.spice"), "w").write(
        f"* P2.7.5a {name} LVS [SCH]\n"
        f".subckt {name} {ports_sp}\n"
        + "".join(lines)
        + ".ends\n"
    )
    return name, len(devices), len(ports)


def ota_devices(b_out):
    """Step-2 rr_ota. b_out scales only mpa1o, mnc2o, mnb1o, mpd2o."""
    def bw(w):
        return w * b_out

    return [
        ("mbn", "nmos", "ibn", "ibn", "gnd", "gnd", 2.0, 1.0, 1),
        ("mtn", "nmos", "tn", "ibn", "gnd", "gnd", 2.0, 1.0, 1),
        ("mn1", "nmos", "a1", "inp", "tn", "gnd", 4.0, 0.5, 1),
        ("mn2", "nmos", "a2", "inn", "tn", "gnd", 4.0, 0.5, 1),
        ("mpa1", "pmos", "a1", "a1", "vdd", "vdd", 2.0, 1.0, 1),
        ("mpa1o", "pmos", "out", "a1", "vdd", "vdd", bw(2.0), 1.0, 1),
        ("mpa2", "pmos", "a2", "a2", "vdd", "vdd", 2.0, 1.0, 1),
        ("mpa2o", "pmos", "c2", "a2", "vdd", "vdd", 2.0, 1.0, 1),
        ("mnc2", "nmos", "c2", "c2", "gnd", "gnd", 1.0, 1.0, 1),
        ("mnc2o", "nmos", "out", "c2", "gnd", "gnd", bw(1.0), 1.0, 1),
        ("mbp", "pmos", "ibp", "ibp", "vdd", "vdd", 4.0, 1.0, 1),
        ("mtp", "pmos", "tp", "ibp", "vdd", "vdd", 4.0, 1.0, 1),
        ("mp1", "pmos", "b1", "inp", "tp", "vdd", 8.0, 0.5, 1),
        ("mp2", "pmos", "b2", "inn", "tp", "vdd", 8.0, 0.5, 1),
        ("mnb1", "nmos", "b1", "b1", "gnd", "gnd", 1.0, 1.0, 1),
        ("mnb1o", "nmos", "out", "b1", "gnd", "gnd", bw(1.0), 1.0, 1),
        ("mnb2", "nmos", "b2", "b2", "gnd", "gnd", 1.0, 1.0, 1),
        ("mnb2o", "nmos", "d2", "b2", "gnd", "gnd", 1.0, 1.0, 1),
        ("mpd2", "pmos", "d2", "d2", "vdd", "vdd", 2.0, 1.0, 1),
        ("mpd2o", "pmos", "out", "d2", "vdd", "vdd", bw(2.0), 1.0, 1),
    ]


def main():
    u = 100e-6 / 25e-6  # 4.0 at I_cp=100 µA
    wn, wp = 15 * u, 120 * u          # 60, 480
    swn, swp = max(2.0, 2 * u), max(6.0, 6 * u)  # 8, 24
    ngn, ngp = fn(wn, 1.5), fn(wp, 6)
    ngsn, ngsp = fn(swn, 1.5), fn(swp, 6)
    # offset 10 %
    won, wop = wn * 0.1, wp * 0.1
    ngon, ngop = fn(won, 1.5), fn(wop, 6)

    leaves = []

    # 1) current mirrors (main pump)
    leaves.append(write_leaf(
        "pll_cp_mir",
        ["nb", "nz", "pz", "pg", "vdd", "gnd"],
        [
            ("mnb", "nmos", "nb", "nb", "gnd", "gnd", wn, 2.0, ngn),
            ("mn1", "nmos", "nz", "nb", "gnd", "gnd", wn, 2.0, ngn),
            ("mp1", "pmos", "pz", "pg", "vdd", "vdd", wp, 2.0, ngp),
            ("mof", "nmos", "vt_off", "nb", "gnd", "gnd", won, 2.0, ngon),
            ("mofp", "pmos", "vdm_off", "pg", "vdd", "vdd", wop, 2.0, ngop),
        ],
        "P2.7.5a CP current mirrors + offset",
    ))
    # note: vt_off/vdm_off are ports for offset — add to port list
    # rewrite mir with offset ports
    leaves[-1] = write_leaf(
        "pll_cp_mir",
        ["nb", "nz", "pz", "pg", "vt", "vdm", "vdd", "gnd"],
        [
            ("mnb", "nmos", "nb", "nb", "gnd", "gnd", wn, 2.0, ngn),
            ("mn1", "nmos", "nz", "nb", "gnd", "gnd", wn, 2.0, ngn),
            ("mp1", "pmos", "pz", "pg", "vdd", "vdd", wp, 2.0, ngp),
            ("mof", "nmos", "vt", "nb", "gnd", "gnd", won, 2.0, ngon),
            ("mofp", "pmos", "vdm", "pg", "vdd", "vdd", wop, 2.0, ngop),
        ],
        "P2.7.5a CP current mirrors + offset",
    )

    # 2) reference / replica branch
    leaves.append(write_leaf(
        "pll_cp_ref",
        ["nb", "pg", "vr", "vdd", "gnd"],
        [
            ("mrn1", "nmos", "rnz", "nb", "gnd", "gnd", wn, 2.0, ngn),
            ("mrn2", "nmos", "vr", "vdd", "rnz", "gnd", swn, 0.13, ngsn),
            ("mrp1", "pmos", "rpz", "pg", "vdd", "vdd", wp, 2.0, ngp),
            ("mrp2", "pmos", "vr", "gnd", "rpz", "vdd", swp, 0.13, ngsp),
        ],
        "P2.7.5a CP replica reference branch",
    ))

    # 3) switch core
    leaves.append(write_leaf(
        "pll_cp_sw",
        ["vt", "vdm", "nz", "pz", "dnd", "dnb", "upb", "upd", "vdd", "gnd"],
        [
            ("mn2", "nmos", "vt", "dnd", "nz", "gnd", swn, 0.13, ngsn),
            ("mn3", "nmos", "vdm", "dnb", "nz", "gnd", swn, 0.13, ngsn),
            ("mp2", "pmos", "vt", "upb", "pz", "vdd", swp, 0.13, ngsp),
            ("mp3", "pmos", "vdm", "upd", "pz", "vdd", swp, 0.13, ngsp),
        ],
        "P2.7.5a CP switch core",
    ))

    # 4) UP/DN drivers (inv + matched TG)
    # inv w_n/w_p pairs from step2: (1,2), (2,4) buffers; (2,4) for su/sd
    leaves.append(write_leaf(
        "pll_cp_drv",
        ["up", "dn", "upb", "upd", "dnb", "dnd", "vdd", "gnd"],
        [
            ("bu1n", "nmos", "x_up1", "up", "gnd", "gnd", 1.0, 0.13, 1),
            ("bu1p", "pmos", "x_up1", "up", "vdd", "vdd", 2.0, 0.13, 1),
            ("bu2n", "nmos", "upq", "x_up1", "gnd", "gnd", 2.0, 0.13, 1),
            ("bu2p", "pmos", "upq", "x_up1", "vdd", "vdd", 4.0, 0.13, 1),
            ("bd1n", "nmos", "x_dn1", "dn", "gnd", "gnd", 1.0, 0.13, 1),
            ("bd1p", "pmos", "x_dn1", "dn", "vdd", "vdd", 2.0, 0.13, 1),
            ("bd2n", "nmos", "dnq", "x_dn1", "gnd", "gnd", 2.0, 0.13, 1),
            ("bd2p", "pmos", "dnq", "x_dn1", "vdd", "vdd", 4.0, 0.13, 1),
            ("sun", "nmos", "upb", "upq", "gnd", "gnd", 2.0, 0.13, 1),
            ("sup", "pmos", "upb", "upq", "vdd", "vdd", 4.0, 0.13, 1),
            ("sutn", "nmos", "upd", "vdd", "upq", "gnd", 2.0, 0.13, 1),
            ("sutp", "pmos", "upd", "gnd", "upq", "vdd", 4.0, 0.13, 1),
            ("sdn", "nmos", "dnb", "dnq", "gnd", "gnd", 2.0, 0.13, 1),
            ("sdp", "pmos", "dnb", "dnq", "vdd", "vdd", 4.0, 0.13, 1),
            ("sdtn", "nmos", "dnd", "vdd", "dnq", "gnd", 2.0, 0.13, 1),
            ("sdtp", "pmos", "dnd", "gnd", "dnq", "vdd", 4.0, 0.13, 1),
        ],
        "P2.7.5a CP UP/DN complementary drivers",
    ))

    # 5) pll_rr_ota — rail-to-rail OTA (20 MOS). b=1 is the replica.
    # Dummy (pll_rr_ota_db) uses step-2 b=3 on the four output devices only.
    ports_ota = ["inp", "inn", "out", "ibn", "ibp", "vdd", "gnd"]
    leaves.append(write_leaf(
        "pll_rr_ota", ports_ota, ota_devices(1),
        "P2.7.5a rail-to-rail OTA (replica b=1)",
    ))
    leaves.append(write_leaf(
        "pll_rr_ota_db", ports_ota, ota_devices(3),
        "P2.7.5a rail-to-rail OTA dummy b=3 (layout matched step-2)",
    ))

    lines = ["# P2.7.5a pll_cp xschem leaves\n\n"]
    for name, ndev, nport in leaves:
        lines.append(f"- `{name}`: {ndev} devices, {nport} ports [SCH]\n")
        print(f"wrote {name} ({ndev} dev)", flush=True)
    open(os.path.join(HERE, "out", "summary_gen_pll_cp_leaves.txt"), "w").write(
        "".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
