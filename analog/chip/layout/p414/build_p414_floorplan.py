#!/usr/bin/env python3
"""P4.14 top-down floorplan. Fixed-shape blocks first, then target outlines.

Signed leaf GDS cells stay unchanged. Flexible blocks are drawn as target
outlines. The route is not rebuilt. Re-layout is not started.

    python3 build_p414_floorplan.py
"""
from __future__ import annotations

import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
P412 = os.path.abspath(os.path.join(HERE, "..", "p412"))
sys.path.insert(0, P412)

import klayout.db as db  # noqa: E402
import build_p412_floorplan as p412  # noqa: E402

DIE = 2800.0
SPACING = 8.0
CELL = "chip_p414"
HAND_LAYER = 189
TEXT_LAYER = 63
ESD_LAYER = 134
RF_NEAR_UM = 50.0
FLOOR_UM2 = 7.448e6
PHASE_AREA = 582.77 * 582.77
DAC_AREA = 506100.0
MOD_AREA = 171100.0

# Fixed-shape seats. Rotation only. Lower-left corner in um.
FIXED = {
    "rx_mixer_vhf": (182.0, 182.0, 0),
    "lo_vhf_top": (695.98, 182.0, 180),
    "rx_lna": (1979.0, 1382.0, 270),
    "pll_mmd23_a": (642.0, 2.0, 0),
    "pll_mmd23_b": (1142.0, 2.0, 0),
    "rx_mixer_uhf": (182.0, 958.0, 0),
    "lo_uhf_top": (218.2675, 1229.0, 0),
    "pll_analog_top": (816.1525, 958.0, 90),
    "vco_top": (618.0, 1954.0, 90),
    "pll_bandcal_rip": (1642.0, 2.0, 0),
    "pll_dig_slow": (2.0, 2213.0, 0),
    "vr_lo": (1362.0, 2110.0, 0),
}

# Target outlines and HAND rectangles. Area stays at or above the block area.
OUTLINES = {
    "tx_mod_vhf": (182.0, 474.51, 675.98, 767.02),
    "pa_driver": (386.0, 2514.0, 609.61, 2737.61),
    "tx_uhf_mod": (569.3325, 1229.0, 808.1525, 1945.45),
    "rx_tia_aaf_iq": (1363.26, 958.0, 1971.0, 2099.0),
    "tx_dac_filter": (2197.0, 142.0, 2612.0, 1362.0),
    "ldo_vr_ana1": (2.0, 776.0, 202.0, 901.0),
    "ldo_vr_ana2": (212.0, 776.0, 412.0, 901.0),
    "ldo_vr_dig": (386.0, 2.0, 546.0, 127.0),
    "ldo_vr_pa": (2624.0, 668.0, 2784.0, 793.0),
    "bandgap": (2570.0, 2.0, 2690.0, 122.0),
    "por": (950.0, 2.0, 1030.0, 82.0),
    "level_shift": (644.0, 74.0, 824.0, 154.0),
    "esd_vr_ana1": (1448.0, 2.0, 1504.0, 38.0),
    "esd_vr_ana2": (1448.0, 50.0, 1504.0, 86.0),
    "esd_vr_dig": (836.0, 74.0, 892.0, 110.0),
    "esd_vr_pa": (1142.0, 74.0, 1198.0, 110.0),
}

NEED_AREA = {
    "tx_mod_vhf": None,
    "pa_driver": 223.61 * 223.61,
    "tx_uhf_mod": MOD_AREA,
    "rx_tia_aaf_iq": None,
    "tx_dac_filter": DAC_AREA,
    "ldo_vr_ana1": 25000.0,
    "ldo_vr_ana2": 25000.0,
    "ldo_vr_dig": 20000.0,
    "ldo_vr_pa": 20000.0,
    "bandgap": 14400.0,
    "por": 6400.0,
    "level_shift": 14400.0,
    "esd_vr_ana1": 1968.0,
    "esd_vr_ana2": 1968.0,
    "esd_vr_dig": 1968.0,
    "esd_vr_pa": 1968.0,
}

ABUT = {("rx_mixer_vhf", "tx_mod_vhf"), ("tx_mod_vhf", "rx_mixer_vhf")}


def gap(a, b):
    return p412.edge_gap(a, b)


def area_of(bb):
    return (bb[2] - bb[0]) * (bb[3] - bb[1])


def aspect_of(bb):
    w = bb[2] - bb[0]
    h = bb[3] - bb[1]
    return max(w, h) / min(w, h)


def pad_hit(bb, pads):
    for p in pads:
        if p412.overlap_area(bb, p) > 0.01:
            return True
    return False


def xform_point(x, y, rot):
    if rot == 0:
        return x, y
    if rot == 90:
        return -y, x
    if rot == 180:
        return -x, -y
    if rot == 270:
        return y, -x
    raise ValueError(rot)


def xform_box(bb, rot, origin):
    corners = []
    for x, y in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])):
        px, py = xform_point(x, y, rot)
        corners.append((px + origin[0], py + origin[1]))
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    return min(xs), min(ys), max(xs), max(ys)


def lna_pins(ly, cell):
    pins = []
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        if info.layer != 10 or info.datatype != 25:
            continue
        for it in cell.begin_shapes_rec(li):
            sh = it.shape()
            if sh.is_text() and sh.text.string == "rf_in":
                pins.append((sh.text.x * ly.dbu, sh.text.y * ly.dbu))
    return pins


def free_rects(pads, placed, step=2.0):
    import numpy as np
    n = int(DIE / step)
    free = np.ones((n, n), dtype=np.uint8)
    def paint(bb, halo=0.0):
        x0 = max(0, int(math.floor((bb[0] - halo) / step)))
        y0 = max(0, int(math.floor((bb[1] - halo) / step)))
        x1 = min(n, int(math.ceil((bb[2] + halo) / step)))
        y1 = min(n, int(math.ceil((bb[3] + halo) / step)))
        free[y0:y1, x0:x1] = 0
    for p in pads:
        paint(p)
    for bb in placed.values():
        paint(bb, SPACING)
    free[:1, :] = 0
    free[-1:, :] = 0
    free[:, :1] = 0
    free[:, -1:] = 0
    height = np.zeros(n, dtype=np.int32)
    best = (0.0, None)
    found = []
    for y in range(n):
        height = np.where(free[y], height + 1, 0)
        stack = []
        for x in range(n + 1):
            h = int(height[x]) if x < n else 0
            start = x
            while stack and stack[-1][1] > h:
                sx, sh = stack.pop()
                w = (x - sx) * step
                hh = sh * step
                a = w * hh
                bb = (sx * step, (y - sh + 1) * step, x * step, (y + 1) * step)
                if a > best[0]:
                    best = (a, bb)
                if min(w, hh) >= 330.0 and a >= 300000.0:
                    found.append((a, bb, w, hh))
                start = sx
            stack.append((start, h))
    found.sort(reverse=True)
    return best, found[:8], int(free.sum()) * step * step


def outline_fits(need, min_side, placed, pads, l2, clear_l2):
    """Scan target rectangles. A miss is reported, not filled by a seat."""
    hits = 0
    first = None
    step = 8.0
    side = min_side
    while side <= min_side * 3.0 + 1e-6:
        other = need / side
        if other + 1e-6 < min_side:
            side += 4.0
            continue
        if max(side, other) / min(side, other) > 3.0 + 1e-6:
            side += 4.0
            continue
        for w, h in ((side, other), (other, side)):
            x = 2.0
            while x + w <= 2798.0 + 1e-6:
                y = 2.0
                while y + h <= 2798.0 + 1e-6:
                    bb = (x, y, x + w, y + h)
                    ok = not pad_hit(bb, pads)
                    if ok:
                        for ob in placed.values():
                            if gap(bb, ob) + 1e-6 < SPACING:
                                ok = False
                                break
                    if ok and clear_l2 and l2 is not None and gap(bb, l2) + 1e-6 < 250.0:
                        ok = False
                    if ok:
                        hits += 1
                        if first is None:
                            first = bb
                        y += step
                        continue
                    y += step
                x += step
        side += 4.0
        if hits:
            break
    return hits, first


def build():
    os.makedirs(OUT, exist_ok=True)
    ly = db.Layout()
    ly.dbu = 0.001
    top = ly.create_cell(CELL)
    io = db.Layout()
    io.read(p412.IO_GDS)
    pads, _gap = p412.place_pads(top, ly, io)
    pad_boxes = [tuple(rec["bbox"]) for rec in pads]
    pad_region = db.Region()
    for bb in pad_boxes:
        pad_region.insert(db.DBox(*bb).to_itype(ly.dbu))
    pad_region.merge()
    pad_um2 = pad_region.area() * ly.dbu * ly.dbu

    loaded = {}
    origins = {}
    placed = {}
    rot_of = {}
    for name, (x, y, rot) in FIXED.items():
        rel, hint = p412.GDS[name]
        if hint not in loaded:
            loaded[hint] = p412.load_gz(ly, os.path.join(REPO, rel), hint)
        bb, origin = p412.place_cell(top, ly, loaded[hint], rot, x, y)
        placed[name] = bb
        rot_of[name] = rot
        origins[name] = {"origin_um": origin, "rot": rot, "bbox_um": bb}

    for name, bb in OUTLINES.items():
        p412.rect(top, ly, HAND_LAYER, bb[0], bb[1], bb[2], bb[3])
        top.shapes(ly.layer(TEXT_LAYER, 0)).insert(
            db.DText(name, db.DTrans(0.5 * (bb[0] + bb[2]), 0.5 * (bb[1] + bb[3]))))
        placed[name] = bb
        rot_of[name] = 0
        origins[name] = {"origin_um": (bb[0], bb[1]), "rot": 0,
                         "bbox_um": bb, "outline": True}

    ring = p412.PAD_DEPTH + 4.0
    bus = [
        (ring, ring, DIE - ring, ring + 8.0),
        (ring, DIE - ring - 8.0, DIE - ring, DIE - ring),
        (ring, ring, ring + 8.0, DIE - ring),
        (DIE - ring - 8.0, ring, DIE - ring, DIE - ring),
    ]
    for box in bus:
        p412.rect(top, ly, ESD_LAYER, *box)

    pad_hits = []
    for name, bb in placed.items():
        if pad_hit(bb, pad_boxes):
            pad_hits.append(name)
    spacing_fail = []
    names = sorted(placed)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in ABUT:
                continue
            g = gap(placed[a], placed[b])
            if g + 1e-6 < SPACING:
                spacing_fail.append((a, b, g))

    lna = ly.cell("rx_lna")
    pins = lna_pins(ly, lna)
    origin = origins["rx_lna"]["origin_um"]
    rf_pad = next(rec for rec in pads if rec["name"] == "RF_IN")
    pad_bb = rf_pad["bbox"]
    pin_rows = []
    for px, py in pins:
        qx, qy = xform_point(px, py, 270)
        pin_rows.append((qx + origin[0], qy + origin[1]))
    facing = [p for p in pin_rows if pad_bb[0] - 1.0 <= p[0] <= pad_bb[2] + 1.0]
    if not facing:
        raise SystemExit("no rf_in pin sits over the RF_IN pad")
    pin = min(facing, key=lambda p: abs(pad_bb[1] - p[1]))
    rf_dist = pad_bb[1] - pin[1]

    vox, voy = origins["vco_top"]["origin_um"]
    l2 = xform_box((-60.10, 500.0, 127.0, 713.8), 90, (vox, voy))
    pox, poy = origins["pll_analog_top"]["origin_um"]
    cp = xform_box((426.0, 205.6, 826.8, 532.1), 90, (pox, poy))
    d_cp = gap(cp, l2)

    for name in ("rx_tia_aaf_iq", "rx_ctsd_i"):
        rel, hint = p412.GDS[name]
        if hint not in loaded:
            loaded[hint] = p412.load_gz(ly, os.path.join(REPO, rel), hint)
    tia_need = area_of_cell(ly, "rx_tia_aaf_iq")
    cts_need = area_of_cell(ly, "rx_ctsd")
    NEED_AREA["rx_tia_aaf_iq"] = tia_need
    NEED_AREA["tx_mod_vhf"] = area_of(placed["rx_mixer_vhf"])

    outline_fail = []
    for name, need in NEED_AREA.items():
        bb = placed[name]
        if area_of(bb) + 1e-3 < need:
            outline_fail.append((name, "area", area_of(bb), need))
        if name != "tx_mod_vhf" and aspect_of(bb) > 3.0 + 1e-6:
            outline_fail.append((name, "aspect", aspect_of(bb), 3.0))

    best, large, free_um2 = free_rects(pad_boxes, placed)
    cts_hits, cts_first = outline_fits(
        cts_need, math.sqrt(cts_need / 3.0), placed, pad_boxes, l2, False)
    phase_hits, phase_first = outline_fits(
        PHASE_AREA, math.sqrt(PHASE_AREA / 3.0), placed, pad_boxes, l2, True)

    uhf_gap = placed["lo_uhf_top"][1] - placed["rx_mixer_uhf"][3]
    uhf_on = (min(placed["rx_mixer_uhf"][2], placed["lo_uhf_top"][2])
              - max(placed["rx_mixer_uhf"][0], placed["lo_uhf_top"][0]) > 1.0)
    d28 = {}
    for name in ("rx_mixer_vhf", "tx_mod_vhf"):
        m = placed[name]
        vhf = placed["lo_vhf_top"]
        d28[name] = {
            "gap_um": vhf[0] - m[2],
            "on_face": m[1] >= vhf[1] - 0.05 and m[3] <= vhf[3] + 0.05,
        }
    mod_gap = gap(placed["tx_uhf_mod"], placed["lo_uhf_top"])
    mod_on = (min(placed["tx_uhf_mod"][3], placed["lo_uhf_top"][3])
              - max(placed["tx_uhf_mod"][1], placed["lo_uhf_top"][1]) > 1.0)

    block_um2 = sum(area_of(bb) for bb in placed.values())
    missing_um2 = 2.0 * cts_need + PHASE_AREA
    occupied_placed = block_um2 + pad_um2
    margin = 100.0 * (1.0 - occupied_placed / (DIE * DIE))

    window = p412.tm2_window(ly, top)
    tm1_in_window = None
    if window is not None:
        tm1 = db.Region(top.begin_shapes_rec(ly.layer(126, 0)))
        box = db.Region(db.DBox(*window).to_itype(ly.dbu))
        hit = tm1 & box
        hit.merge()
        tm1_in_window = hit.area() * ly.dbu * ly.dbu

    raw = os.path.join(OUT, "chip_p414.gds")
    ly.write(raw)
    with open(raw, "rb") as src, gzip.open(raw + ".gz", "wb") as dst:
        dst.write(src.read())
    os.remove(raw)
    png = os.path.join(OUT, "chip_p414.png")
    p412.render_png(os.path.join(OUT, "chip_p414.gds.gz"), png)

    rows = []
    for name in sorted(placed):
        bb = placed[name]
        rows.append({
            "name": name,
            "bbox_um": [round(v, 4) for v in bb],
            "rot": rot_of[name],
            "w_um": round(bb[2] - bb[0], 4),
            "h_um": round(bb[3] - bb[1], 4),
            "area_um2": round(area_of(bb), 2),
            "aspect": round(aspect_of(bb), 3),
            "kind": "outline" if name in OUTLINES else "fixed",
        })

    place = {
        "die_um": DIE,
        "pads": pads,
        "placed": {k: list(v) for k, v in placed.items()},
        "rows": rows,
        "unplaced": ["rx_ctsd_i", "rx_ctsd_q", "phase1l"],
        "pad_um2": pad_um2,
        "block_um2": block_um2,
        "missing_um2": missing_um2,
        "occupied_placed_um2": occupied_placed,
        "channel": "not rebuilt",
        "rf_pin_um": [pin[0], pin[1]],
        "rf_dist_um": rf_dist,
        "l2_bbox_um": list(l2),
        "cp_bbox_um": list(cp),
        "d_cp_l2_um": d_cp,
        "d28": d28,
        "uhf_gap_um": uhf_gap,
        "uhf_on_face": uhf_on,
        "tx_uhf_mod_gap_um": mod_gap,
        "tx_uhf_mod_on_face": mod_on,
        "pad_hits": pad_hits,
        "spacing_fail": spacing_fail,
        "outline_fail": outline_fail,
        "largest_free": None if best[1] is None else {
            "area_um2": best[0], "bbox_um": list(best[1])},
        "large_free": [
            {"area_um2": a, "bbox_um": list(bb), "w_um": w, "h_um": h}
            for a, bb, w, h in large
        ],
        "free_um2": free_um2,
        "cts_hits": cts_hits,
        "cts_first": None if cts_first is None else list(cts_first),
        "phase_hits": phase_hits,
        "phase_first": None if phase_first is None else list(phase_first),
        "tm2_window_um": None if window is None else list(window),
        "tia_need_um2": tia_need,
        "cts_need_um2": cts_need,
        "phase_need_um2": PHASE_AREA,
    }
    with open(os.path.join(OUT, "p414_place.json"), "w") as fh:
        json.dump(place, fh, indent=2)
    hand = {"regions": {}}
    for name, bb in OUTLINES.items():
        hand["regions"][name] = {
            "rects": [list(bb)],
            "bbox": list(bb),
            "area_um2": area_of(bb),
            "need_um2": NEED_AREA[name],
            "aspect": aspect_of(bb),
            "kind": "rectangle",
        }
    with open(os.path.join(OUT, "p414_hand.json"), "w") as fh:
        json.dump(hand, fh, indent=2)

    lines = []
    lines.append("# P4.14 top-down floorplan with target outlines\n\n")
    lines.append("Die 2800 x 2800 um. Signed leaf GDS unchanged. "
                 "Pad cells from sg13g2_io, PDK a49358cc [GDS].\n")
    lines.append("Pads sit only at the 32 SX1255 pin sites. "
                 "No filler ring and no corner cells.\n")
    lines.append("The exhaustive seat search was not rerun. "
                 "The route channel was not rebuilt. "
                 "No re-layout, synth_top LVS or spur check was started.\n\n")
    lines.append("## Closest plan [GDS / HAND]\n\n")
    lines.append("Fixed-shape blocks are seated with rotation only. "
                 "rx_tia_aaf_iq, tx_dac_filter, tx_uhf_mod and the small HAND "
                 "blocks are target rectangles. "
                 "rx_ctsd_i, rx_ctsd_q and phase1l have no legal outline "
                 "on this plan.\n\n")
    lines.append("| block | x0 | y0 | x1 | y1 | rot | w | h | area um2 | aspect | kind |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n")
    for row in rows:
        bb = row["bbox_um"]
        lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %d | %.2f | %.2f | %.1f | %.2f | %s |\n" % (
            row["name"], bb[0], bb[1], bb[2], bb[3], row["rot"],
            row["w_um"], row["h_um"], row["area_um2"], row["aspect"], row["kind"]))
    lines.append("\nUnplaced: rx_ctsd_i, rx_ctsd_q, phase1l.\n")
    lines.append("Pad collisions: %s\n" % ("none" if not pad_hits else ", ".join(pad_hits)))
    lines.append("Spacing failures: %s\n" % (
        "none" if not spacing_fail else str(spacing_fail)))
    lines.append("Outline failures: %s\n\n" % (
        "none" if not outline_fail else str(outline_fail)))
    lines.append("## Keep-outs [GDS]\n\n")
    lines.append("- rf_in pin (%.3f, %.3f), distance to RF_IN pad inner edge %.2f um, gate %.0f um\n" % (
        pin[0], pin[1], rf_dist, RF_NEAR_UM))
    lines.append("- D28 rx_mixer_vhf gap %.2f um, on face %s\n" % (
        d28["rx_mixer_vhf"]["gap_um"], d28["rx_mixer_vhf"]["on_face"]))
    lines.append("- D28 tx_mod_vhf gap %.2f um, on face %s\n" % (
        d28["tx_mod_vhf"]["gap_um"], d28["tx_mod_vhf"]["on_face"]))
    lines.append("- rx_mixer_uhf south-face gap %.2f um, on face %s\n" % (uhf_gap, uhf_on))
    lines.append("- tx_uhf_mod to lo_uhf_top %.2f um, beside the LO face %s\n" % (
        mod_gap, mod_on))
    lines.append("- CP to L2n0 %.2f um, gate 250 um, %s\n" % (
        d_cp, "PASS" if d_cp >= 250.0 else "FAIL"))
    lines.append("- L2n0 pocket (%.2f, %.2f)-(%.2f, %.2f)\n" % l2)
    lines.append("- CP box (%.2f, %.2f)-(%.2f, %.2f)\n" % cp)
    lines.append("- phase1l to L2n0 not checked. phase1l has no outline on this plan.\n\n")
    lines.append("## Miss [GDS / HAND]\n\n")
    if best[1] is None:
        lines.append("Largest free rectangle: none.\n")
    else:
        lines.append("Largest free rectangle %.0f x %.0f um, %.0f um2, at (%.0f, %.0f)-(%.0f, %.0f). "
                     "The short side is below the rx_ctsd minimum side of 334 um.\n" % (
                         best[1][2] - best[1][0], best[1][3] - best[1][1], best[0],
                         best[1][0], best[1][1], best[1][2], best[1][3]))
    lines.append("rx_ctsd current area %.1f um2. Legal identical outline seats: %d.\n" % (
        cts_need, cts_hits))
    lines.append("phase1l current area %.1f um2. Legal outline seats at least 250 um from L2n0: %d.\n" % (
        PHASE_AREA, phase_hits))
    lines.append("Free area after 8 um halos, pads and placed rectangles: %.1f um2.\n\n" % free_um2)
    lines.append("## Die margin [GDS / HAND]\n\n")
    lines.append("| Item | Value | Tag |\n|---|---:|---|\n")
    lines.append("| Block and outline area, placed only | %.4f mm2 | GDS / HAND |\n" % (
        block_um2 / 1e6))
    lines.append("| Pin-site pad cells | %.4f mm2 | GDS |\n" % (pad_um2 / 1e6))
    lines.append("| Occupied, placed only, channel not rebuilt | %.4f mm2 | GDS / HAND |\n" % (
        occupied_placed / 1e6))
    lines.append("| Unplaced rx_ctsd I and Q plus phase1l | %.4f mm2 | GDS / HAND |\n" % (
        missing_um2 / 1e6))
    lines.append("| Die | 7.8400 mm2 | HAND |\n")
    lines.append("| Margin, placed only | %.2f percent | HAND |\n" % margin)
    lines.append("| 5 percent floor | 7.4480 mm2 | HAND |\n\n")
    lines.append("The placed-only figure is not a floor pass. "
                 "Three blocks have no seat. The route channel was not rebuilt.\n\n")
    lines.append("## Chip art [GDS]\n\n")
    if window is None:
        lines.append("The 10 um TopMetal2 scan finds no free rectangle.\n")
    else:
        lines.append("A 10 um TopMetal2 scan finds a free rectangle of %.0f x %.0f um at (%.0f, %.0f)-(%.0f, %.0f) um. "
                     "The same rectangle still holds %.4f mm2 of TopMetal1 from the placed leaves. "
                     "The window is provisional while three blocks are unplaced and the flexible blocks are outlines only. "
                     "The art was not moved.\n" % (
                         window[2] - window[0], window[3] - window[1],
                         window[0], window[1], window[2], window[3],
                         tm1_in_window / 1e6))
    summary = os.path.join(OUT, "summary_p414_floorplan.txt")
    with open(summary, "w") as fh:
        fh.writelines(lines)
    print("wrote", summary)
    print("pad_hits", pad_hits)
    print("spacing_fail", spacing_fail)
    print("outline_fail", outline_fail)
    print("rf", round(rf_dist, 2), "cp", round(d_cp, 2), "uhf", round(uhf_gap, 2))
    print("cts_hits", cts_hits, "phase_hits", phase_hits)
    print("largest", best)
    print("occupied", occupied_placed / 1e6, "margin", margin)
    print("tm2", window)
    if pad_hits or spacing_fail or outline_fail or rf_dist > RF_NEAR_UM or d_cp < 250.0:
        raise SystemExit("closest plan failed a placed-block check")
    if cts_hits or phase_hits:
        raise SystemExit("a missing outline now fits; update the plan")


def area_of_cell(ly, name):
    bb = ly.cell(name).bbox().to_dtype(ly.dbu)
    return bb.width() * bb.height()


if __name__ == "__main__":
    build()
