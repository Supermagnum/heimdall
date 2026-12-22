#!/usr/bin/env python3
"""P3.11 — Phase 2 block area audit and RX CTSD remeasure [GDS].

Report only. No layout is written. Each square micrometre of the top
box is assigned once, in the P3.10 order: inductor, MIM, MOS active,
resistor, ring / tap, TopMetal supply, M1-M5 routing, empty.

The realistic minimum keeps the current leaves. For a parent with
placed leaves it pulls the parent box to the leaf extent plus the
smallest measured leaf-to-edge gap, and not past the current parent
box. A leaf cell keeps its current box. rx_ctsd keeps the P3.10 pack:
leaf extent plus the 14.05 um ring inset. TopMetal over the cell adds
no bounding-box area. It does not redraw a leaf.

Run inside the container:
  python3 -u run_p311_phase2_area.py
"""
from __future__ import annotations

import os

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "out")
SUMMARY = os.path.join(OUT, "summary_p311_area.txt")

# Committed archives. The older analog/vco/layout/out/vco_top.gds.gz is
# not the P2.7.2c island used in the die tally.
BLOCKS = (
    ("lo_vhf_top", "analog/lo/layout/p274b/out/lo_vhf_top.gds.gz", "lo_vhf_top"),
    ("lo_uhf_top", "analog/lo/layout/p274b/out/lo_uhf_top.gds.gz", "lo_uhf_top"),
    ("pll_analog_top", "analog/pll/layout/p275a/out/pll_analog_top.gds.gz", "pll_analog_top"),
    ("vco_top", "analog/vco/layout/p272c/out/vco_top.gds.gz", "vco_top"),
    ("vr_lo", "analog/vco/layout/p27_vr_lo/out/vr_lo.gds.gz", "vr_lo"),
    ("pll_dig_slow", "analog/pll/layout/p275a/out/pll_dig_slow.gds.gz", "pll_dig_slow"),
    ("pll_mmd23", "analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    ("pll_bandcal_rip", "analog/pll/layout/p275a/out/pll_bandcal_rip.gds.gz", "pll_bandcal_rip"),
    ("tspc_dff", "analog/lo/layout/p274b/out/tspc_dff.gds.gz", "tspc_dff"),
    ("tspc_dff_r", "analog/lo/layout/p274b/out/tspc_dff_r.gds.gz", "tspc_dff_r"),
    ("rx_ctsd", "analog/rx/layout/p38/out/rx_ctsd.gds", "rx_ctsd"),
)

MIM = (36, 0)
ACTIV = (1, 0)
METAL = ((8, 0), (10, 0), (30, 0), (50, 0), (67, 0))
TM = ((126, 0), (134, 0))
DRAW = (
    (1, 0), (5, 0), (6, 0), (8, 0), (10, 0), (19, 0), (29, 0),
    (30, 0), (36, 0), (49, 0), (50, 0), (66, 0), (67, 0),
    (125, 0), (126, 0), (133, 0), (134, 0),
)

# Parents whose placed leaves are the content extent. Leaf cells keep
# their current box. rx_ctsd uses the P3.10 ring inset.
PARENTS = {
    "lo_vhf_top",
    "lo_uhf_top",
    "pll_analog_top",
    "vco_top",
    "vr_lo",
}
RX_CTSD_INSET_UM = 14.05


def say(lines: list[str], text: str = "") -> None:
    print(text, flush=True)
    lines.append(text)


def area_mm2(reg: pya.Region, dbu: float) -> float:
    return reg.area() * dbu * dbu * 1e-6


def region_of(ly: pya.Layout, cell: pya.Cell, layer: int, datatype: int) -> pya.Region:
    idx = ly.find_layer(layer, datatype)
    if idx is None:
        return pya.Region()
    return pya.Region(cell.begin_shapes_rec(idx))


def is_via(name: str) -> bool:
    low = name.lower()
    return low.startswith("via") or low.startswith("via_stack")


def is_inductor(name: str) -> bool:
    low = name.lower()
    return (
        low.startswith("inductor")
        or low.startswith("l2n0")
        or low.startswith("l_")
    )


def is_mim(name: str) -> bool:
    low = name.lower()
    return "mim" in low or low.startswith("cap_cmim")


def is_resistor(name: str) -> bool:
    low = name.lower()
    return (
        low.startswith("rhigh")
        or low.startswith("rppd")
        or low.startswith("rsil")
        or low.startswith("rppd")
        or low.startswith("rx_tia_r_")
        or low.startswith("rx_mix_r")
    )


def is_tap(name: str) -> bool:
    low = name.lower()
    return "tap" in low


def walk_pred(cell: pya.Cell, pred, trans: pya.Trans, reg: pya.Region) -> None:
    for inst in cell.each_inst():
        child_trans = trans * inst.trans
        if pred(inst.cell.name):
            reg.insert(inst.cell.bbox().transformed(child_trans))
        else:
            walk_pred(inst.cell, pred, child_trans, reg)


def instance_region(cell: pya.Cell, pred) -> pya.Region:
    reg = pya.Region()
    walk_pred(cell, pred, pya.Trans(), reg)
    return reg


def drawn_union(ly: pya.Layout, cell: pya.Cell) -> pya.Region:
    reg = pya.Region()
    for layer, dt in DRAW:
        reg += region_of(ly, cell, layer, dt)
    return reg


def load(path: str, top: str) -> tuple[pya.Layout, pya.Cell]:
    ly = pya.Layout()
    ly.read(path)
    cell = ly.cell(top)
    if cell is None:
        raise RuntimeError(f"{path} has no cell {top}")
    return ly, cell


def leaf_rows(cell: pya.Cell, dbu: float) -> list[tuple]:
    rows = []
    for inst in cell.each_inst():
        if is_via(inst.cell.name):
            continue
        b = inst.bbox()
        rows.append((
            inst.cell.name,
            b.left * dbu,
            b.bottom * dbu,
            b.width() * dbu,
            b.height() * dbu,
        ))
    rows.sort(key=lambda r: (r[2], r[1], r[0]))
    return rows


def partition(ly: pya.Layout, cell: pya.Cell, label: str) -> dict:
    dbu = ly.dbu
    box = pya.Region(cell.bbox())
    inductor = instance_region(cell, is_inductor) & box
    mim = region_of(ly, cell, *MIM) & box
    mos = region_of(ly, cell, *ACTIV) & box
    resistor = instance_region(cell, is_resistor) & box
    tap = instance_region(cell, is_tap) & box
    supply = pya.Region()
    for layer, dt in TM:
        supply += region_of(ly, cell, layer, dt)
    supply &= box
    route = pya.Region()
    for layer, dt in METAL:
        route += region_of(ly, cell, layer, dt)
    route &= box

    taken = pya.Region()
    parts = {}
    for key, reg in (
        ("inductor", inductor),
        ("mim", mim),
        ("mos", mos),
        ("resistor", resistor),
        ("ring_tap", tap),
        ("supply", supply),
        ("routing", route),
    ):
        piece = reg - taken
        parts[key] = area_mm2(piece, dbu)
        taken += piece
    bbox = area_mm2(box, dbu)
    parts["empty"] = bbox - area_mm2(taken, dbu)
    parts["bbox"] = bbox
    bb = cell.bbox()
    parts["w"] = bb.width() * dbu
    parts["h"] = bb.height() * dbu
    parts["left"] = bb.left * dbu
    parts["bottom"] = bb.bottom * dbu
    parts["right"] = bb.right * dbu
    parts["top"] = bb.top * dbu

    drawn = drawn_union(ly, cell) & box
    parts["drawn"] = area_mm2(drawn, dbu)
    parts["empty_vs_drawn"] = bbox - parts["drawn"]
    db = drawn.bbox()
    if drawn.is_empty():
        parts["drawn_box"] = (parts["left"], parts["bottom"], parts["right"], parts["top"])
    else:
        parts["drawn_box"] = (
            db.left * dbu, db.bottom * dbu, db.right * dbu, db.top * dbu,
        )
    dl, dbm, dr, dt = parts["drawn_box"]
    parts["drawn_box_area"] = max(0.0, (dr - dl) * (dt - dbm) * 1e-6)

    leaves = leaf_rows(cell, dbu)
    if leaves:
        ll = min(r[1] for r in leaves)
        lb = min(r[2] for r in leaves)
        lr = max(r[1] + r[3] for r in leaves)
        lt = max(r[2] + r[4] for r in leaves)
        parts["leaf_box"] = (ll, lb, lr, lt)
        parts["leaf_extent"] = (lr - ll) * (lt - lb) * 1e-6
        parts["leaf_sum"] = sum(r[3] * r[4] * 1e-6 for r in leaves)
    else:
        parts["leaf_box"] = None
        parts["leaf_extent"] = bbox
        parts["leaf_sum"] = 0.0
        ll, lb, lr, lt = parts["left"], parts["bottom"], parts["right"], parts["top"]

    if parts["leaf_box"] is None:
        gaps = (0.0, 0.0, 0.0, 0.0)
    else:
        gaps = (
            ll - parts["left"],
            lb - parts["bottom"],
            parts["right"] - lr,
            parts["top"] - lt,
        )
    parts["gaps"] = gaps
    positive = [g for g in gaps if g > 0.05]
    inset = min(positive) if positive else 0.0
    if label == "rx_ctsd":
        inset = RX_CTSD_INSET_UM
    parts["inset"] = inset

    if label in PARENTS or label == "rx_ctsd":
        # Pull each side that is wider than the inset back to the leaf
        # extent plus that inset. A side already inside the inset stays.
        rl = max(parts["left"], ll - inset)
        rb = max(parts["bottom"], lb - inset)
        rr = min(parts["right"], lr + inset)
        rt = min(parts["top"], lt + inset)
        parts["real_w"] = rr - rl
        parts["real_h"] = rt - rb
        parts["realistic"] = parts["real_w"] * parts["real_h"] * 1e-6
    else:
        parts["real_w"] = parts["w"]
        parts["real_h"] = parts["h"]
        parts["realistic"] = bbox
    parts["raw_inductor"] = area_mm2(inductor, dbu)
    parts["raw_mim"] = area_mm2(mim, dbu)
    parts["raw_mos"] = area_mm2(mos, dbu)
    parts["raw_resistor"] = area_mm2(resistor, dbu)
    parts["raw_tap"] = area_mm2(tap, dbu)
    parts["raw_supply"] = area_mm2(supply, dbu)
    parts["raw_route"] = area_mm2(route, dbu)
    parts["leaves"] = leaves
    return parts


def main() -> int:
    lines: list[str] = []
    say(lines, "# P3.11 Phase 2 block area audit")
    say(lines, "")
    say(
        lines,
        "Each square micrometre of the top box is assigned once: inductor, "
        "MIM, MOS active, resistor, ring / tap, TopMetal supply, M1-M5 "
        "routing, empty [GDS]. MOS active understates the device footprint. "
        "The drawn union is the better content measure. Archives are the "
        "committed .gds.gz files. rx_ctsd is the P3.11 rebuild.",
    )
    say(lines, "")
    say(
        lines,
        "| Block | box um | bbox | inductor | MIM | MOS | resistor | "
        "ring/tap | supply | routing | empty |",
    )
    say(lines, "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    results = {}
    for label, rel, top in BLOCKS:
        path = rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
        if label == "rx_ctsd" and not os.path.isfile(path):
            path = os.path.join(OUT, "rx_ctsd.gds")
        ly, cell = load(path, top)
        p = partition(ly, cell, label)
        p["path"] = rel
        results[label] = p
        say(
            lines,
            f"| {label} | {p['w']:.2f} x {p['h']:.2f} | {p['bbox']:.4f} | "
            f"{p['inductor']:.4f} | {p['mim']:.4f} | {p['mos']:.4f} | "
            f"{p['resistor']:.4f} | {p['ring_tap']:.4f} | {p['supply']:.4f} | "
            f"{p['routing']:.4f} | {p['empty']:.4f} |",
        )

    say(lines, "")
    say(lines, "## Drawn union, leaf extent, realistic minimum [GDS / HAND]")
    say(lines, "")
    say(
        lines,
        "Realistic minimum keeps the current leaves. A parent box is pulled "
        "to the leaf extent plus the smallest measured leaf-to-edge gap, and "
        "not past the current parent box. A leaf cell keeps its current box. "
        "rx_ctsd uses the P3.10 ring inset 14.05 um. It is a hand pack, not "
        "a new layout [HAND from GDS].",
    )
    say(lines, "")
    say(
        lines,
        "| Block | bbox | drawn | empty vs drawn | drawn box | leaf extent | "
        "leaf gaps L B R T um | inset um | realistic box um | realistic |",
    )
    say(lines, "|---|---:|---:|---:|---:|---:|---|---:|---|---:|")
    for label, _rel, _top in BLOCKS:
        p = results[label]
        g = p["gaps"]
        say(
            lines,
            f"| {label} | {p['bbox']:.4f} | {p['drawn']:.4f} | "
            f"{p['empty_vs_drawn']:.4f} | {p['drawn_box_area']:.4f} | "
            f"{p['leaf_extent']:.4f} | "
            f"{g[0]:.2f} {g[1]:.2f} {g[2]:.2f} {g[3]:.2f} | "
            f"{p['inset']:.2f} | {p['real_w']:.2f} x {p['real_h']:.2f} | "
            f"{p['realistic']:.4f} |",
        )

    say(lines, "")
    say(lines, "## Raw drawn areas, overlapping [GDS]")
    say(lines, "")
    say(
        lines,
        "| Block | inductor box | MIM | MOS active | resistor box | "
        "ring/tap box | TopMetal | M1-M5 |",
    )
    say(lines, "|---|---:|---:|---:|---:|---:|---:|---:|")
    for label, _rel, _top in BLOCKS:
        p = results[label]
        say(
            lines,
            f"| {label} | {p['raw_inductor']:.4f} | {p['raw_mim']:.4f} | "
            f"{p['raw_mos']:.4f} | {p['raw_resistor']:.4f} | "
            f"{p['raw_tap']:.4f} | {p['raw_supply']:.4f} | "
            f"{p['raw_route']:.4f} |",
        )

    say(lines, "")
    say(lines, "## Top-cell functional instances [GDS]")
    say(lines, "")
    for label, _rel, _top in BLOCKS:
        p = results[label]
        say(lines, f"### {label}")
        say(lines, "")
        say(lines, f"Archive `{p['path']}`.")
        say(lines, "")
        if not p["leaves"]:
            say(lines, "No functional instance on the top cell.")
            say(lines, "")
            continue
        say(lines, "| cell | x um | y um | w um | h um | box mm2 |")
        say(lines, "|---|---:|---:|---:|---:|---:|")
        # Digital and TSPC tops have many small instances. Summarise them.
        if label in (
            "pll_dig_slow",
            "pll_mmd23",
            "pll_bandcal_rip",
            "tspc_dff",
            "tspc_dff_r",
        ):
            say(
                lines,
                f"| functional instances |  |  |  |  | "
                f"{p['leaf_sum']:.4f} |",
            )
            say(
                lines,
                f"Instance box sum {p['leaf_sum']:.4f} mm2 over "
                f"{len(p['leaves'])} functional instances [GDS].",
            )
        else:
            for cname, x, y, w, h in p["leaves"]:
                say(
                    lines,
                    f"| {cname} | {x:.2f} | {y:.2f} | {w:.2f} | {h:.2f} | "
                    f"{w * h * 1e-6:.4f} |",
                )
        say(lines, "")

    open(SUMMARY, "w").write("\n".join(lines) + "\n")
    print(f"wrote {SUMMARY}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
