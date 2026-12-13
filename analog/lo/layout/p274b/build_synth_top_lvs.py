#!/usr/bin/env python3
"""P2.7.8g — synth_top LVS GDS with nested pin-only island [GDS/TOOL].

Fab `synth_top.gds` embeds fab `synth_island` (EM spiral). Unique LVS must
see the pin-only island (same split as vco_top / synth_island). This
script copies the fab top, replaces the `synth_island` cell body with
`synth_island_lvs`, and writes `synth_top_lvs.gds`. Fab spiral is kept
as default `synth_top.gds` for DRC/PEX.

    python3 build_synth_top_lvs.py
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
CELL = "synth_top"
ISLAND = "synth_island"
ISLAND_LVS = os.path.join(OUT, f"{ISLAND}_lvs.gds")

sys.path[:0] = [
    HERE,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
from build_synth_top import (  # noqa: E402
    add_island_north_escapes,
    strip_nw_texts,
)


def main():
    fab_gz = os.path.join(OUT, f"{CELL}.gds.gz")
    fab_gds = os.path.join(OUT, f"{CELL}.gds")
    if not os.path.isfile(fab_gz) and not os.path.isfile(fab_gds):
        raise SystemExit(f"missing {CELL}.gds — run build_synth_top.py first")
    if not os.path.isfile(ISLAND_LVS):
        # allow .gz
        gz = ISLAND_LVS + ".gz"
        if os.path.isfile(gz):
            with gzip.open(gz, "rb") as z, open(ISLAND_LVS, "wb") as f:
                shutil.copyfileobj(z, f)
        else:
            raise SystemExit(
                f"missing {ISLAND_LVS} — run build_synth_island_lvs.py")

    # Always refresh fab snap from the current build (stale snap would
    # re-introduce old parent Via1 after a Via2 fix) [P2.7.8h].
    fab_snap_gz = os.path.join(OUT, f"{CELL}_fab.gds.gz")
    fab_snap = os.path.join(OUT, f"{CELL}_fab.gds")
    if os.path.isfile(fab_gz):
        shutil.copy2(fab_gz, fab_snap_gz)
    elif os.path.isfile(fab_gds):
        with open(fab_gds, "rb") as f, gzip.open(fab_snap_gz, "wb") as z:
            shutil.copyfileobj(f, z)
    else:
        raise SystemExit(f"missing {CELL}.gds(.gz)")
    if os.path.isfile(fab_gds):
        shutil.copy2(fab_gds, fab_snap)
    else:
        with gzip.open(fab_snap_gz, "rb") as z, open(fab_snap, "wb") as f:
            shutil.copyfileobj(z, f)

    ly = pya.Layout()
    ly.dbu = 0.001
    src_path = fab_snap if os.path.isfile(fab_snap) else fab_gds
    if src_path.endswith(".gz") or not os.path.isfile(src_path):
        with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
            with gzip.open(fab_snap_gz, "rb") as f:
                t.write(f.read())
            tmp = t.name
        ly.read(tmp)
        os.unlink(tmp)
    else:
        ly.read(src_path)

    top = ly.cell(CELL)
    if top is None:
        raise SystemExit(f"no cell {CELL}")
    isl = ly.cell(ISLAND)
    if isl is None:
        raise SystemExit(f"no cell {ISLAND} in {CELL}")

    src = pya.Layout()
    src.read(ISLAND_LVS)
    src_isl = src.cell(ISLAND) or src.top_cell()

    isl.clear()
    tmp_cid = ly.add_cell("__island_lvs_tmp__")
    ly.cell(tmp_cid).copy_tree(src_isl)
    tmp = ly.cell(tmp_cid)
    for li in ly.layer_indexes():
        isl.shapes(li).insert(tmp.shapes(li))
    for inst in tmp.each_inst():
        isl.insert(pya.CellInstArray(inst.cell_index, inst.trans))
    ly.delete_cell(tmp_cid)

    # Flat extract joins every stdcell pin text that sits on a connected
    # shape into A|A0|Q|… nets. Strip pin texts inside sg13g2_* cells;
    # keep texts on pll_dig_slow and other non-stdcell cells [P2.7.8h].
    n_strip = 0
    for c in ly.each_cell():
        if not c.name.startswith("sg13g2_"):
            continue
        for li in ly.layer_indexes():
            info = ly.get_info(li)
            if info.datatype != 25:
                continue
            shapes = c.shapes(li)
            to_del = [sh for sh in shapes.each() if sh.is_text()]
            for sh in to_del:
                shapes.erase(sh)
                n_strip += 1
    print(f"stripped {n_strip} stdcell pin texts for flat LVS extract",
          flush=True)

    # Re-apply north-face escapes on the replaced island (fab top already
    # has parent straps landing on these rim pads) [P2.7.8l].
    bb = isl.bbox().to_dtype(ly.dbu)
    if os.environ.get("SKIP_ESCAPES", "").strip() in ("1", "yes", "true"):
        faces = {}
        print("SKIP_ESCAPES=1 — no island face escapes", flush=True)
    else:
        faces = add_island_north_escapes(
            isl, ly, [bb.left, bb.bottom, bb.right, bb.top])
    n_nw = strip_nw_texts(ly)
    print(f"island_face_escapes={faces} stripped_NW_SUB={n_nw}", flush=True)

    gds = os.path.join(OUT, f"{CELL}_lvs.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)

    # Restore fab as default for DRC/PEX
    shutil.copy2(fab_snap, os.path.join(OUT, f"{CELL}.gds"))
    shutil.copy2(fab_snap_gz, os.path.join(OUT, f"{CELL}.gds.gz"))

    ly2 = pya.Layout()
    ly2.read(gds)
    em = []

    def walk(c, path):
        for inst in c.each_inst():
            p = path + "/" + inst.cell.name
            if "l2n0_em" in inst.cell.name:
                em.append(p)
            walk(inst.cell, p)

    walk(ly2.cell(CELL), CELL)

    summary = (
        "# P2.7.8g synth_top LVS GDS — nested pin-only island [GDS/TOOL]\n\n"
        f"Replaced `{ISLAND}` body with `{ISLAND}_lvs` tree.\n"
        f"Wrote `{os.path.relpath(gds, REPO)}` for unique LVS.\n"
        f"Fab spiral remains `{CELL}.gds.gz` / `{CELL}_fab.gds.gz` "
        f"(DRC/PEX).\n"
        f"l2n0_em under LVS top: {len(em)} (must be 0).\n"
    )
    open(os.path.join(OUT, "summary_synth_top_lvs.txt"), "w").write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
