#!/usr/bin/env python3
"""P3.8g — XOR fab vs LVS rx_lna_core outside inductor3 footprint [GDS/TOOL].

Pin-only LVS GDS may differ from fab only at Ls (inductor3). Any other XOR
hit means a real layout delta that LVS would never see.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CELL = "rx_lna_core"

sys.path[:0] = ["/foss/pdks/ihp-sg13g2/libs.tech/klayout/python"]
import pya  # noqa: E402


def load_gds(path: str) -> pya.Layout:
    ly = pya.Layout()
    ly.dbu = 0.001
    ly.read(path)
    return ly


def inductor_mask(ly: pya.Layout, top: pya.Cell) -> pya.Region:
    """World-space bbox of every inductor3 instance under top."""
    mask = pya.Region()

    def walk(c, tr):
        for inst in c.each_inst():
            wtr = tr * inst.dtrans
            name = inst.cell.name or ""
            if "inductor3" in name:
                bb = inst.cell.dbbox().transformed(wtr)
                # LVS TM2 pads are 8×8 µm at LA/LC (can sit just outside
                # the spiral bbox) — grow enough to cover them [P3.8g].
                mask.insert(bb.enlarged(8.0).to_itype(ly.dbu))
            walk(inst.cell, wtr)

    walk(top, pya.DTrans())
    return mask


def main() -> None:
    fab_path = os.path.join(OUT, f"{CELL}.gds")
    lvs_path = os.path.join(OUT, f"{CELL}_lvs.gds")
    if not os.path.isfile(fab_path) or not os.path.isfile(lvs_path):
        raise SystemExit(f"need fab+lvs GDS; got {fab_path!r} {lvs_path!r}")

    fab = load_gds(fab_path)
    lvs = load_gds(lvs_path)
    fab_top = fab.cell(CELL)
    lvs_top = lvs.cell(CELL)
    if fab_top is None or lvs_top is None:
        raise SystemExit(f"missing top cell {CELL}")

    mask = inductor_mask(fab, fab_top)
    dbu = fab.dbu
    mask_area = mask.area() * dbu * dbu
    print(f"inductor3 mask area={mask_area:.1f} um2 count={mask.count()}")

    layer_keys = set()
    for ly in (fab, lvs):
        for li in ly.layer_infos():
            layer_keys.add((li.layer, li.datatype, li.name or ""))

    total_xor = 0.0
    hits = []
    for layer, datatype, name in sorted(layer_keys):
        if datatype == 25:
            continue
        fl = fab.layer(layer, datatype)
        ll = lvs.layer(layer, datatype)
        rf = pya.Region(fab_top.begin_shapes_rec(fl))
        rl = pya.Region(lvs_top.begin_shapes_rec(ll))
        x = (rf - mask) ^ (rl - mask)
        a = x.area() * dbu * dbu
        if a > 0.01:
            total_xor += a
            bb = x.bbox().to_dtype(dbu) if not x.is_empty() else None
            hits.append((layer, datatype, name, a, x.count(), bb))

    lines = [
        "# P3.8g XOR fab vs LVS core outside inductor3 [GDS/TOOL]\n",
        f"fab: `{os.path.basename(fab_path)}`",
        f"lvs: `{os.path.basename(lvs_path)}`",
        f"inductor3 mask area: {mask_area:.1f} um^2",
        f"XOR area outside mask: {total_xor:.3f} um^2",
        f"XOR layers with hits: {len(hits)}",
        "",
    ]
    ok = total_xor <= 0.01
    if hits:
        lines.append("## Hits (must be empty)")
        for layer, datatype, name, a, n, bb in hits[:40]:
            lines.append(
                f"- {layer}/{datatype} ({name}): area={a:.3f} um2 "
                f"count={n} bbox={bb}")
        lines.append("")
        lines.append("**FAIL** — LVS GDS differs from fab outside inductor.")
    else:
        lines.append("**PASS** — XOR empty outside inductor3 footprint.")

    summary = os.path.join(OUT, "summary_xor_rx_lna_core.txt")
    open(summary, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {summary}")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
