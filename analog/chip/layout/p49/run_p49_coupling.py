#!/usr/bin/env python3
"""P4.9 integer-boundary coupling on the re-placed synth blocks.

Distances come from p49_place.json. Spur formulas and the Magic east-gap
strip are the Phase 2 method in run_ib_coupling.py.

    python3 run_p49_coupling.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PLL = os.path.join(REPO, "analog", "pll", "layout", "p275a")
sys.path.insert(0, PLL)
sys.path[:0] = [
    os.path.join(REPO, "analog", "pll-model"),
    os.path.join(REPO, "analog", "pll", "step3"),
]

import run_ib_coupling as ib  # noqa: E402

PLACE = os.path.join(OUT, "p49_place.json")


def gap_scale(cc_f, gap_um, ref_um=20.0):
    """Scale a 20 um lateral bound by the measured gap [HAND]."""
    g = max(gap_um, ib.D_MIN)
    return cc_f * (ref_um / g)


def main():
    place = json.load(open(PLACE))
    l2 = tuple(place["l2_bbox_um"])
    cp = tuple(place["cp_bbox_um"])
    vco = tuple(place["placed"]["vco_top"])
    vhf = tuple(place["placed"]["lo_vhf_top"])
    uhf = tuple(place["placed"]["lo_uhf_top"])
    phase = tuple(place["placed"]["phase1l"])
    dig = place["placed"].get("pll_dig_slow")
    if dig is not None:
        dig = tuple(dig)
    origin = place["origins"]["pll_analog_top"]["origin_um"]
    lf = (origin[0] + ib.LF_LOCAL_BB[0], origin[1] + ib.LF_LOCAL_BB[1],
          origin[0] + ib.LF_LOCAL_BB[2], origin[1] + ib.LF_LOCAL_BB[3])

    d_cp = ib.edge_gap(cp, l2)
    d_lf = ib.edge_gap(lf, l2)
    d_dig = None if dig is None else ib.edge_gap(dig, l2)
    d_p1 = ib.edge_gap(phase, l2)
    d_vhf = ib.edge_gap(vhf, vco)
    d_uhf = ib.edge_gap(uhf, vco)
    d_cp_lf = ib.edge_gap(ib.CP_LOCAL_BB, ib.LF_LOCAL_BB)

    cal = ib.magic_east_gap_cal()
    if cal.get("cc_upper_ff") is not None:
        base = cal["cc_upper_ff"] * 1e-15 * (480.0 / cal["L_um"])
        tag = "PEX-RC-bound"
    elif cal.get("cc_ff") is not None:
        base = cal["cc_ff"] * 1e-15 * (480.0 / cal["L_um"])
        tag = "PEX-RC"
    else:
        base = ib.lateral_c_f(480.0, 20.0)
        tag = "HAND"
    c_lo = gap_scale(base, d_vhf)
    c_uhf = gap_scale(base * (200.0 / 480.0), d_uhf)
    c_cp_vt = ib.substrate_c_f(50.0 * 50.0, max(d_cp, 1.0))
    cp_cal = ib.magic_cp_vtune_plates(d_cp_lf, length_um=100.0)
    if cp_cal.get("cc_upper_ff") is not None:
        c_cp_lf = cp_cal["cc_upper_ff"] * 1e-15 + ib.substrate_c_f(
            30 * 30, max(d_cp_lf, 1.0))
        cp_tag = "PEX-RC-bound+HAND"
    elif cp_cal.get("cc_ff") is not None:
        c_cp_lf = cp_cal["cc_ff"] * 1e-15 + ib.substrate_c_f(
            30 * 30, max(d_cp_lf, 1.0))
        cp_tag = "PEX-RC+HAND"
    else:
        c_cp_lf = (ib.lateral_c_f(100.0, max(d_cp_lf, ib.D_MIN))
                   + ib.substrate_c_f(30 * 30, max(d_cp_lf, 1.0)))
        cp_tag = "HAND"
    c_dig = None if d_dig is None else ib.substrate_c_f(80.0 * 80.0, max(d_dig, 1.0))
    c_p1 = ib.substrate_c_f(80.0 * 80.0, max(d_p1, 1.0))

    rows = []
    worst = {}
    for band, fm in ib.DUP.items():
        paths = [
            ("LO CMOS (VHF) to tank", c_lo, "tank", tag),
            ("LO CMOS (UHF) to tank", c_uhf, "tank", tag),
            ("CP to V_tune substrate", c_cp_vt, "vtune", "HAND"),
            ("CP to LF in-cell", c_cp_lf, "vtune", cp_tag),
            ("phase1l to tank", c_p1, "tank", "HAND"),
        ]
        if c_dig is not None:
            paths.append(("AFE dig clocks to tank", c_dig, "tank", "HAND"))
        best = None
        for name, cc, kind, ptag in paths:
            if kind == "vtune":
                s0 = ib.spur_vtune(cc, fm)
            else:
                s0 = ib.spur_tank_inject(cc, fm)
            rows.append((band, name, cc * 1e15, s0, ptag))
            if best is None or s0 > best[1]:
                best = (name, s0)
        worst[band] = best

    lines = []
    lines.append("# P4.9 integer-boundary coupling on the re-placed synth blocks\n\n")
    lines.append("Distances from the P4.9 placement [GDS]. ")
    lines.append("The core is partial. ")
    lines.append("Spur method is the Phase 2 integer-boundary check.\n\n")
    lines.append("| aggressor | gap um | gate |\n|---|---:|---|\n")
    lines.append("| CP to L2n0 | %.2f | >= 250 %s |\n" % (
        d_cp, "PASS" if d_cp >= 250.0 else "FAIL"))
    lines.append("| LF to L2n0 | %.2f | |\n" % d_lf)
    if d_dig is None:
        lines.append("| pll_dig_slow to L2n0 | unplaced | |\n")
    else:
        lines.append("| pll_dig_slow to L2n0 | %.2f | |\n" % d_dig)
    lines.append("| phase1l to L2n0 | %.2f | place rule 500 if free |\n" % d_p1)
    lines.append("| lo_vhf_top to vco_top | %.2f | |\n" % d_vhf)
    lines.append("| lo_uhf_top to vco_top | %.2f | |\n" % d_uhf)
    lines.append("\nLO-to-tank capacitance uses the Magic 20 um bound, ")
    lines.append("scaled by 20/gap when the placed gap differs [HAND].\n\n")
    lines.append("| band | path | Cc fF | raw S0 dBc | tag |\n|---|---|---:|---:|---|\n")
    for band, name, cc, s0, ptag in rows:
        lines.append("| %s | %s | %.4f | %.1f | %s |\n" % (
            band, name, cc, s0, ptag))
    lines.append("\n| band | worst path | S0 dBc | gate | result |\n")
    lines.append("|---|---|---:|---:|---|\n")
    ok_all = d_cp >= 250.0
    for band, lim in ib.LIM_RAW.items():
        name, s0 = worst[band]
        ok = s0 <= lim
        ok_all = ok_all and ok
        lines.append("| %s | %s | %.1f | %.0f | %s |\n" % (
            band, name, s0, lim, "PASS" if ok else "FAIL"))
    if dig is None:
        lines.append("\nCoupling check incomplete. pll_dig_slow is unplaced.\n")
        ok_all = False
    else:
        lines.append("\nCoupling check %s.\n" % ("PASS" if ok_all else "FAIL"))
    path = os.path.join(OUT, "summary_p49_coupling.txt")
    open(path, "w").write("".join(lines))
    print("wrote", path)
    print("cp_l2", d_cp, "vhf_vco", d_vhf, "uhf_vco", d_uhf, "phase", d_p1)
    print("worst", worst, "pass", ok_all)
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
