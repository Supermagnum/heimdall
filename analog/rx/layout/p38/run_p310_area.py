#!/usr/bin/env python3
"""P3.10 — RX area partition from the current GDS [GDS].

Each square micrometre of the top-cell box is assigned once, in this
order: inductor, MIM, MOS active, resistor, ring / tap, supply grid,
routing, empty. Report only. No layout is written.

Run inside the container from analog/rx/layout/p38:
  python3 -u run_p310_area.py
"""
from __future__ import annotations

import os

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SUMMARY = os.path.join(OUT, "summary_p310_area.txt")

CELLS = (
    "rx_lna",
    "rx_mixer_vhf",
    "rx_mixer_uhf",
    "rx_tia_aaf_iq",
    "rx_ctsd",
)

# IHP SG13G2 drawing layers used by the partition.
MIM = (36, 0)
ACTIV = (1, 0)
METAL = ((8, 0), (10, 0), (30, 0), (50, 0), (67, 0))
TM = ((126, 0), (134, 0))


def say(lines: list[str], text: str = "") -> None:
    print(text, flush=True)
    lines.append(text)


def region_of(ly: pya.Layout, cell: pya.Cell, layer: int, datatype: int) -> pya.Region:
    idx = ly.find_layer(layer, datatype)
    if idx is None:
        return pya.Region()
    return pya.Region(cell.begin_shapes_rec(idx))


def is_inductor(name: str) -> bool:
    return name.startswith("inductor")


def is_resistor(name: str) -> bool:
    return (
        name.startswith("rhigh")
        or name.startswith("rppd")
        or name.startswith("rx_tia_r_")
        or name.startswith("rx_mix_r")
    )


def is_tap(name: str) -> bool:
    return "tap" in name or name.startswith("ptap") or name.startswith("ntap")


def instance_region(cell: pya.Cell, pred) -> pya.Region:
    reg = pya.Region()
    for inst in cell.each_inst():
        if not pred(inst.cell.name):
            continue
        box = inst.bbox()
        reg.insert(box)
    # Nested instances are not on the top cell. Walk one level of named
    # parents that are not themselves the target class.
    for inst in cell.each_inst():
        child = inst.cell
        if pred(child.name):
            continue
        for nested in child.each_inst():
            if pred(nested.cell.name):
                reg.insert(nested.bbox().transformed(inst.trans))
            else:
                for deep in nested.cell.each_inst():
                    if pred(deep.cell.name):
                        reg.insert(
                            deep.bbox().transformed(nested.trans).transformed(inst.trans)
                        )
    return reg


def area_mm2(reg: pya.Region, dbu: float) -> float:
    return reg.area() * dbu * dbu * 1e-6


def partition(name: str) -> dict:
    path = os.path.join(OUT, f"{name}.gds")
    ly = pya.Layout()
    ly.read(path)
    cell = ly.cell(name)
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
    parts["w"] = cell.bbox().width() * dbu
    parts["h"] = cell.bbox().height() * dbu
    # Raw drawn areas, which overlap in plan view.
    parts["raw_mim"] = area_mm2(mim, dbu)
    parts["raw_mos"] = area_mm2(mos, dbu)
    parts["raw_supply"] = area_mm2(supply, dbu)
    parts["raw_route"] = area_mm2(route, dbu)
    parts["raw_inductor"] = area_mm2(inductor, dbu)
    parts["raw_resistor"] = area_mm2(resistor, dbu)
    parts["raw_tap"] = area_mm2(tap, dbu)
    return parts


def main() -> int:
    lines: list[str] = []
    say(lines, "# P3.10 RX area partition")
    say(lines, "")
    say(
        lines,
        "Each square micrometre of the top box is assigned once: inductor, "
        "MIM, MOS active, resistor, ring / tap, TopMetal supply, M1-M5 "
        "routing, empty [GDS]. Raw rows are the drawn areas before that "
        "priority, so they overlap.",
    )
    say(lines, "")
    say(
        lines,
        "| Block | box um | bbox | inductor | MIM | MOS | resistor | "
        "ring/tap | supply | routing | empty |",
    )
    say(lines, "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    results = {}
    for name in CELLS:
        p = partition(name)
        results[name] = p
        say(
            lines,
            f"| {name} | {p['w']:.2f} x {p['h']:.2f} | {p['bbox']:.4f} | "
            f"{p['inductor']:.4f} | {p['mim']:.4f} | {p['mos']:.4f} | "
            f"{p['resistor']:.4f} | {p['ring_tap']:.4f} | {p['supply']:.4f} | "
            f"{p['routing']:.4f} | {p['empty']:.4f} |",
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
    for name in CELLS:
        p = results[name]
        say(
            lines,
            f"| {name} | {p['raw_inductor']:.4f} | {p['raw_mim']:.4f} | "
            f"{p['raw_mos']:.4f} | {p['raw_resistor']:.4f} | "
            f"{p['raw_tap']:.4f} | {p['raw_supply']:.4f} | "
            f"{p['raw_route']:.4f} |",
        )
    open(SUMMARY, "w").write("\n".join(lines) + "\n")
    print(f"wrote {SUMMARY}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
