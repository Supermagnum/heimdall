#!/usr/bin/env python3
"""P4.15 edge-placed fixed blocks and a central region for flexible outlines.

Signed leaf GDS cells stay unchanged. The route is not rebuilt.
Re-layout is not started.

    python3 build_p415_floorplan.py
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
CELL = "chip_p415"
HAND_LAYER = 189
TEXT_LAYER = 63
ESD_LAYER = 134
RF_NEAR_UM = 50.0
TIA_NEED = 693150.2
DAC_NEED = 506100.0
CTS_NEED = 334532.2
PHASE_NEED = 582.77 * 582.77

FIXED = {
    "rx_mixer_vhf": (182.0, 182.0, 0),
    "lo_vhf_top": (695.98, 182.0, 180),
    "rx_lna": (1979.0, 1382.0, 270),
    "pll_mmd23_a": (642.0, 2.0, 0),
    "pll_mmd23_b": (1142.0, 2.0, 0),
    "rx_mixer_uhf": (182.0, 958.0, 0),
    "lo_uhf_top": (218.2675, 1229.0, 0),
    "pll_analog_top": (1369.46, 1628.0, 90),
    "vco_top": (626.0, 1984.82, 90),
    "pll_bandcal_rip": (1642.0, 2.0, 0),
    "pll_dig_slow": (182.0, 2213.0, 0),
    "vr_lo": (2200.0, 190.0, 90),
}

OUTLINES = {
    "tx_mod_vhf": (182.0, 474.51, 675.98, 767.02),
    "pa_driver": (386.0, 2514.0, 609.61, 2737.61),
    "tx_uhf_mod": (569.3325, 1229.0, 808.1525, 1945.45),
    "rx_tia_aaf_iq": (824.0, 960.0, 1880.7, 1616.0),
    "ldo_vr_ana1": (2572.0, 2300.0, 2772.0, 2425.0),
    "ldo_vr_ana2": (2300.0, 2612.0, 2500.0, 2737.0),
    "ldo_vr_dig": (386.0, 2.0, 546.0, 127.0),
    "ldo_vr_pa": (2.0, 2300.0, 162.0, 2425.0),
    "bandgap": (2572.0, 2.0, 2692.0, 122.0),
    "por": (950.0, 2.0, 1030.0, 82.0),
    "level_shift": (650.0, 74.0, 830.0, 154.0),
    "esd_vr_ana1": (1454.0, 2.0, 1510.0, 38.0),
    "esd_vr_ana2": (1454.0, 50.0, 1510.0, 86.0),
    "esd_vr_dig": (842.0, 74.0, 898.0, 110.0),
    "esd_vr_pa": (1142.0, 74.0, 1198.0, 110.0),
}

NEED = {
    "pa_driver": 223.61 * 223.61,
    "tx_uhf_mod": 171100.0,
    "rx_tia_aaf_iq": TIA_NEED,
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


def free_report(pads, placed, step=4.0):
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
                area = w * hh
                if min(w, hh) >= 300.0 and area >= 200000.0:
                    found.append((area, w, hh, (sx * step, (y - sh + 1) * step,
                                               x * step, (y + 1) * step)))
                start = sx
            stack.append((start, h))
    found.sort(reverse=True)
    uniq = []
    seen = set()
    for row in found:
        key = (int(row[3][0] // 20), int(row[3][1] // 20),
               int(row[1] // 20), int(row[2] // 20))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(row)
        if len(uniq) >= 6:
            break
    return int(free.sum()) * step * step, uniq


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

    for name in ("rx_tia_aaf_iq", "rx_ctsd_i"):
        rel, hint = p412.GDS[name]
        if hint not in loaded:
            loaded[hint] = p412.load_gz(ly, os.path.join(REPO, rel), hint)

    fixed_only = dict(placed)
    for name, bb in OUTLINES.items():
        if name == "rx_tia_aaf_iq":
            continue
        fixed_only[name] = bb
    free_before, rects_before = free_report(pad_boxes, fixed_only)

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

    pad_hits = [name for name, bb in placed.items() if pad_hit(bb, pad_boxes)]
    spacing_fail = []
    names = sorted(placed)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in ABUT:
                continue
            g = gap(placed[a], placed[b])
            if g + 1e-6 < SPACING:
                spacing_fail.append((a, b, g))

    NEED["tx_mod_vhf"] = area_of(placed["rx_mixer_vhf"])
    outline_fail = []
    for name, need in NEED.items():
        bb = placed[name]
        if area_of(bb) + 1e-3 < need:
            outline_fail.append((name, "area", area_of(bb), need))
        if name != "tx_mod_vhf" and aspect_of(bb) > 3.0 + 1e-6:
            outline_fail.append((name, "aspect", aspect_of(bb), 3.0))

    origin = origins["rx_lna"]["origin_um"]
    rf_pad = next(rec for rec in pads if rec["name"] == "RF_IN")
    pad_bb = rf_pad["bbox"]
    pin_rows = []
    for px, py in lna_pins(ly, ly.cell("rx_lna")):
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

    free_after, rects_after = free_report(pad_boxes, placed)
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

    block_um2 = sum(area_of(bb) for bb in placed.values())
    missing = ["tx_dac_filter", "rx_ctsd_i", "rx_ctsd_q", "phase1l"]
    missing_um2 = DAC_NEED + 2.0 * CTS_NEED + PHASE_NEED
    occupied = block_um2 + pad_um2
    margin = 100.0 * (1.0 - occupied / (DIE * DIE))

    raw = os.path.join(OUT, "chip_p415.gds")
    ly.write(raw)
    with open(raw, "rb") as src, gzip.open(raw + ".gz", "wb") as dst:
        dst.write(src.read())
    os.remove(raw)
    p412.render_png(os.path.join(OUT, "chip_p415.gds.gz"),
                    os.path.join(OUT, "chip_p415.png"))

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

    def rect_rows(rects):
        return [{
            "area_um2": row[0],
            "w_um": row[1],
            "h_um": row[2],
            "bbox_um": list(row[3]),
        } for row in rects]

    place = {
        "die_um": DIE,
        "pads": pads,
        "placed": {k: list(v) for k, v in placed.items()},
        "rows": rows,
        "unplaced": missing,
        "pad_um2": pad_um2,
        "block_um2": block_um2,
        "occupied_placed_um2": occupied,
        "free_before_tia_um2": free_before,
        "free_after_um2": free_after,
        "rects_before_tia": rect_rows(rects_before),
        "rects_after": rect_rows(rects_after),
        "rf_dist_um": rf_dist,
        "l2_bbox_um": list(l2),
        "cp_bbox_um": list(cp),
        "d_cp_l2_um": d_cp,
        "pad_hits": pad_hits,
        "spacing_fail": spacing_fail,
        "outline_fail": outline_fail,
        "channel": "not rebuilt",
    }
    with open(os.path.join(OUT, "p415_place.json"), "w") as fh:
        json.dump(place, fh, indent=2)
    hand = {"regions": {}}
    for name, bb in OUTLINES.items():
        hand["regions"][name] = {
            "rects": [list(bb)],
            "bbox": list(bb),
            "area_um2": area_of(bb),
            "aspect": aspect_of(bb),
            "kind": "rectangle",
        }
    with open(os.path.join(OUT, "p415_hand.json"), "w") as fh:
        json.dump(hand, fh, indent=2)

    lines = []
    lines.append("# P4.15 edge-placed fixed blocks and central outlines\n\n")
    lines.append("Die 2800 x 2800 um. Signed leaf GDS unchanged. "
                 "Pad cells from sg13g2_io, PDK a49358cc [GDS].\n")
    lines.append("The exhaustive seat search was not rerun. "
                 "The route channel was not rebuilt. "
                 "No re-layout, synth_top LVS or spur check was started.\n\n")
    lines.append("## Placement [GDS / HAND]\n\n")
    lines.append("Fixed-shape blocks sit on the die edges and corners. "
                 "rx_tia_aaf_iq is cut from the central region. "
                 "tx_dac_filter, rx_ctsd_i, rx_ctsd_q and phase1l have no legal outline "
                 "on this plan.\n\n")
    lines.append("| block | x0 | y0 | x1 | y1 | rot | w | h | area um2 | aspect | kind |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|\n")
    for row in rows:
        bb = row["bbox_um"]
        lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %d | %.2f | %.2f | %.1f | %.2f | %s |\n" % (
            row["name"], bb[0], bb[1], bb[2], bb[3], row["rot"],
            row["w_um"], row["h_um"], row["area_um2"], row["aspect"], row["kind"]))
    lines.append("\nUnplaced: %s.\n" % ", ".join(missing))
    lines.append("Pad collisions: %s\n" % ("none" if not pad_hits else ", ".join(pad_hits)))
    lines.append("Spacing failures: %s\n" % (
        "none" if not spacing_fail else str(spacing_fail)))
    lines.append("Outline failures: %s\n\n" % (
        "none" if not outline_fail else str(outline_fail)))
    lines.append("## Keep-outs [GDS]\n\n")
    lines.append("- rf_in pin distance to RF_IN pad inner edge %.2f um\n" % rf_dist)
    lines.append("- D28 rx_mixer_vhf gap %.2f um, on face %s\n" % (
        d28["rx_mixer_vhf"]["gap_um"], d28["rx_mixer_vhf"]["on_face"]))
    lines.append("- D28 tx_mod_vhf gap %.2f um, on face %s\n" % (
        d28["tx_mod_vhf"]["gap_um"], d28["tx_mod_vhf"]["on_face"]))
    lines.append("- rx_mixer_uhf south-face gap %.2f um, on face %s\n" % (uhf_gap, uhf_on))
    lines.append("- tx_uhf_mod to lo_uhf_top %.2f um\n" % mod_gap)
    lines.append("- CP to L2n0 %.2f um, gate 250 um, %s\n" % (
        d_cp, "PASS" if d_cp >= 250.0 else "FAIL"))
    lines.append("- L2n0 pocket (%.2f, %.2f)-(%.2f, %.2f)\n" % l2)
    lines.append("- CP box (%.2f, %.2f)-(%.2f, %.2f)\n\n" % cp)
    lines.append("## Free area [GDS / HAND]\n\n")
    lines.append("Free area before the TIA outline, after 8 um halos: %.1f um2.\n" % free_before)
    lines.append("Largest free rectangles before the TIA outline:\n\n")
    lines.append("| w um | h um | area um2 | x0 | y0 | x1 | y1 |\n")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|\n")
    for row in rects_before:
        bb = row[3]
        lines.append("| %.0f | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f |\n" % (
            row[1], row[2], row[0], bb[0], bb[1], bb[2], bb[3]))
    lines.append("\nFree area after the placed outlines: %.1f um2.\n" % free_after)
    lines.append("Largest free rectangles after the placed outlines:\n\n")
    lines.append("| w um | h um | area um2 | x0 | y0 | x1 | y1 |\n")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|\n")
    for row in rects_after:
        bb = row[3]
        lines.append("| %.0f | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f |\n" % (
            row[1], row[2], row[0], bb[0], bb[1], bb[2], bb[3]))
    lines.append("\n## Die margin [GDS / HAND]\n\n")
    lines.append("| Item | Value | Tag |\n|---|---:|---|\n")
    lines.append("| Block and outline area, placed only | %.4f mm2 | GDS / HAND |\n" % (
        block_um2 / 1e6))
    lines.append("| Pin-site pad cells | %.4f mm2 | GDS |\n" % (pad_um2 / 1e6))
    lines.append("| Occupied, placed only, channel not rebuilt | %.4f mm2 | GDS / HAND |\n" % (
        occupied / 1e6))
    lines.append("| Unplaced DAC, CTS I and Q, phase1l | %.4f mm2 | GDS / HAND |\n" % (
        missing_um2 / 1e6))
    lines.append("| Die | 7.8400 mm2 | HAND |\n")
    lines.append("| Margin, placed only | %.2f percent | HAND |\n" % margin)
    lines.append("| 5 percent floor | 7.4480 mm2 | HAND |\n\n")
    lines.append("The placed-only figure is not a floor pass. "
                 "Four outlines have no seat. The route channel was not rebuilt.\n")
    summary = os.path.join(OUT, "summary_p415_floorplan.txt")
    with open(summary, "w") as fh:
        fh.writelines(lines)
    print("wrote", summary)
    print("pad_hits", pad_hits)
    print("spacing_fail", spacing_fail)
    print("outline_fail", outline_fail)
    print("rf", round(rf_dist, 2), "cp", round(d_cp, 2))
    print("free_before", free_before, "free_after", free_after)
    print("rects_before", rects_before[:3])
    print("rects_after", rects_after[:3])
    print("occupied", occupied / 1e6, "margin", margin)
    if pad_hits or spacing_fail or outline_fail or rf_dist > RF_NEAR_UM or d_cp < 250.0:
        raise SystemExit("edge plan failed a placed-block check")


if __name__ == "__main__":
    build()
