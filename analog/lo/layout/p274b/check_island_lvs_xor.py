#!/usr/bin/env python3
"""P2.7.8f — XOR fab vs LVS synth_island outside l2n0_em footprint [GDS/TOOL].

The LVS GDS may differ from fab only at the inductor. Any other XOR hit
means a real layout delta that LVS would never see.

    python3 check_island_lvs_xor.py
"""
from __future__ import annotations

import gzip
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CELL = "synth_island"

sys.path[:0] = ["/foss/pdks/ihp-sg13g2/libs.tech/klayout/python"]
import pya  # noqa: E402


def load_gds(path: str) -> pya.Layout:
    ly = pya.Layout()
    ly.dbu = 0.001
    if path.endswith(".gz"):
        with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
            t.write(gzip.open(path, "rb").read())
            tmp = t.name
        ly.read(tmp)
        os.unlink(tmp)
    else:
        ly.read(path)
    return ly


def inductor_mask(ly: pya.Layout, top: pya.Cell) -> pya.Region:
    """World-space bbox of every l2n0_em instance under top."""
    mask = pya.Region()

    def walk(c, tr):
        for inst in c.each_inst():
            wtr = tr * inst.dtrans
            if "l2n0_em" in inst.cell.name:
                bb = inst.cell.dbbox().transformed(wtr)
                # Grow a little so pin-only pads at the same site are covered
                mask.insert(bb.enlarged(2.0).to_itype(ly.dbu))
            walk(inst.cell, wtr)

    walk(top, pya.DTrans())
    return mask


def main():
    fab_path = os.path.join(OUT, f"{CELL}_fab.gds")
    if not os.path.isfile(fab_path):
        fab_path = os.path.join(OUT, f"{CELL}_fab.gds.gz")
    lvs_path = os.path.join(OUT, f"{CELL}_lvs.gds")
    if not os.path.isfile(lvs_path):
        lvs_path = os.path.join(OUT, f"{CELL}_lvs.gds.gz")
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
    print(f"l2n0_em mask area={mask_area:.1f} um2 count={mask.count()}")

    # Union of all layer infos from both layouts
    layer_keys = set()
    for ly in (fab, lvs):
        for li in ly.layer_infos():
            layer_keys.add((li.layer, li.datatype, li.name or ""))

    total_xor = 0.0
    hits = []
    for layer, datatype, name in sorted(layer_keys):
        # Skip text/label datatypes (pin texts may differ by design)
        if datatype == 25:
            continue
        fl = fab.layer(layer, datatype)
        ll = lvs.layer(layer, datatype)
        rf = pya.Region(fab_top.begin_shapes_rec(fl))
        rl = pya.Region(lvs_top.begin_shapes_rec(ll))
        # Outside inductor: subtract mask from both, then XOR
        rf_out = rf - mask
        rl_out = rl - mask
        x = rf_out ^ rl_out
        a = x.area() * dbu * dbu
        if a > 0.01:  # ignore sub-0.01 um2 numeric dust
            total_xor += a
            bb = x.bbox().to_dtype(dbu) if not x.is_empty() else None
            hits.append((layer, datatype, name, a, x.count(), bb))

    lines = [
        "# P2.7.8f XOR fab vs LVS island outside l2n0_em [GDS/TOOL]\n",
        f"fab: `{os.path.basename(fab_path)}`",
        f"lvs: `{os.path.basename(lvs_path)}`",
        f"l2n0_em mask area: {mask_area:.1f} um^2",
        f"XOR area outside mask: {total_xor:.3f} um^2",
        f"XOR layers with hits: {len(hits)}",
        "",
    ]
    if hits:
        lines.append("## Hits (must be empty)")
        for layer, datatype, name, a, n, bb in hits[:40]:
            lines.append(
                f"- {layer}/{datatype} ({name}): area={a:.3f} um2 "
                f"count={n} bbox={bb}")
        lines.append("")
        lines.append("**FAIL** — LVS GDS differs from fab outside inductor.")
        ok = False
    else:
        lines.append("**PASS** — no geometry XOR outside l2n0_em (texts ignored).")
        ok = True

    summary = os.path.join(OUT, "summary_xor_synth_island_lvs.txt")
    open(summary, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("WROTE", summary)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
