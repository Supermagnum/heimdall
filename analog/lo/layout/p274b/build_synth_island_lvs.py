#!/usr/bin/env python3
"""P2.7.8e — synth_island LVS GDS with pin-only inductor [GDS/TOOL].

Fab `synth_island.gds` embeds `vco_top.gds` (EM spiral). The spiral is a
DC short of tp/tn/ct — correct on silicon, but unique LVS must see the
pin-only inductor (same method as vco_top_lvs). This script copies the
joined island, swaps the `vco_top` cell body for `vco_top_lvs`, and
refreshes the default LVS GDS. Fab spiral is preserved as `_fab`.

    python3 build_synth_island_lvs.py
"""
from __future__ import annotations

import gzip
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
VCO_LVS = os.path.join(
    REPO, "analog", "vco", "layout", "p272c", "out", "vco_top_lvs.gds")
CELL = "synth_island"

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402


def main():
    fab = os.path.join(OUT, f"{CELL}.gds.gz")
    if not os.path.isfile(fab):
        raise SystemExit(f"missing {fab} — run tank_feed + join first")
    if not os.path.isfile(VCO_LVS):
        raise SystemExit(f"missing {VCO_LVS}")

    # Preserve fab spiral once (first call snapshots current fab island)
    fab_gz = os.path.join(OUT, f"{CELL}_fab.gds.gz")
    fab_gds = os.path.join(OUT, f"{CELL}_fab.gds")
    if not os.path.isfile(fab_gz):
        shutil.copy2(fab, fab_gz)
    if not os.path.isfile(fab_gds):
        with gzip.open(fab_gz, "rb") as z, open(fab_gds, "wb") as f:
            shutil.copyfileobj(z, f)

    ly = pya.Layout()
    ly.dbu = 0.001
    # Always start from fab spiral GDS
    with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
        with gzip.open(fab_gz, "rb") as f:
            t.write(f.read())
        tmp = t.name
    ly.read(tmp)
    os.unlink(tmp)
    top = ly.cell(CELL)
    if top is None:
        raise SystemExit(f"no cell {CELL}")

    vco_cell = ly.cell("vco_top")
    if vco_cell is None:
        raise SystemExit("no cell vco_top in island")

    # Replace vco_top body with pin-only LVS tree [GDS]
    src = pya.Layout()
    src.read(VCO_LVS)
    src_vco = None
    for c in src.each_cell():
        if c.name == "vco_top":
            src_vco = c
            break
    if src_vco is None:
        src_vco = src.top_cell()

    # Clear existing vco_top (instances + shapes) then copy LVS tree
    vco_cell.clear()
    # copy_tree into empty cell: use temporary then move children
    tmp_cid = ly.add_cell("__vco_lvs_tmp__")
    ly.cell(tmp_cid).copy_tree(src_vco)
    tmp_cell = ly.cell(tmp_cid)
    # Move shapes
    for li in ly.layer_indexes():
        vco_cell.shapes(li).insert(tmp_cell.shapes(li))
    # Move child instances (preserve hierarchy under vco_top)
    for inst in tmp_cell.each_inst():
        vco_cell.insert(pya.CellInstArray(inst.cell_index, inst.trans))
    ly.delete_cell(tmp_cid)

    gds = os.path.join(OUT, f"{CELL}_lvs.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)

    # Restore fab as default synth_island.gds (DRC / die / PEX).
    # LVS prove uses synth_island_lvs.gds (same split as vco_top) [TOOL].
    shutil.copy2(fab_gds, os.path.join(OUT, f"{CELL}.gds"))
    shutil.copy2(fab_gz, os.path.join(OUT, f"{CELL}.gds.gz"))

    ly2 = pya.Layout()
    ly2.read(gds)
    em_under = []

    def walk(c, path):
        for inst in c.each_inst():
            p = path + "/" + inst.cell.name
            if "l2n0_em" in inst.cell.name:
                em_under.append(p)
            walk(inst.cell, p)

    walk(ly2.cell(CELL), CELL)

    summary = (
        "# P2.7.8e synth_island LVS GDS — pin-only inductor [GDS/TOOL]\n\n"
        "Replaced `vco_top` cell body with pin-only `vco_top_lvs` tree.\n"
        f"Wrote `{os.path.relpath(gds, REPO)}` for unique LVS.\n"
        f"Fab spiral remains `synth_island.gds.gz` / "
        f"`synth_island_fab.gds.gz` (DRC/PEX).\n"
        f"l2n0_em instances under LVS island: {len(em_under)} "
        f"(must be 0).\n"
        "ct|tn|tp DC short through spiral is expected on fab; LVS view "
        "matches vco_top unique method.\n"
    )
    open(os.path.join(OUT, "summary_synth_island_lvs.txt"), "w").write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
