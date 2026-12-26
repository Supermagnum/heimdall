#!/usr/bin/env python3
"""P4.7 re-place of signed synth_top blocks. Leaf GDS unchanged.

Writes synth_top_p47.gds and synth_top_p47_lvs.gds. Does not overwrite
the signed synth_top GDS. Parent routes are the P4.7 rough straps.

    python3 build_p47_synth.py
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PLACE = os.path.join(OUT, "p47_place.json")

import klayout.db as db  # noqa: E402

SYNTH_BLOCKS = (
    "vco_top", "lo_vhf_top", "lo_uhf_top", "vr_lo", "pll_analog_top",
    "pll_dig_slow", "pll_mmd23_a", "pll_mmd23_b", "pll_bandcal_rip",
)

GDS = {
    "vco_top": ("analog/vco/layout/p272c/out/vco_top.gds.gz", "vco_top"),
    "vco_top_lvs": ("analog/vco/layout/p272c/out/vco_top_lvs.gds.gz", "vco_top"),
    "lo_vhf_top": ("analog/lo/layout/p274b/out/lo_vhf_top.gds.gz", "lo_vhf_top"),
    "lo_uhf_top": ("analog/lo/layout/p274b/out/lo_uhf_top.gds.gz", "lo_uhf_top"),
    "vr_lo": ("analog/vco/layout/p27_vr_lo/out/vr_lo.gds.gz", "vr_lo"),
    "pll_analog_top": ("analog/pll/layout/p275a/out/pll_analog_top.gds.gz", "pll_analog_top"),
    "pll_dig_slow": ("analog/pll/layout/p275a/out/pll_dig_slow.gds.gz", "pll_dig_slow"),
    "pll_mmd23_a": ("analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    "pll_mmd23_b": ("analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    "pll_bandcal_rip": ("analog/pll/layout/p275a/out/pll_bandcal_rip.gds.gz", "pll_bandcal_rip"),
}


def load_gz(ly, path, hint, cell_name):
    src = db.Layout()
    if path.endswith(".gz"):
        with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as tmp:
            with gzip.open(path, "rb") as fh:
                tmp.write(fh.read())
            name = tmp.name
        src.read(name)
        os.unlink(name)
    else:
        src.read(path)
    src_top = src.cell(hint) or src.top_cell()
    cid = ly.add_cell(cell_name)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = cell_name
    return cid


def wire(top, ly, layer, x0, y0, x1, y1, width):
    hw = 0.5 * width
    if abs(y0 - y1) < 1e-6:
        top.shapes(ly.layer(layer, 0)).insert(
            db.DBox(min(x0, x1) - hw, y0 - hw, max(x0, x1) + hw, y0 + hw))
    else:
        top.shapes(ly.layer(layer, 0)).insert(
            db.DBox(x0 - hw, min(y0, y1) - hw, x0 + hw, max(y0, y1) + hw))


def route_l(top, ly, a, b, width=2.0, layer=30):
    wire(top, ly, layer, a[0], a[1], b[0], a[1], width)
    wire(top, ly, layer, b[0], a[1], b[0], b[1], width)


def centre(bb):
    return (0.5 * (bb[0] + bb[2]), 0.5 * (bb[1] + bb[3]))


def build(lvs):
    place = json.load(open(PLACE))
    ly = db.Layout()
    ly.dbu = 0.001
    top = ly.create_cell("synth_top")
    placed = {}
    for name in SYNTH_BLOCKS:
        key = "vco_top_lvs" if (lvs and name == "vco_top") else name
        rel, hint = GDS[key]
        cell_name = "vco_top" if name == "vco_top" else hint
        if ly.cell(cell_name) is None:
            load_gz(ly, os.path.join(REPO, rel), hint, cell_name)
        origin = place["origins"][name]["origin_um"]
        rot = place["origins"][name]["rot"]
        cid = ly.cell(cell_name).cell_index()
        top.insert(db.DCellInstArray(
            cid, db.DTrans(rot // 90, False, db.DVector(*origin))))
        placed[name] = place["placed"][name]

    # Rough parent straps between the re-placed blocks. These are not the
    # signed P2.7.8 routes, which were drawn for the old abutment.
    pairs = (
        ("vr_lo", "lo_vhf_top"),
        ("vr_lo", "lo_uhf_top"),
        ("vco_top", "lo_uhf_top"),
        ("vco_top", "lo_vhf_top"),
        ("vco_top", "pll_analog_top"),
        ("pll_analog_top", "pll_dig_slow"),
        ("pll_dig_slow", "pll_mmd23_a"),
        ("pll_mmd23_a", "pll_mmd23_b"),
        ("pll_mmd23_b", "pll_bandcal_rip"),
        ("pll_analog_top", "pll_bandcal_rip"),
    )
    for a, b in pairs:
        route_l(top, ly, centre(placed[a]), centre(placed[b]))

    stem = "synth_top_p47_lvs" if lvs else "synth_top_p47"
    gds = os.path.join(OUT, stem + ".gds")
    ly.write(gds)
    with open(gds, "rb") as src, gzip.open(gds + ".gz", "wb") as dst:
        shutil.copyfileobj(src, dst)
    # Keep the uncompressed LVS GDS for the extractor. Fab copy stays gzipped.
    if not lvs:
        os.remove(gds)
    bb = top.bbox().to_dtype(ly.dbu)
    print(stem, "bbox", round(bb.left, 2), round(bb.bottom, 2),
          round(bb.right, 2), round(bb.top, 2))
    return bb


def main():
    os.makedirs(OUT, exist_ok=True)
    build(False)
    build(True)


if __name__ == "__main__":
    main()
