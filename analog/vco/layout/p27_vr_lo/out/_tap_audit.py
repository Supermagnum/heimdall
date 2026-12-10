#!/usr/bin/env python3
"""Audit p+ substrate taps tied to gnd metal for vr_lo_cout and vr_lo."""
from __future__ import annotations

import os
import sys

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/pycell4klayout-api/source/python",
]
import pya  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))


def layers(ly):
    d = {}
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        d[(info.layer, info.datatype)] = li
    return d


def audit(gds, name):
    ly = pya.Layout()
    ly.read(gds)
    top = ly.top_cell()
    L = layers(ly)
    activ = pya.Region(top.begin_shapes_rec(L[(1, 0)]))
    psd = pya.Region(top.begin_shapes_rec(L[(14, 0)]))
    cont = pya.Region(top.begin_shapes_rec(L[(6, 0)]))
    m1 = pya.Region(top.begin_shapes_rec(L[(8, 0)]))
    ptap = (activ & psd).merged()
    # Cont inside p+, M1 overlapping Cont → tied to metal
    cont_on_ptap = cont & ptap.sized(int(0.05 / ly.dbu))
    tied = cont_on_ptap & m1.sized(int(0.05 / ly.dbu))
    lines = [
        f"# Substrate tap audit — {name} [TOOL]\n",
        f"pplus_activ_polys={ptap.count()}\n",
        f"pplus_area_um2={ptap.area() * ly.dbu * ly.dbu:.2f}\n",
        f"cont_on_pplus={cont_on_ptap.count()}\n",
        f"cont_on_pplus_with_M1={tied.count()}\n",
    ]
    # Per moscap / nmos instance
    rows = []

    def walk(cell, trans=pya.Trans()):
        for inst in cell.each_inst():
            ch = ly.cell(inst.cell_index)
            t = trans * inst.trans
            n = ch.name.lower()
            bb = ch.bbox().transformed(t).to_dtype(ly.dbu)
            kind = None
            if "moscap" in n:
                kind = "moscap_n"
            elif "nmos" in n and "pmos" not in n:
                kind = "nmos"
            if kind:
                # p+ taps may sit just outside the PCell bbox (south strip
                # gap=2.5 µm). Search a 4 µm halo [decisions].
                halo = int(4.0 / ly.dbu)
                box = pya.Region(ch.bbox().transformed(t)).sized(halo)
                local_ptap = ptap & box
                local_tied = tied & box
                rows.append(
                    (kind, ch.name, bb,
                     local_ptap.count(), local_tied.count())
                )
            walk(ch, t)

    walk(top)
    lines.append("\n| kind | cell | bbox | p+ polys | Cont+M1 on p+ |\n")
    lines.append("|---|---|---|---|---|\n")
    missing = []
    for kind, cname, bb, np, nt in rows:
        ok = nt > 0
        if not ok:
            missing.append(f"{kind}:{cname}")
        lines.append(
            f"| {kind} | {cname} | "
            f"({bb.left:.1f},{bb.bottom:.1f};{bb.right:.1f},{bb.top:.1f}) | "
            f"{np} | {nt} {'OK' if ok else 'MISSING'} |\n"
        )
    # Outer ring: p+ near chip edge
    bb = top.bbox().to_dtype(ly.dbu)
    margin = 3.0
    edge = pya.Region(top.bbox())
    inner = pya.Region(pya.Box(
        int((bb.left + margin) / ly.dbu), int((bb.bottom + margin) / ly.dbu),
        int((bb.right - margin) / ly.dbu), int((bb.top - margin) / ly.dbu)))
    ring = (ptap & edge) - inner
    lines.append(
        f"\nouter_pplus_near_edge_polys={ring.merged().count()} "
        f"(margin={margin} µm)\n"
    )
    lines.append(
        f"missing_tap_instances={',' .join(missing) if missing else 'none'}\n"
    )
    path = os.path.join(OUT, f"summary_tap_audit_{name}.txt")
    open(path, "w").write("".join(lines))
    print("".join(lines))
    print(f"wrote {path}")
    return missing


if __name__ == "__main__":
    m1 = audit(os.path.join(OUT, "vr_lo_cout.gds"), "vr_lo_cout")
    m2 = audit(os.path.join(OUT, "vr_lo.gds"), "vr_lo")
    sys.exit(1 if (m1 or m2) else 0)
