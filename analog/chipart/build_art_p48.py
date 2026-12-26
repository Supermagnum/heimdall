#!/usr/bin/env python3
"""Re-rasterize HEIMDALL chip art for the P4.8 TopMetal2 window.

The 91fc030 cell is 884.35 x 984.40 um. Scaling it by 0.2476 fails TM2.a and
TM2.b, so the outlines are rasterized again at the placed size. The P4.8 window
(2405.00, 1405.00)-(2624.00, 1895.00) um meets TopMetal2 supply grid on every
edge, so the cell is fitted to the window inset by TM2.b 2.00 um.
"""
from __future__ import annotations

import gzip
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)

import build_art as ba  # noqa: E402

PNG = os.path.join(OUT, "art_raster_p48.png")
CELL = "chip_art_p48"
GDS = os.path.join(OUT, "chip_art_p48.gds")

# Window from the owner P4.8 note, confirmed against chip_p48.gds.gz [GDS].
WIN = (2405.00, 1405.00, 2624.00, 1895.00)
# Window edges coincide with TopMetal2 grid edges [GDS]. TM2.b needs 2.00 um.
INSET = 2.00
# Owner size is about 219 x 244 um. The inset leaves 215.00 um of width.
TARGET_W = (WIN[2] - WIN[0]) - 2.0 * INSET
TARGET_H = 244.00


def log(msg: str) -> None:
    print(msg, flush=True)


def build_region(info, um_per_px):
    """Same morph ratios as the 91fc030 cell, scaled with the new size."""
    scale = um_per_px / 1.1500
    morph_um = 2.30 * scale
    close_um = 3.00 * scale
    reg = ba.mask_to_region(info["primary"], um_per_px)
    d_morph = max(1, int(round(morph_um * ba.DBU)))
    d_close = max(1, int(round(close_um * ba.DBU)))
    reg = reg.sized(d_morph).sized(-d_morph).sized(-d_morph).sized(d_morph)
    reg = reg.sized(d_close).sized(-d_close)
    return reg.merged(), morph_um, close_um


def fit_scale(info):
    """Pick um/px so the finished bbox width equals TARGET_W."""
    lo, hi = 0.05, 0.80
    chosen = None
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        reg, _, _ = build_region(info, mid)
        width = reg.bbox().width() / ba.DBU
        chosen = (mid, reg, width)
        if width > TARGET_W:
            hi = mid
        else:
            lo = mid
    return chosen


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(PNG):
        raise SystemExit("missing %s; rasterize graphic_outlines.svg first" % PNG)

    info = ba.mask_from_png(PNG)
    um_per_px, reg, width = fit_scale(info)
    # fit_scale keeps the last mid, which may sit a few nm over TARGET_W.
    if width > TARGET_W + 0.01:
        um_per_px *= TARGET_W / width
        reg, morph_um, close_um = build_region(info, um_per_px)
    else:
        reg, morph_um, close_um = build_region(info, um_per_px)

    bb = reg.bbox()
    # Move the cell so its bbox starts at the origin.
    reg = reg.moved(-bb.left, -bb.bottom)
    bb = reg.bbox()
    w_um = bb.width() / ba.DBU
    h_um = bb.height() / ba.DBU
    if w_um > TARGET_W + 0.02 or h_um > TARGET_H + 0.02:
        raise SystemExit("re-rasterized cell %.2f x %.2f exceeds the inset window" % (w_um, h_um))

    ok_w, n_w = ba.check_ok(reg, ba.TM2_MIN_WIDTH_UM, "width")
    ok_s, n_s = ba.check_ok(reg, ba.TM2_MIN_SPACE_UM, "space")
    metal = reg.area() / (ba.DBU * ba.DBU)
    dens = metal / (w_um * h_um)

    ba.write_gds(CELL, reg, GDS)
    ba.gzip_gds(GDS)
    os.remove(GDS)

    # Placement origin: inset window, cell centred in the free height.
    x0 = WIN[0] + INSET
    y0 = WIN[1] + INSET + 0.5 * ((WIN[3] - WIN[1]) - 2.0 * INSET - h_um)
    x1 = x0 + w_um
    y1 = y0 + h_um

    summary = os.path.join(OUT, "summary_chip_art_p48.txt")
    lines = [
        "# P4.8 chip art re-rasterize\n\n",
        "Source cell: 91fc030 chip_art, 884.35 x 984.40 um, 0.8706 mm2 [GDS]\n",
        "Scaled outlines at 0.2476 fail TM2.a and TM2.b, so the outlines were rasterized again [TOOL]\n",
        "Raster: %s (%d x %d) [TOOL]\n" % (PNG, info["w"], info["h"]),
        "Scale: %.4f um/raster-px [TOOL]\n" % um_per_px,
        "Morph close/open r=%.3f um, close r=%.3f um, scaled with the cell [HAND]\n" % (morph_um, close_um),
        "Cell: %s bbox %.2f x %.2f um, metal %.1f um2, density %.1f%% [GDS]\n"
        % (CELL, w_um, h_um, metal, 100.0 * dens),
        "TM2.a width check: %s n=%d [TOOL]\n" % ("PASS" if ok_w else "FAIL", n_w),
        "TM2.b space check: %s n=%d [TOOL]\n" % ("PASS" if ok_s else "FAIL", n_s),
        "Window: (%.2f, %.2f)-(%.2f, %.2f) um [GDS]\n" % WIN,
        "Inset: %.2f um, window edges meet the TopMetal2 grid [GDS]\n" % INSET,
        "Place: (%.2f, %.2f)-(%.2f, %.2f) um [GDS]\n" % (x0, y0, x1, y1),
        "Die cost: 0 mm2. Art sits in a free TopMetal2 window [HAND]\n",
    ]
    open(summary, "w").writelines(lines)
    print("".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
