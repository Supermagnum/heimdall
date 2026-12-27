#!/usr/bin/env python3
"""P4.16 MIM-over-active area estimates and the re-planned edge floorplan.

Signed leaf GDS cells stay unchanged. The route is not rebuilt.
Re-layout is not started.

    python3 build_p416_floorplan.py
"""
from __future__ import annotations

import gzip
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
P412 = os.path.abspath(os.path.join(HERE, "..", "p412"))
P415 = os.path.abspath(os.path.join(HERE, "..", "p415", "out", "p415_place.json"))
sys.path.insert(0, P412)

import klayout.db as db  # noqa: E402
import build_p412_floorplan as p412  # noqa: E402

DIE = 2800.0
SPACING = 8.0
CELL = "chip_p416"
HAND_LAYER = 189
TEXT_LAYER = 63
ESD_LAYER = 134
RF_NEAR_UM = 50.0
MARGIN = 1.10
PHASE = 582.77
RATIO_MIM = 1.41
RATIO_STD = 4.93
FILT_N = 12
FILT_UM = 148.8
COMP_N = 8
COMP_W = 20.0
COMP_L = 67.0
BIAS_W = 20.0
BIAS_L = 33.0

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

HAND = {
    "tx_mod_vhf": (182.0, 474.51, 675.98, 767.02),
    "pa_driver": (386.0, 2514.0, 609.61, 2737.61),
    "tx_uhf_mod": (569.3325, 1229.0, 808.1525, 1945.45),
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

NEED_HAND = {
    "pa_driver": 223.61 * 223.61,
    "tx_uhf_mod": 171100.0,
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

# phase1l sits in the only legal square window. The DAC outline uses the
# left pocket that remains. rx_tia_aaf_iq and both rx_ctsd copies have no
# legal rectangle after that seat.
PHASE_SEAT = (1374.0, 958.0, 1374.0 + PHASE, 958.0 + PHASE)
DAC_POCKET = (820.0, 960.0, 1360.0, 1976.0)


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


def region_of(ly, cell, layer, datatype=0):
    region = db.Region(cell.begin_shapes_rec(ly.layer(layer, datatype)))
    region.merge()
    return region


def measure_rx(path, cell_name):
    ly = db.Layout()
    raw = gzip.open(path, "rb").read()
    tmp = os.path.join(OUT, cell_name + "_measure.gds")
    with open(tmp, "wb") as fh:
        fh.write(raw)
    ly.read(tmp)
    os.remove(tmp)
    cell = ly.cell(cell_name)
    dbu = ly.dbu
    box = cell.bbox()
    cell_area = (box.right - box.left) * (box.top - box.bottom) * dbu * dbu
    mim = region_of(ly, cell, 36)
    metal5 = region_of(ly, cell, 67)
    plates = db.Region()
    for poly in metal5.each():
        if not (db.Region(poly) & mim).is_empty():
            plates.insert(poly)
    plates.merge()
    territory = plates.sized(int(round(0.30 / dbu)))
    territory.merge()
    devices = region_of(ly, cell, 1) + region_of(ly, cell, 5) + region_of(ly, cell, 6)
    route = (region_of(ly, cell, 8) + region_of(ly, cell, 10)
             + region_of(ly, cell, 30) + region_of(ly, cell, 50))
    both = devices + route
    both.merge()
    exclusive = territory - both
    exclusive.merge()
    mim_area = mim.area() * dbu * dbu
    plate_area = plates.area() * dbu * dbu
    device_route = both.area() * dbu * dbu
    exclusive_area = exclusive.area() * dbu * dbu
    stacked_raw = cell_area - exclusive_area
    mim_areas = [poly.area() * dbu * dbu for poly in mim.each()]
    return {
        "cell": cell_name,
        "bbox_um": [
            box.left * dbu, box.bottom * dbu, box.right * dbu, box.top * dbu,
        ],
        "cell_um2": cell_area,
        "mim_um2": mim_area,
        "plate_um2": plate_area,
        "mim_territory_um2": territory.area() * dbu * dbu,
        "device_route_um2": device_route,
        "mim_exclusive_um2": exclusive_area,
        "stacked_raw_um2": stacked_raw,
        "need_um2": stacked_raw * MARGIN,
        "mim_count": len(mim_areas),
        "mim_max_um2": max(mim_areas) if mim_areas else 0.0,
        "mim_over_g": sum(1 for value in mim_areas if value > 5625.0),
    }


def lef_sizes(path):
    text = open(path).read().split("MACRO ")
    sizes = {}
    for block in text[1:]:
        name = block.split()[0]
        match = re.search(r"SIZE\s+([0-9.]+)\s+BY\s+([0-9.]+)", block)
        if match:
            sizes[name] = float(match.group(1)) * float(match.group(2))
    return sizes


def measure_dac():
    spi = os.path.join(REPO, "analog/tx/sch/out/p45_sch/tx_fir_dac.spi")
    lef = "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_stdcell.lef"
    sizes = lef_sizes(lef)
    counts = {}
    current = None
    caps = []
    for line in open(spi):
        line = line.strip()
        if line.startswith(".subckt"):
            current = line.split()[1]
            counts[current] = {}
        elif line.startswith(".ends"):
            current = None
        elif current and "cap_" in line:
            caps.append(line)
        elif current and "sg13g2_" in line:
            name = line.split()[-1]
            counts[current][name] = counts[current].get(name, 0) + 1
    std_um2 = 0.0
    std_rows = []
    for cell, n in counts.get("tx_fir_ch", {}).items():
        area = sizes[cell] * n * 2
        std_um2 += area
        std_rows.append((cell, n * 2, sizes[cell], area))
    for cell, n in counts.get("tx_fir_bias", {}).items():
        area = sizes[cell] * n
        std_um2 += area
        std_rows.append((cell, n, sizes[cell], area))
    filt_plate = FILT_N * FILT_UM * FILT_UM
    comp_plate = COMP_N * COMP_W * COMP_L
    bias_plate = BIAS_W * BIAS_L
    mim_plate = filt_plate + comp_plate + bias_plate
    mim_laid = mim_plate * RATIO_MIM
    std_laid = std_um2 * RATIO_STD
    stacked_raw = mim_laid + std_laid
    return {
        "caps": caps,
        "filt_plate_um2": filt_plate,
        "comp_plate_um2": comp_plate,
        "bias_plate_um2": bias_plate,
        "mim_plate_um2": mim_plate,
        "mim_laid_um2": mim_laid,
        "std_lef_um2": std_um2,
        "std_laid_um2": std_laid,
        "std_rows": std_rows,
        "stacked_raw_um2": stacked_raw,
        "need_um2": stacked_raw * MARGIN,
        "recorded_um2": 506100.0,
    }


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
    tia = measure_rx(
        os.path.join(REPO, "analog/rx/layout/p38/out/rx_tia_aaf_iq.gds.gz"),
        "rx_tia_aaf_iq")
    cts = measure_rx(
        os.path.join(REPO, "analog/rx/layout/p38/out/rx_ctsd.gds.gz"),
        "rx_ctsd")
    dac = measure_dac()
    needs = {
        "rx_tia_aaf_iq": tia["need_um2"],
        "rx_ctsd_i": cts["need_um2"],
        "rx_ctsd_q": cts["need_um2"],
        "tx_dac_filter": dac["need_um2"],
        "phase1l": PHASE * PHASE,
    }

    dac_w = DAC_POCKET[2] - DAC_POCKET[0]
    dac_h = needs["tx_dac_filter"] / dac_w
    dac_box = (DAC_POCKET[0], DAC_POCKET[1],
               DAC_POCKET[2], DAC_POCKET[1] + dac_h)
    if dac_box[3] > DAC_POCKET[3] + 1e-6:
        raise SystemExit("DAC outline does not fit the left pocket")

    outlines = dict(HAND)
    outlines["phase1l"] = PHASE_SEAT
    outlines["tx_dac_filter"] = dac_box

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

    fixed_only = dict(placed)
    for name, bb in HAND.items():
        fixed_only[name] = bb
    free_before, rects_before = free_report(pad_boxes, fixed_only)

    for name, bb in outlines.items():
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

    NEED_HAND["tx_mod_vhf"] = area_of(placed["rx_mixer_vhf"])
    outline_fail = []
    check = dict(NEED_HAND)
    check["tx_dac_filter"] = needs["tx_dac_filter"]
    check["phase1l"] = needs["phase1l"]
    for name, need in check.items():
        bb = placed[name]
        if area_of(bb) + 1e-3 < need:
            outline_fail.append((name, "area", area_of(bb), need))
        if name not in ("tx_mod_vhf", "phase1l") and aspect_of(bb) > 3.0 + 1e-6:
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
    d_phase = gap(placed["phase1l"], l2)

    free_after_phase, rects_after_phase = free_report(
        pad_boxes, {**fixed_only, "phase1l": placed["phase1l"]})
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
    missing = ["rx_tia_aaf_iq", "rx_ctsd_i", "rx_ctsd_q"]
    missing_um2 = (needs["rx_tia_aaf_iq"] + needs["rx_ctsd_i"]
                   + needs["rx_ctsd_q"])
    occupied = block_um2 + pad_um2
    occupied_all = occupied + missing_um2
    margin = 100.0 * (1.0 - occupied / (DIE * DIE))
    margin_all = 100.0 * (1.0 - occupied_all / (DIE * DIE))
    floor = 0.95 * DIE * DIE

    left_pocket = 540.0 * 1016.0
    east_band = 652.0 * 412.0
    tia_miss = needs["rx_tia_aaf_iq"] - left_pocket
    cts_miss = needs["rx_ctsd_i"] - east_band

    raw = os.path.join(OUT, "chip_p416.gds")
    ly.write(raw)
    with open(raw, "rb") as src, gzip.open(raw + ".gz", "wb") as dst:
        dst.write(src.read())
    os.remove(raw)
    p412.render_png(os.path.join(OUT, "chip_p416.gds.gz"),
                    os.path.join(OUT, "chip_p416.png"))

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
            "kind": "outline" if name in outlines else "fixed",
        })

    def rect_rows(rects):
        return [{
            "area_um2": row[0],
            "w_um": row[1],
            "h_um": row[2],
            "bbox_um": list(row[3]),
        } for row in rects]

    area = {
        "margin": MARGIN,
        "rx_tia_aaf_iq": tia,
        "rx_ctsd": cts,
        "tx_dac_filter": {
            key: dac[key] for key in dac if key not in ("caps", "std_rows")
        },
        "needs_um2": needs,
    }
    with open(os.path.join(OUT, "p416_area.json"), "w") as fh:
        json.dump(area, fh, indent=2)

    place = {
        "die_um": DIE,
        "pads": pads,
        "placed": {k: list(v) for k, v in placed.items()},
        "rows": rows,
        "unplaced": missing,
        "pad_um2": pad_um2,
        "block_um2": block_um2,
        "occupied_placed_um2": occupied,
        "occupied_with_missing_um2": occupied_all,
        "free_before_um2": free_before,
        "free_after_phase_um2": free_after_phase,
        "free_after_um2": free_after,
        "rects_before": rect_rows(rects_before),
        "rects_after_phase": rect_rows(rects_after_phase),
        "rects_after": rect_rows(rects_after),
        "rf_dist_um": rf_dist,
        "l2_bbox_um": list(l2),
        "cp_bbox_um": list(cp),
        "d_cp_l2_um": d_cp,
        "d_phase_l2_um": d_phase,
        "tia_miss_um2": tia_miss,
        "cts_miss_um2": cts_miss,
        "pad_hits": pad_hits,
        "spacing_fail": spacing_fail,
        "outline_fail": outline_fail,
        "channel": "not rebuilt",
    }
    with open(os.path.join(OUT, "p416_place.json"), "w") as fh:
        json.dump(place, fh, indent=2)
    hand = {"regions": {}}
    for name, bb in outlines.items():
        hand["regions"][name] = {
            "rects": [list(bb)],
            "bbox": list(bb),
            "area_um2": area_of(bb),
            "aspect": aspect_of(bb),
            "kind": "rectangle",
        }
    with open(os.path.join(OUT, "p416_hand.json"), "w") as fh:
        json.dump(hand, fh, indent=2)

    lines = []
    lines.append("# P4.16 MIM-over-active estimates and re-planned floorplan\n\n")
    lines.append("Die 2800 x 2800 um. Signed leaf GDS unchanged. "
                 "Pad cells from sg13g2_io, PDK a49358cc [GDS].\n")
    lines.append("The exhaustive seat search was not rerun. "
                 "The route channel was not rebuilt. "
                 "No re-layout, synth_top LVS or spur check was started.\n\n")
    lines.append("## MIM rules [DS]\n\n")
    lines.append("Source: SG13G2 Layout Rules Rev. 0.4 section 6.11, "
                 "KLayout deck beol/6_11_mim.drc, Magic deck "
                 "ihp-sg13g2-drc.tech, and the cmim and rfcmim pcells.\n\n")
    lines.append("A cmim capacitor is MIM drawing 36/0 on a Metal5 bottom plate, "
                 "with TopVia1 or Vmim and a TopMetal1 top plate. "
                 "The section 6.11 rules do not forbid Activ, GatPoly, Cont, "
                 "or Metal1 through Metal4 under the MIM. "
                 "They also do not name a grounded shield metal for cmim. "
                 "The rfcmim pcell draws a Metal1 plate under the MIM and a "
                 "Metal1 ground ring.\n\n")
    lines.append("| Rule | Value |\n|---|---|\n")
    lines.append("| MIM.a min width | 1.14 um |\n")
    lines.append("| MIM.b min space | 0.60 um |\n")
    lines.append("| MIM.c Metal5 enclosure of MIM | 0.60 um |\n")
    lines.append("| MIM.d MIM enclosure of TopVia1 | 0.36 um |\n")
    lines.append("| MIM.e TopMetal1 space to MIM | 0.60 um |\n")
    lines.append("| MIM.f min area | 1.30 um2 |\n")
    lines.append("| MIM.g max area per device | 5625.00 um2 |\n")
    lines.append("| MIM.gR recommended total MIM area | 174800.00 um2 |\n")
    lines.append("| MIM.h TopVia1 over MIM | required |\n")
    lines.append("| Slt.e1 slits on MIM | not required |\n")
    lines.append("| Slt.g Metal5 and TopMetal1 slit space to MIM | 0.60 um |\n")
    lines.append("| Metal1-5 global density | 35 to 60 percent |\n")
    lines.append("| Metal1-5 local 800 x 800 um coverage | 25 to 75 percent |\n")
    lines.append("| TopMetal1 global density | 25 to 70 percent |\n\n")
    lines.append("Magic still checks Via4 to MIM spacing 0.81 um as MIM.i. "
                 "The layout-rules revision note says MIM.i was removed. "
                 "The KLayout 6.11 deck does not check MIM.i.\n\n")
    chip_mim = tia["mim_um2"] + 2.0 * cts["mim_um2"] + dac["mim_plate_um2"]
    lines.append("The signed RX plates already exceed MIM.g. "
                 "rx_tia_aaf_iq has %d of %d MIM polygons above 5625 um2, "
                 "largest %.1f um2. rx_ctsd has %d of %d above 5625 um2, "
                 "largest %.1f um2 [GDS]. The schematic filter capacitor "
                 "148.8 x 148.8 um is %.1f um2 [SCH]. "
                 "The measured RX MIM plus the schematic DAC MIM is "
                 "%.0f um2, above the MIM.gR recommendation 174800 um2. "
                 "The stacked estimate uses the measured plate area and does "
                 "not add the spacing of a legal split.\n\n" % (
                     tia["mim_over_g"], tia["mim_count"], tia["mim_max_um2"],
                     cts["mim_over_g"], cts["mim_count"], cts["mim_max_um2"],
                     FILT_UM * FILT_UM, chip_mim))
    lines.append("## Stacked area [GDS / SCH / HAND]\n\n")
    lines.append("MIM area is layer 36/0. Device and local routing area is the "
                 "union of Activ, GatPoly, Cont and Metal1 through Metal4. "
                 "MIM territory is the Metal5 plate plus 0.30 um. "
                 "Stacked raw area is the current cell area minus the MIM "
                 "territory that does not overlap device and routing metal. "
                 "The margin is 10 percent for the shield edge, MIM contact "
                 "escapes and re-layout. tx_dac_filter has no layout. Its MIM "
                 "plate is measured from the P4.5 schematic, laid at 1.41. "
                 "Standard-cell LEF area is laid at 4.93 and stays outside "
                 "the MIM. The analog FIR area can sit under the MIM, so the "
                 "DAC stacked raw area is the laid MIM plus the laid digital "
                 "cells.\n\n")
    lines.append("| Block | MIM um2 | Device and routing um2 | Stacked raw um2 | Need um2 | Tag |\n")
    lines.append("|---|---:|---:|---:|---:|---|\n")
    lines.append("| rx_tia_aaf_iq | %.1f | %.1f | %.1f | %.1f | GDS |\n" % (
        tia["mim_um2"], tia["device_route_um2"], tia["stacked_raw_um2"],
        tia["need_um2"]))
    lines.append("| rx_ctsd, one copy | %.1f | %.1f | %.1f | %.1f | GDS |\n" % (
        cts["mim_um2"], cts["device_route_um2"], cts["stacked_raw_um2"],
        cts["need_um2"]))
    lines.append("| tx_dac_filter | %.1f | %.1f | %.1f | %.1f | SCH / HAND |\n" % (
        dac["mim_plate_um2"], dac["std_lef_um2"], dac["stacked_raw_um2"],
        dac["need_um2"]))
    lines.append("| phase1l | 0 | unchanged | %.1f | %.1f | HAND |\n\n" % (
        PHASE * PHASE, PHASE * PHASE))
    lines.append("The DAC device column is the standard-cell LEF area. "
                 "rx_ctsd_cmp contains sg13g2_dfrbp_1 and sg13g2_buf_16. "
                 "MIM stays off that comparator. The DAC schematic holds "
                 "12 filter capacitors of 148.8 um, 8 compensation capacitors "
                 "of 20 x 67 um, and one bias capacitor of 20 x 33 um. "
                 "The P4.5 0.5061 mm2 area omitted the bias capacitor.\n\n")
    lines.append("## Placement [GDS / HAND]\n\n")
    lines.append("Fixed-shape blocks stay on the P4.15 edge seats. "
                 "phase1l keeps its 582.77 um square and sits at least "
                 "250 um from L2n0. tx_dac_filter is cut from the pocket "
                 "left of phase1l. rx_tia_aaf_iq, rx_ctsd_i and rx_ctsd_q "
                 "have no legal outline on this plan.\n\n")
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
    lines.append("- phase1l to L2n0 %.2f um, gate 250 um, %s\n" % (
        d_phase, "PASS" if d_phase >= 250.0 else "FAIL"))
    lines.append("- L2n0 pocket (%.2f, %.2f)-(%.2f, %.2f)\n" % l2)
    lines.append("- CP box (%.2f, %.2f)-(%.2f, %.2f)\n\n" % cp)
    lines.append("## Free area [GDS / HAND]\n\n")
    lines.append("Free area before the flexible outlines, after 8 um halos: %.1f um2.\n" % free_before)
    lines.append("Largest free rectangles before the flexible outlines:\n\n")
    lines.append("| w um | h um | area um2 | x0 | y0 | x1 | y1 |\n")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|\n")
    for row in rects_before:
        bb = row[3]
        lines.append("| %.0f | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f |\n" % (
            row[1], row[2], row[0], bb[0], bb[1], bb[2], bb[3]))
    lines.append("\nFree area after phase1l: %.1f um2.\n" % free_after_phase)
    lines.append("Largest free rectangles after phase1l:\n\n")
    lines.append("| w um | h um | area um2 | x0 | y0 | x1 | y1 |\n")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|\n")
    for row in rects_after_phase:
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
    lines.append("\nrx_tia_aaf_iq needs %.1f um2. After phase1l the largest "
                 "free rectangle is 540 x 1016 um, 548640 um2. The TIA outline "
                 "misses that rectangle by %.1f um2.\n" % (
                     needs["rx_tia_aaf_iq"], tia_miss))
    lines.append("Each rx_ctsd copy needs %.1f um2. After phase1l and the DAC "
                 "outline, the east rectangle is 652 x 412 um, 268624 um2. "
                 "Each CTS outline misses that rectangle by %.1f um2.\n\n" % (
                     needs["rx_ctsd_i"], cts_miss))
    lines.append("## Die margin [GDS / HAND]\n\n")
    lines.append("| Item | Value | Tag |\n|---|---:|---|\n")
    lines.append("| Block and outline area, placed only | %.4f mm2 | GDS / HAND |\n" % (
        block_um2 / 1e6))
    lines.append("| Pin-site pad cells | %.4f mm2 | GDS |\n" % (pad_um2 / 1e6))
    lines.append("| Occupied, placed only, channel not rebuilt | %.4f mm2 | GDS / HAND |\n" % (
        occupied / 1e6))
    lines.append("| Unplaced TIA and CTS I and Q | %.4f mm2 | GDS / HAND |\n" % (
        missing_um2 / 1e6))
    lines.append("| Occupied with the missing outline areas | %.4f mm2 | GDS / HAND |\n" % (
        occupied_all / 1e6))
    lines.append("| Die | 7.8400 mm2 | HAND |\n")
    lines.append("| Margin, placed only | %.2f percent | HAND |\n" % margin)
    lines.append("| Margin with the missing outline areas | %.2f percent | HAND |\n" % margin_all)
    lines.append("| 5 percent floor | 7.4480 mm2 | HAND |\n\n")
    lines.append("The placed-only figure is not a floor pass. "
                 "Three outlines have no seat. The route channel was not rebuilt.\n")
    if occupied_all <= floor:
        lines.append("Adding the missing outline areas stays at or below the "
                     "7.448 mm2 floor before the route channel. The seat miss remains.\n")
    else:
        lines.append("Adding the missing outline areas exceeds the 7.448 mm2 floor "
                     "by %.4f mm2 before the route channel.\n" % (
                         (occupied_all - floor) / 1e6))
    summary = os.path.join(OUT, "summary_p416_floorplan.txt")
    with open(summary, "w") as fh:
        fh.writelines(lines)
    print("wrote", summary)
    print("pad_hits", pad_hits)
    print("spacing_fail", spacing_fail)
    print("outline_fail", outline_fail)
    print("rf", round(rf_dist, 2), "cp", round(d_cp, 2), "phase", round(d_phase, 2))
    print("needs", {k: round(v, 1) for k, v in needs.items()})
    print("tia_miss", round(tia_miss, 1), "cts_miss", round(cts_miss, 1))
    print("occupied", occupied / 1e6, "with_missing", occupied_all / 1e6)
    if (pad_hits or spacing_fail or outline_fail or rf_dist > RF_NEAR_UM
            or d_cp < 250.0 or d_phase < 250.0):
        raise SystemExit("edge plan failed a placed-block check")


if __name__ == "__main__":
    build()
