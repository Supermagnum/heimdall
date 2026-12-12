#!/usr/bin/env python3
"""P2.7.8 — synthesizer top: synth_island + pll_analog_top + AFE dig abutment.

PLL origin (200.000, 1860.460) keeps CP–L2n0 ≥ 250 µm Euclidean [decisions
2026-12-12]. AFE: custom TSPC GDS (pll_mmd23 ×2, pll_bandcal_rip) plus a
slow-core abstract from the LibreLane DEF outline (no GDS in the run).

    python3 build_synth_top.py
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PLL_OUT = os.path.join(REPO, "analog", "pll", "layout", "p275a", "out")
DIG_DEF = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow_gds", "final", "def", "pll_dig_slow.def")
DIG_GDS = os.path.join(PLL_OUT, "pll_dig_slow.gds.gz")
# Fall back to the CTS-only DEF if the GDS run is absent.
DIG_DEF_CTS = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow", "final", "def", "pll_dig_slow.def")
GEOM = os.path.join(REPO, "sim", "em", "lo_routes", "out", "tank_feed_geom.json")

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402

DBU = 0.001
CELL = "synth_top"
# VHF R180 bbox tops out at y≈2133.3; a PLL NE place at y=1862 overlapped
# VHF M1/Cnt (flat DRC Cnt.b/M1.b). Sit PLL north of VHF with DIG_GAP clear
# of the VHF top edge. CP–L2n0 keep-out stays well above 250 µm [GDS].
VHF_TOP_UM = 2133.330
PLL_LOCAL_BOTTOM = -3.0
DIG_GAP = 20.0
CUSTOM_GAP = 20.0
PLL_ORIGIN = (200.000, VHF_TOP_UM + DIG_GAP - PLL_LOCAL_BOTTOM)  # (200, 2156.330)


def um(x):
    return int(round(float(x) / DBU))


def load_gz(ly, path, name_hint):
    src = pya.Layout()
    if path.endswith(".gz"):
        with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
            with gzip.open(path, "rb") as f:
                t.write(f.read())
            tmp = t.name
        src.read(tmp)
        os.unlink(tmp)
    else:
        src.read(path)
    src_top = None
    for c in src.each_cell():
        if c.name == name_hint:
            src_top = c
            break
    if src_top is None:
        tops = [c for c in src.each_cell()
                if not any(True for _ in c.each_parent_inst())]
        src_top = tops[0] if tops else src.top_cell()
    cid = ly.add_cell(name_hint)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = name_hint
    return cid


def def_die_um(path):
    """Parse DIEAREA from a LEF/DEF (DBU/µm = 1000 for LibreLane IHP)."""
    txt = open(path, errors="ignore").read()
    m = re.search(
        r"DIEAREA\s*\(\s*([0-9.]+)\s+([0-9.]+)\s*\)\s*\(\s*([0-9.]+)\s+([0-9.]+)\s*\)",
        txt)
    if not m:
        raise SystemExit(f"no DIEAREA in {path}")
    x0, y0, x1, y1 = map(float, m.groups())
    # OpenROAD DEF units: 1000 DBU per µm for this flow [TOOL].
    return (x0 / 1000.0, y0 / 1000.0, x1 / 1000.0, y1 / 1000.0)


def edge_gap(a, b):
    dx = max(0.0, max(a[0] - b[2], b[0] - a[2]))
    dy = max(0.0, max(a[1] - b[3], b[1] - a[3]))
    if dx == 0.0 and dy == 0.0:
        return 0.0
    if dx == 0.0:
        return dy
    if dy == 0.0:
        return dx
    return (dx * dx + dy * dy) ** 0.5


def shift(bb, ox, oy):
    return (bb[0] + ox, bb[1] + oy, bb[2] + ox, bb[3] + oy)


def main():
    os.makedirs(OUT, exist_ok=True)
    geom = json.load(open(GEOM)) if os.path.exists(GEOM) else {}
    vco_bb = tuple(geom.get("vco_bbox_um", (200.0, 1100.0, 827.18, 1835.46)))
    vco_ox, vco_oy = geom.get("vco_origin_um", (420.78, 1115.2))

    ly = pya.Layout()
    ly.dbu = DBU
    top = ly.create_cell(CELL)

    island = load_gz(ly, os.path.join(OUT, "synth_island.gds.gz"), "synth_island")
    top.insert(pya.CellInstArray(island, pya.Trans(0, 0)))

    pll = load_gz(ly, os.path.join(PLL_OUT, "pll_analog_top.gds.gz"),
                  "pll_analog_top")
    pll_bb0 = ly.cell(pll).bbox().to_dtype(ly.dbu)
    # Origin is cell (0,0) place; pll local bbox starts at -15.3.
    top.insert(pya.CellInstArray(
        pll, pya.Trans(um(PLL_ORIGIN[0]), um(PLL_ORIGIN[1]))))
    pll_bb = (
        PLL_ORIGIN[0] + pll_bb0.left, PLL_ORIGIN[1] + pll_bb0.bottom,
        PLL_ORIGIN[0] + pll_bb0.right, PLL_ORIGIN[1] + pll_bb0.top,
    )
    # CP local from inventory / prior measure.
    cp_local = (426.0, 205.6, 826.8, 532.1)
    cp_bb = shift(cp_local, *PLL_ORIGIN)

    # L2n0 pocket (core-tank north) [GDS/HAND].
    l2_local = (-60.1, 500.0, 127.0, 713.8)
    l2_bb = shift(l2_local, vco_ox, vco_oy)
    d_cp_l2 = edge_gap(cp_bb, l2_bb)

    # AFE dig east of PLL — real LibreLane GDS when present [GDS].
    dig_def = DIG_DEF if os.path.exists(DIG_DEF) else DIG_DEF_CTS
    dig_die = def_die_um(dig_def)
    dig_w = dig_die[2] - dig_die[0]
    dig_h = dig_die[3] - dig_die[1]
    dig_ox = pll_bb[2] + DIG_GAP
    dig_oy = pll_bb[1]
    dig_note = "LibreLane DEF abstract (no GDS)"
    places = []

    def place_by_ll(cid, bb0, x_ll, y_ll, name):
        ox = x_ll - bb0.left
        oy = y_ll - bb0.bottom
        top.insert(pya.CellInstArray(cid, pya.Trans(um(ox), um(oy))))
        places.append((name, x_ll, y_ll, x_ll + bb0.width(), y_ll + bb0.height()))
        return x_ll + bb0.width()

    if os.path.exists(DIG_GDS):
        dig = load_gz(ly, DIG_GDS, "pll_dig_slow")
        dig_bb0 = ly.cell(dig).bbox().to_dtype(ly.dbu)
        place_by_ll(dig, dig_bb0, dig_ox, dig_oy, "pll_dig_slow")
        dig_bb = (dig_ox, dig_oy, dig_ox + dig_bb0.width(), dig_oy + dig_bb0.height())
        dig_w, dig_h = dig_bb0.width(), dig_bb0.height()
        dig_note = "LibreLane full-PnR GDS (p275a_pll_dig_slow_gds)"
    else:
        dig_bb = (dig_ox, dig_oy, dig_ox + dig_w, dig_oy + dig_h)
        txt = ly.layer(8, 25)
        top.shapes(txt).insert(pya.DText(
            "pll_dig_slow_abs",
            pya.DTrans(0.5 * (dig_bb[0] + dig_bb[2]),
                       0.5 * (dig_bb[1] + dig_bb[3]))))

    # Custom TSPC cells north of dig. Cell origins are not at the bbox LL
    # (negative local Y on mmd/rip) — place so real bboxes abut with
    # CUSTOM_GAP and stay clear of the PLL top [GDS].
    mmd = load_gz(ly, os.path.join(PLL_OUT, "pll_mmd23.gds.gz"), "pll_mmd23")
    rip = load_gz(ly, os.path.join(PLL_OUT, "pll_bandcal_rip.gds.gz"),
                  "pll_bandcal_rip")
    mmd_bb0 = ly.cell(mmd).bbox().to_dtype(ly.dbu)
    rip_bb0 = ly.cell(rip).bbox().to_dtype(ly.dbu)
    custom_bot = max(dig_bb[3], pll_bb[3]) + CUSTOM_GAP
    x_left = dig_ox
    x_left = place_by_ll(mmd, mmd_bb0, x_left, custom_bot, "pll_mmd23")
    x_left = place_by_ll(mmd, mmd_bb0, x_left + CUSTOM_GAP, custom_bot, "pll_mmd23")
    place_by_ll(rip, rip_bb0, x_left + CUSTOM_GAP, custom_bot, "pll_bandcal_rip")
    custom_y = custom_bot

    bb = top.bbox().to_dtype(ly.dbu)
    area = bb.width() * bb.height() * 1e-6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as zfh:
        shutil.copyfileobj(fh, zfh)

    # Leaf-sum die row (same accounting as p27-floorplan §8).
    vco_a = 0.4624
    lo_a = 1.47976
    vr_a = 0.1778
    pll_a = 0.5303
    dig_core_a = round(dig_w * dig_h * 1e-6, 5)
    dig_a = dig_core_a + 0.14971
    other = 0.90 + 0.65 + 0.340 + 0.55  # RX TX phase1l pads
    leaf_sum = vco_a + lo_a + vr_a + pll_a + dig_a + other
    with_route = leaf_sum * 1.15
    die_26 = 2.6 * 2.6
    margin = 100.0 * (1.0 - with_route / die_26)
    cluster = area
    island_area = float(geom.get("parent_area_mm2", 3.7547))

    summary = {
        "cell": CELL,
        "bbox_um": [bb.left, bb.bottom, bb.right, bb.top],
        "area_mm2": round(area, 4),
        "pll_origin_um": list(PLL_ORIGIN),
        "pll_bbox_um": list(pll_bb),
        "cp_bbox_um": list(cp_bb),
        "l2_bbox_um": list(l2_bb),
        "d_cp_l2_um": round(d_cp_l2, 2),
        "d_cp_l2_gate_um": 250.0,
        "d_cp_l2_pass": d_cp_l2 >= 250.0 - 1e-6,
        "dig_slow_bbox_um": list(dig_bb),
        "dig_slow_note": dig_note,
        "custom_places": places,
        "island_area_mm2": island_area,
        "die_tally": {
            "synth_top_cluster_mm2": round(cluster, 4),
            "other_mm2": other,
            "sum_mm2": round(leaf_sum, 4),
            "with_15pct_route_mm2": round(with_route, 4),
            "vs_2p6_margin_pct": round(margin, 1),
        },
    }
    open(os.path.join(OUT, "synth_top_place.json"), "w").write(
        json.dumps(summary, indent=2) + "\n")

    ok = "PASS" if d_cp_l2 >= 250 else "FAIL"
    open(os.path.join(OUT, "summary_build_synth_top.txt"), "w").write(
        "# P2.7.8 synth_top placement [GDS/TOOL/HAND]\n\n"
        f"Cell `{CELL}` bbox ({bb.left:.2f},{bb.bottom:.2f})–"
        f"({bb.right:.2f},{bb.top:.2f}) **{area:.4f} mm²** [GDS].\n\n"
        "## Origins\n\n"
        "| block | origin / note |\n|---|---|\n"
        "| synth_island | (0, 0) nested |\n"
        f"| pll_analog_top | **{PLL_ORIGIN}** |\n"
        f"| pll_dig_slow | ({dig_ox:.3f}, {dig_oy:.3f}) "
        f"{dig_w:.2f}×{dig_h:.2f} µm — {dig_note} |\n"
        f"| custom TSPC | y={custom_y:.3f} east of dig |\n\n"
        "## CP → L2n0 keep-out\n\n"
        f"| gap | **{d_cp_l2:.2f} µm** Euclidean | gate ≥ 250 | {ok} |\n\n"
        "## Die tally (leaf-sum §8)\n\n"
        "| row | mm² |\n|---|---:|\n"
        f"| VCO island | {vco_a:.4f} |\n"
        f"| lo_uhf+lo_vhf | {lo_a:.5f} |\n"
        f"| VR_LO | {vr_a:.4f} |\n"
        f"| pll_analog_top | {pll_a:.4f} |\n"
        f"| AFE dig (slow+custom) | {dig_a:.5f} |\n"
        f"| RX+TX+phase1l+pads | {other:.4f} |\n"
        f"| sum | {leaf_sum:.5f} |\n"
        f"| +15 % routing | {with_route:.4f} |\n"
        f"| margin vs 2.6×2.6 | **{margin:.1f} %** |\n\n"
        f"Placed `synth_top` bbox (whitespace incl.) {cluster:.4f} mm² — "
        f"not used for the die row.\n"
    )
    print(open(os.path.join(OUT, "summary_build_synth_top.txt")).read())
    print(f"wrote {gds}.gz d_cp_l2={d_cp_l2:.2f} {ok}", flush=True)
    return 0 if d_cp_l2 >= 250 else 1


if __name__ == "__main__":
    raise SystemExit(main())
