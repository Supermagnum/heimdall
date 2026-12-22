#!/usr/bin/env python3
"""P3.10 — leaf boxes, drawn union, and removable RX elements [GDS].

Report only. No layout is written.

Run inside the container from analog/rx/layout/p38:
  python3 -u run_p310_area_detail.py
"""
from __future__ import annotations

import os

import pya

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SUMMARY = os.path.join(OUT, "summary_p310_area_detail.txt")

TOPS = (
    "rx_lna",
    "rx_mixer_vhf",
    "rx_mixer_uhf",
    "rx_tia_aaf_iq",
    "rx_ctsd",
    "rx_lna_core",
    "rx_lna_att",
    "rx_tia_core",
    "rx_aaf",
    "rx_ctsd_ota",
    "rx_ctsd_cmp",
)

# Drawing layers, datatype 0. Used for the drawn-union content area.
DRAW = (
    (1, 0), (5, 0), (6, 0), (8, 0), (10, 0), (19, 0), (29, 0),
    (30, 0), (36, 0), (49, 0), (50, 0), (66, 0), (67, 0),
    (125, 0), (126, 0), (133, 0), (134, 0),
)


def say(lines: list[str], text: str = "") -> None:
    print(text, flush=True)
    lines.append(text)


def area_mm2(reg: pya.Region, dbu: float) -> float:
    return reg.area() * dbu * dbu * 1e-6


def drawn_union(ly: pya.Layout, cell: pya.Cell) -> pya.Region:
    reg = pya.Region()
    for layer, dt in DRAW:
        idx = ly.find_layer(layer, dt)
        if idx is None:
            continue
        reg += pya.Region(cell.begin_shapes_rec(idx))
    return reg


def load(name: str) -> tuple[pya.Layout, pya.Cell]:
    ly = pya.Layout()
    ly.read(os.path.join(OUT, f"{name}.gds"))
    return ly, ly.cell(name)


def main() -> int:
    lines: list[str] = []
    say(lines, "# P3.10 leaf boxes and drawn union")
    say(lines, "")
    say(
        lines,
        "Drawn union is the merged area of the drawing layers listed in "
        "the script. Empty versus drawn is the top box minus that union "
        "[GDS].",
    )
    say(lines, "")
    say(lines, "| Cell | box um | bbox mm2 | drawn mm2 | empty vs drawn |")
    say(lines, "|---|---|---:|---:|---:|")
    for name in TOPS:
        path = os.path.join(OUT, f"{name}.gds")
        if not os.path.isfile(path):
            say(lines, f"| {name} | missing | — | — | — |")
            continue
        ly, cell = load(name)
        dbu = ly.dbu
        box = pya.Region(cell.bbox())
        drawn = drawn_union(ly, cell) & box
        bbox = area_mm2(box, dbu)
        drawn_a = area_mm2(drawn, dbu)
        say(
            lines,
            f"| {name} | {cell.bbox().width() * dbu:.2f} x "
            f"{cell.bbox().height() * dbu:.2f} | {bbox:.4f} | "
            f"{drawn_a:.4f} | {bbox - drawn_a:.4f} |",
        )

    say(lines, "")
    say(lines, "## Top-cell instances [GDS]")
    say(lines, "")
    for name in ("rx_lna", "rx_mixer_vhf", "rx_mixer_uhf", "rx_tia_aaf_iq", "rx_ctsd"):
        ly, cell = load(name)
        dbu = ly.dbu
        say(lines, f"### {name}")
        say(lines, "")
        say(lines, "| inst | cell | x um | y um | w um | h um | box mm2 |")
        say(lines, "|---|---|---:|---:|---:|---:|---:|")
        rows = []
        for inst in cell.each_inst():
            b = inst.bbox()
            rows.append((
                inst.cell.name,
                b.left * dbu,
                b.bottom * dbu,
                b.width() * dbu,
                b.height() * dbu,
            ))
        rows.sort(key=lambda r: (r[2], r[1], r[0]))
        for cname, x, y, w, h in rows:
            say(
                lines,
                f"|  | {cname} | {x:.2f} | {y:.2f} | {w:.2f} | {h:.2f} | "
                f"{w * h * 1e-6:.4f} |",
            )
        say(lines, "")

    say(lines, "## LNA core devices [GDS]")
    say(lines, "")
    ly, cell = load("rx_lna_core")
    dbu = ly.dbu
    say(lines, "| cell | x um | y um | w um | h um | box mm2 |")
    say(lines, "|---|---:|---:|---:|---:|---:|")
    mim = 0.0
    res = 0.0
    ind = 0.0
    for inst in cell.each_inst():
        b = inst.bbox()
        w = b.width() * dbu
        h = b.height() * dbu
        a = w * h * 1e-6
        name = inst.cell.name
        if name.startswith("rfcmim") or "cmim" in name or name.startswith("C"):
            mim += a
        if name.startswith("rhigh") or name.startswith("rppd") or name.startswith("rx_tia_r"):
            res += a
        if name.startswith("inductor"):
            ind += a
        if (
            name.startswith("inductor")
            or name.startswith("rfcmim")
            or "mim" in name
            or b.width() * dbu > 40
        ):
            say(
                lines,
                f"| {name} | {b.left * dbu:.2f} | {b.bottom * dbu:.2f} | "
                f"{w:.2f} | {h:.2f} | {a:.4f} |",
            )
    say(lines, "")
    say(lines, f"LNA core inductor instance boxes sum {ind:.4f} mm2 [GDS].")
    say(lines, f"LNA core MIM-like instance boxes sum {mim:.4f} mm2 [GDS].")
    say(lines, f"LNA core resistor instance boxes sum {res:.4f} mm2 [GDS].")

    # Servo resistor boxes: rhigh instances inside the core, walked one level.
    servo = pya.Region()
    n_r = 0
    for inst in cell.each_inst():
        if inst.cell.name.startswith("rhigh") or inst.cell.name.startswith("rppd"):
            servo.insert(inst.bbox())
            n_r += 1
        for nested in inst.cell.each_inst():
            if nested.cell.name.startswith("rhigh") or nested.cell.name.startswith("rppd"):
                servo.insert(nested.bbox().transformed(inst.trans))
                n_r += 1
    say(
        lines,
        f"LNA core resistor instances counted {n_r}, merged box area "
        f"{area_mm2(servo, dbu):.4f} mm2 [GDS].",
    )

    open(SUMMARY, "w").write("\n".join(lines) + "\n")
    print(f"wrote {SUMMARY}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
