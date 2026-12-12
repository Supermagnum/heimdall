#!/usr/bin/env python3
"""Metal-only connectivity: gnd must not touch gnd_dig [ground domains].

Floods M1–TM2 + vias from pin texts named gnd / gnd_dig (and dig VGND
renamed to gnd_dig). Substrate / Active / well / tap layers are excluded
so a pass proves the LVS substrate equate is not hiding a metal short.

    python3 check_gnd_metal.py [out/synth_top.gds]
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402

# IHP metal / via stack only — no Activ, NWell, pSD, substrate.
METAL = {
    "M1": (8, 0), "V1": (19, 0),
    "M2": (10, 0), "V2": (29, 0),
    "M3": (30, 0), "V3": (49, 0),
    "M4": (50, 0), "V4": (66, 0),
    "M5": (67, 0),
    "TV1": (125, 0), "TM1": (126, 0),
    "TV2": (133, 0), "TM2": (134, 0),
}
BRIDGES = [
    ("M1", "V1", "M2"),
    ("M2", "V2", "M3"),
    ("M3", "V3", "M4"),
    ("M4", "V4", "M5"),
    ("M5", "TV1", "TM1"),
    ("TM1", "TV2", "TM2"),
]
GND_NAMES = {"gnd"}
DIG_NAMES = {"gnd_dig", "VGND"}


def _regs(top, ly):
    out = {}
    for name, (l, d) in METAL.items():
        r = pya.Region(top.begin_shapes_rec(ly.layer(l, d)))
        r.merge()
        out[name] = r
    return out


def _seed_texts(top, ly, names):
    """Points (dbu) of datatype-25 texts whose string is in names."""
    dbu = ly.dbu
    seeds = []
    for li in ly.layer_indices():
        info = ly.get_info(li)
        if info.datatype != 25:
            continue
        # Restrict to metal text layers.
        metal_layers = {v[0] for v in METAL.values()}
        if info.layer not in metal_layers:
            continue
        it = top.begin_shapes_rec(li)
        while not it.at_end():
            sh = it.shape()
            if sh.is_text() and sh.text.string in names:
                tr = it.dtrans()
                pt = tr * pya.DPoint(sh.text.x * dbu, sh.text.y * dbu)
                # Prefer the metal matching the text layer.
                layer_to_name = {v[0]: k for k, v in METAL.items()
                                 if not k.startswith("V") and not k.startswith("TV")}
                mname = layer_to_name.get(info.layer, "M2")
                seeds.append((pt.x, pt.y, mname, sh.text.string))
            it.next()
    return seeds


def _flood(regs, dbu, seeds, pad_um=0.3):
    comps = {k: pya.Region() for k in regs}
    pad = int(pad_um / dbu)
    for x, y, metal, _ in seeds:
        if metal not in regs:
            metal = "M2"
        pt = pya.Point(int(round(x / dbu)), int(round(y / dbu)))
        seed = regs[metal].interacting(
            pya.Region(pya.Box(pt.x - pad, pt.y - pad, pt.x + pad, pt.y + pad)))
        comps[metal] = comps[metal] | seed
    for _ in range(120):
        changed = False
        for a, v, b in BRIDGES:
            if v not in regs:
                continue
            for src, dst in ((a, b), (b, a)):
                vv = regs[v].interacting(comps[src])
                if vv.is_empty():
                    continue
                add = regs[dst].interacting(vv)
                new = comps[dst] | add
                if new.area() != comps[dst].area():
                    comps[dst] = new
                    changed = True
                add_s = regs[src].interacting(vv)
                new_s = comps[src] | add_s
                if new_s.area() != comps[src].area():
                    comps[src] = new_s
                    changed = True
        for k in comps:
            nxt = regs[k].interacting(comps[k])
            if nxt.area() != comps[k].area():
                comps[k] = nxt
                changed = True
        if not changed:
            break
    return comps


def _area_um2(comps, dbu):
    return sum(c.area() * dbu * dbu for c in comps.values())


def main():
    gds = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "synth_top.gds")
    ly = pya.Layout()
    ly.read(gds)
    top = ly.cell("synth_top") or ly.top_cell()
    dbu = ly.dbu
    regs = _regs(top, ly)
    gnd_seeds = _seed_texts(top, ly, GND_NAMES)
    dig_seeds = _seed_texts(top, ly, DIG_NAMES)
    cg = _flood(regs, dbu, gnd_seeds)
    cd = _flood(regs, dbu, dig_seeds)
    inter = {k: cg[k] & cd[k] for k in cg}
    inter_area = _area_um2(inter, dbu)
    ok = inter_area <= 1e-6
    summary = {
        "cell": top.name,
        "gds": gds,
        "gnd_seed_count": len(gnd_seeds),
        "gnd_dig_seed_count": len(dig_seeds),
        "gnd_metal_area_um2": round(_area_um2(cg, dbu), 3),
        "gnd_dig_metal_area_um2": round(_area_um2(cd, dbu), 3),
        "intersection_um2": round(inter_area, 6),
        "pass": ok,
        "note": ("no metal path gnd ↔ gnd_dig" if ok
                 else "METAL SHORT gnd ↔ gnd_dig"),
    }
    out_json = os.path.join(OUT, "summary_gnd_metal_check.json")
    out_txt = os.path.join(OUT, "summary_gnd_metal_check.txt")
    open(out_json, "w").write(json.dumps(summary, indent=2) + "\n")
    lines = [
        "# P2.7.8j metal-only gnd ↔ gnd_dig check [GDS/TOOL]\n",
        f"- gnd seeds: {summary['gnd_seed_count']}",
        f"- gnd_dig seeds: {summary['gnd_dig_seed_count']}",
        f"- gnd metal area: {summary['gnd_metal_area_um2']} µm²",
        f"- gnd_dig metal area: {summary['gnd_dig_metal_area_um2']} µm²",
        f"- intersection: {summary['intersection_um2']} µm²",
        f"- result: **{'PASS' if ok else 'FAIL'}** — {summary['note']}",
        "",
    ]
    open(out_txt, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)
    print("WROTE", out_txt, flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
