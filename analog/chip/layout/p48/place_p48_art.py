#!/usr/bin/env python3
"""Place the P4.8 chip-art cell in the free TopMetal2 window."""
from __future__ import annotations

import gzip
import os
import shutil
import tempfile

import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(HERE, "out")
ART = os.path.join(ROOT, "analog", "chipart", "out", "chip_art_p48.gds.gz")
SUMMARY = os.path.join(ROOT, "analog", "chipart", "out", "summary_chip_art_p48.txt")
CHIP = os.path.join(OUT, "chip_p48.gds.gz")


def load_gz(path):
    raw = gzip.open(path, "rb").read()
    fd, name = tempfile.mkstemp(suffix=".gds")
    os.write(fd, raw)
    os.close(fd)
    ly = db.Layout()
    ly.read(name)
    os.unlink(name)
    return ly


def render(gds_path, png_path):
    import klayout.lay as lay

    view = lay.LayoutView()
    view.load_layout(gds_path, 0)
    view.max_hier()
    view.zoom_fit()
    view.save_image(png_path, 1600, 1600)


def main():
    x0 = y0 = w_um = h_um = None
    for line in open(SUMMARY):
        if line.startswith("Place:"):
            # Place: (x0, y0)-(x1, y1) um
            body = line.split(":", 1)[1]
            nums = body.replace("(", " ").replace(")", " ").replace("-", " ").replace(",", " ").split()
            x0, y0, x1, y1 = [float(v) for v in nums[:4]]
            w_um = x1 - x0
            h_um = y1 - y0
    if x0 is None:
        raise SystemExit("no Place line in %s" % SUMMARY)
    chip = load_gz(CHIP)
    top = chip.cell("chip_p48")
    # Drop a previous art instance if this script is re-run on an already placed chip.
    drop = []
    for inst in top.each_inst():
        if inst.cell.name == "chip_art_p48":
            drop.append(inst)
    for inst in drop:
        inst.delete()
    if chip.cell("chip_art_p48") is not None:
        chip.cell("chip_art_p48").delete()

    art = load_gz(ART)
    art_cell = art.cell("chip_art_p48")
    target = chip.create_cell("chip_art_p48")
    target.copy_tree(art_cell)
    # copy_tree does not copy shapes of the cell itself in every KLayout version.
    for li in art.layer_indices():
        info = art.get_info(li)
        dst = chip.layer(info)
        for shape in art_cell.shapes(li).each():
            target.shapes(dst).insert(shape)

    dbu = chip.dbu
    top.insert(
        db.CellInstArray(
            target.cell_index(),
            db.Trans(db.Vector(int(round(x0 / dbu)), int(round(y0 / dbu)))),
        )
    )
    bb = target.bbox().transformed(
        db.Trans(db.Vector(int(round(x0 / dbu)), int(round(y0 / dbu))))
    ).to_dtype(dbu)
    print(
        "placed chip_art_p48 at (%.2f, %.2f)-(%.2f, %.2f) size %.2f x %.2f"
        % (bb.left, bb.bottom, bb.right, bb.top, bb.width(), bb.height())
    )

    raw = os.path.join(OUT, "chip_p48.gds")
    chip.write(raw)
    render(raw, os.path.join(OUT, "chip_p48.png"))
    with open(raw, "rb") as src, gzip.open(CHIP, "wb") as dst:
        shutil.copyfileobj(src, dst)
    os.remove(raw)


if __name__ == "__main__":
    main()
