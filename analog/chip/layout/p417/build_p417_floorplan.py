#!/usr/bin/env python3
"""P4.17 seat-based outlines on the P4.16 floorplan.

Signed leaf GDS cells stay unchanged. Re-layout is not started.

    python3 build_p417_floorplan.py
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
P416 = os.path.abspath(os.path.join(HERE, "..", "p416", "out", "p416_place.json"))
sys.path.insert(0, P412)

import klayout.db as db  # noqa: E402
import build_p412_floorplan as p412  # noqa: E402

DIE = 2800.0
SPACING = 8.0
CELL = "chip_p417"
HAND_LAYER = 189
TEXT_LAYER = 63
ESD_LAYER = 134
RF_NEAR_UM = 50.0
RATIO_MOS = 4.93
FIR_LAID = 168.0 * 136.0 * RATIO_MOS
TIA_MIM = 111701.5816
TIA_DEV = 106115.84542
CTS_MIM = 58283.2179
CTS_DEV = 35415.10695
TIA_FLOOR = 2.0 * max(TIA_MIM, TIA_DEV)
CTS_FLOOR = 2.0 * max(CTS_MIM, CTS_DEV)
DAC_NEED = 452308.8146016
PHASE = 582.77

# P4.16 seats stay. The east free rectangle takes rx_tia_aaf_iq.
# The east pad gap takes one rx_ctsd outline. The second copy has no seat.
TIA_SEAT = (1968.0, 960.0, 2620.0, 1372.0)
CTS_SEAT = (2572.0, 1644.0, 2796.0, 2292.0)

RF_LO = (
    "rx_lna", "rx_mixer_vhf", "rx_mixer_uhf", "tx_mod_vhf",
    "lo_vhf_top", "lo_uhf_top", "tx_uhf_mod", "pa_driver",
)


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


def mos_gate_um2():
    spi = os.path.join(REPO, "analog/tx/sch/out/p45_sch/tx_fir_dac.spi")
    gate = {"tx_fir_buf": 0.0, "tx_fir_bias": 0.0}
    current = None
    for line in open(spi):
        line = line.strip()
        if line.startswith(".subckt"):
            current = line.split()[1]
        elif line.startswith(".ends"):
            current = None
        elif current in gate and "sg13_lv_" in line:
            width = re.search(r"\bw=([0-9.]+)u", line)
            length = re.search(r"\bl=([0-9.]+)u", line)
            mult = re.search(r"\bm=([0-9.]+)", line)
            if width and length:
                gate[current] += (float(width.group(1)) * float(length.group(1))
                                  * (float(mult.group(1)) if mult else 1.0))
    buf = gate["tx_fir_buf"] * 8.0
    bias = gate["tx_fir_bias"]
    return {
        "buf_gate_um2": buf,
        "bias_gate_um2": bias,
        "mos_laid_um2": (buf + bias) * RATIO_MOS,
        "analog_laid_um2": FIR_LAID + (buf + bias) * RATIO_MOS,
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
                if min(w, hh) >= 180.0 and area >= 100000.0:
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
    prior = json.load(open(P416))
    mos = mos_gate_um2()
    mim_laid = 390678.9648
    analog_under = mos["analog_laid_um2"] <= mim_laid
    dac_raw = mim_laid + 20510.866656
    if not analog_under:
        dac_raw = mos["analog_laid_um2"] + 20510.866656
    dac_need = dac_raw * 1.10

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
    fixed = {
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
    for name, (x, y, rot) in fixed.items():
        rel, hint = p412.GDS[name]
        if hint not in loaded:
            loaded[hint] = p412.load_gz(ly, os.path.join(REPO, rel), hint)
        bb, origin = p412.place_cell(top, ly, loaded[hint], rot, x, y)
        placed[name] = bb
        rot_of[name] = rot
        origins[name] = {"origin_um": origin, "rot": rot, "bbox_um": bb}

    outlines = {}
    for name, bb in prior["placed"].items():
        if name in placed:
            continue
        outlines[name] = tuple(bb)
    outlines["rx_tia_aaf_iq"] = TIA_SEAT
    outlines["rx_ctsd_i"] = CTS_SEAT

    before = dict(placed)
    for name, bb in outlines.items():
        if name in ("rx_tia_aaf_iq", "rx_ctsd_i"):
            continue
        before[name] = bb
    free_before, rects_before = free_report(pad_boxes, before)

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

    pad_xy = {rec["name"]: p412.centre(rec["bbox"]) for rec in pads}
    routes = []

    def add_route(net, a, b, layer, width):
        p412.route_l(top, ly, layer, a, b, width)
        length = abs(a[0] - b[0]) + abs(a[1] - b[1])
        routes.append((net, length, width, layer))

    for x in (400.0, 900.0, 1400.0, 1900.0, 2400.0):
        p412.wire(top, ly, p412.ROUTE_LAYER, x, 200.0, x, 2600.0, 10.0)
        routes.append(("vss_grid", 2400.0, 10.0, p412.ROUTE_LAYER))
    for y in (400.0, 900.0, 1400.0, 1900.0, 2400.0):
        p412.wire(top, ly, p412.ROUTE_LAYER, 200.0, y, 2600.0, y, 10.0)
        routes.append(("vdd_grid", 2400.0, 10.0, p412.ROUTE_LAYER))

    links = [
        ("RF_IN", "RF_IN", "rx_lna", p412.SIG_LAYER, 4.0),
        ("rf_lna_vhf", "rx_lna", "rx_mixer_vhf", p412.SIG_LAYER, 4.0),
        ("rf_lna_uhf", "rx_lna", "rx_mixer_uhf", p412.SIG_LAYER, 4.0),
        ("vhf_lo", "lo_vhf_top", "rx_mixer_vhf", p412.SIG_LAYER, 2.0),
        ("vhf_lo_tx", "lo_vhf_top", "tx_mod_vhf", p412.SIG_LAYER, 2.0),
        ("uhf_lo", "lo_uhf_top", "rx_mixer_uhf", p412.SIG_LAYER, 2.0),
        ("if_vhf", "rx_mixer_vhf", "rx_tia_aaf_iq", p412.SIG_LAYER, 2.0),
        ("if_uhf", "rx_mixer_uhf", "rx_tia_aaf_iq", p412.SIG_LAYER, 2.0),
        ("bb_i", "rx_tia_aaf_iq", "rx_ctsd_i", p412.SIG_LAYER, 2.0),
        ("bb_q", "rx_tia_aaf_iq", "rx_ctsd_q", p412.SIG_LAYER, 2.0),
        ("tx_rf_op", "pa_driver", "RF_OP", p412.SIG_LAYER, 4.0),
        ("tx_pa", "tx_uhf_mod", "pa_driver", p412.SIG_LAYER, 4.0),
        ("tx_rf_on", "tx_uhf_mod", "RF_ON", p412.SIG_LAYER, 4.0),
        ("tx_vhf", "tx_mod_vhf", "tx_uhf_mod", p412.SIG_LAYER, 2.0),
        ("tx_dac_mod", "tx_dac_filter", "tx_uhf_mod", p412.SIG_LAYER, 2.0),
        ("vr_ana1", "VR_ANA1", "ldo_vr_ana1", p412.ROUTE_LAYER, 10.0),
        ("vr_ana1_vco", "ldo_vr_ana1", "vco_top", p412.ROUTE_LAYER, 10.0),
        ("vr_ana1_pll", "ldo_vr_ana1", "pll_analog_top", p412.ROUTE_LAYER, 10.0),
        ("vr_lo", "vr_lo", "lo_vhf_top", p412.ROUTE_LAYER, 10.0),
        ("vr_ana2", "VR_ANA2", "ldo_vr_ana2", p412.ROUTE_LAYER, 10.0),
        ("vr_ana2_rx", "ldo_vr_ana2", "rx_ctsd_i", p412.ROUTE_LAYER, 10.0),
        ("vr_ana2_tx", "ldo_vr_ana2", "tx_dac_filter", p412.ROUTE_LAYER, 10.0),
        ("vr_dig", "VR_DIG", "ldo_vr_dig", p412.ROUTE_LAYER, 10.0),
        ("vr_dig_p1", "ldo_vr_dig", "phase1l", p412.ROUTE_LAYER, 10.0),
        ("vr_pa", "VR_PA", "ldo_vr_pa", p412.ROUTE_LAYER, 10.0),
        ("vr_pa_tx", "ldo_vr_pa", "pa_driver", p412.ROUTE_LAYER, 10.0),
        ("spi", "SCK", "phase1l", p412.SIG_LAYER, 1.0),
        ("i2s", "I_OUT", "phase1l", p412.SIG_LAYER, 1.0),
        ("vtune", "pll_analog_top", "vco_top", p412.SIG_LAYER, 2.0),
        ("div", "lo_uhf_top", "pll_analog_top", p412.SIG_LAYER, 2.0),
    ]
    skipped = []
    for net, src, dst, layer, width in links:
        if src not in pad_xy and src not in placed:
            skipped.append(net)
            continue
        if dst not in pad_xy and dst not in placed:
            skipped.append(net)
            continue
        a = p412.route_point(src, pad_xy, origins, placed)
        b = p412.route_point(dst, pad_xy, origins, placed)
        add_route(net, a, b, layer, width)

    pad_hits = [name for name, bb in placed.items() if pad_hit(bb, pad_boxes)]
    spacing_fail = []
    names = sorted(placed)
    abut = {("rx_mixer_vhf", "tx_mod_vhf"), ("tx_mod_vhf", "rx_mixer_vhf")}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in abut:
                continue
            g = p412.edge_gap(placed[a], placed[b])
            if g + 1e-6 < SPACING:
                spacing_fail.append((a, b, g))

    outline_fail = []
    checks = {
        "tx_dac_filter": DAC_NEED,
        "rx_tia_aaf_iq": TIA_FLOOR,
        "rx_ctsd_i": CTS_FLOOR,
        "phase1l": PHASE * PHASE,
    }
    for name, need in checks.items():
        bb = placed[name]
        if area_of(bb) + 1e-3 < need:
            outline_fail.append((name, "area", area_of(bb), need))
        if name != "phase1l" and aspect_of(bb) > 3.0 + 1e-6:
            outline_fail.append((name, "aspect", aspect_of(bb), 3.0))
    if abs(area_of(placed["tx_dac_filter"]) - area_of(tuple(prior["placed"]["tx_dac_filter"]))) > 1.0:
        outline_fail.append(("tx_dac_filter", "seat changed"))
    if dac_need > area_of(placed["tx_dac_filter"]) + 1.0:
        outline_fail.append(("tx_dac_filter", "estimate", dac_need,
                             area_of(placed["tx_dac_filter"])))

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
    d_cp = p412.edge_gap(cp, l2)
    d_phase = p412.edge_gap(placed["phase1l"], l2)

    route_region = db.Region()
    tm_region = db.Region()
    for layer in (p412.ROUTE_LAYER, p412.SIG_LAYER, 126):
        route_region += db.Region(top.shapes(ly.layer(layer, 0)))
    for layer in (p412.ROUTE_LAYER, 126):
        tm_region += db.Region(top.shapes(ly.layer(layer, 0)))
    route_region.merge()
    tm_region.merge()

    block_region = db.Region()
    for bb in placed.values():
        block_region.insert(db.DBox(*bb).to_itype(ly.dbu))
    block_region.merge()
    keep = db.Region()
    keep.insert(db.DBox(*l2).to_itype(ly.dbu))
    keep.insert(db.DBox(*placed["vco_top"]).to_itype(ly.dbu))
    for name in RF_LO:
        if name in placed:
            keep.insert(db.DBox(*placed[name]).to_itype(ly.dbu))
    keep.merge()
    outside = route_region - block_region
    over_keep = tm_region & block_region & keep
    channel = outside + over_keep
    channel.merge()
    channel_um2 = channel.area() * ly.dbu * ly.dbu

    art = p412.tm2_window(ly, top)
    free_after, rects_after = free_report(pad_boxes, placed)

    block_um2 = sum(area_of(bb) for bb in placed.values())
    missing = ["rx_ctsd_q"]
    missing_um2 = area_of(CTS_SEAT)
    occupied = block_um2 + pad_um2 + channel_um2
    occupied_all = occupied + missing_um2
    floor = 0.95 * DIE * DIE
    margin_all = 100.0 * (1.0 - occupied_all / (DIE * DIE))

    raw = os.path.join(OUT, "chip_p417.gds")
    ly.write(raw)
    with open(raw, "rb") as src, gzip.open(raw + ".gz", "wb") as dst:
        dst.write(src.read())
    os.remove(raw)
    p412.render_png(os.path.join(OUT, "chip_p417.gds.gz"),
                    os.path.join(OUT, "chip_p417.png"))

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
            "area_um2": row[0], "w_um": row[1], "h_um": row[2],
            "bbox_um": list(row[3]),
        } for row in rects]

    place = {
        "die_um": DIE,
        "placed": {k: list(v) for k, v in placed.items()},
        "rows": rows,
        "unplaced": missing,
        "pad_um2": pad_um2,
        "block_um2": block_um2,
        "channel_um2": channel_um2,
        "occupied_um2": occupied,
        "occupied_with_missing_um2": occupied_all,
        "dac_need_um2": dac_need,
        "mos": mos,
        "tia_floor_um2": TIA_FLOOR,
        "cts_floor_um2": CTS_FLOOR,
        "free_before_um2": free_before,
        "free_after_um2": free_after,
        "rects_before": rect_rows(rects_before),
        "rects_after": rect_rows(rects_after),
        "skipped_routes": skipped,
        "art_window_um": list(art) if art else None,
        "rf_dist_um": rf_dist,
        "d_cp_l2_um": d_cp,
        "d_phase_l2_um": d_phase,
        "pad_hits": pad_hits,
        "spacing_fail": spacing_fail,
        "outline_fail": outline_fail,
        "accepted": False,
    }
    with open(os.path.join(OUT, "p417_place.json"), "w") as fh:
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
    with open(os.path.join(OUT, "p417_hand.json"), "w") as fh:
        json.dump(hand, fh, indent=2)

    tia_area = area_of(TIA_SEAT)
    cts_area = area_of(CTS_SEAT)
    lines = []
    lines.append("# P4.17 seat-based outlines\n\n")
    lines.append("Die 2800 x 2800 um. Signed leaf GDS unchanged. "
                 "Pad cells from sg13g2_io, PDK a49358cc [GDS].\n")
    lines.append("P4.16 seats stay. Re-layout, synth_top LVS and the spur check "
                 "were not started.\n\n")
    lines.append("## DAC estimate [SCH / HAND]\n\n")
    lines.append("The P4.16 MIM plate already includes the bias capacitor "
                 "20 x 33 um, laid at 1.41. Buffer MOS gate area is %.1f um2. "
                 "Bias MOS gate area is %.1f um2. Laid at 4.93 that is %.1f um2. "
                 "Analog FIR laid area plus this MOS area is %.1f um2, below "
                 "the laid MIM area %.1f um2, so the stacked raw area stays "
                 "%.1f um2. With the 10 percent margin the need is %.1f um2. "
                 "The P4.16 outline is %.1f um2 and still fits.\n\n" % (
                     mos["buf_gate_um2"], mos["bias_gate_um2"],
                     mos["mos_laid_um2"], mos["analog_laid_um2"], mim_laid,
                     dac_raw, dac_need, area_of(placed["tx_dac_filter"])))
    lines.append("## Outlines [HAND]\n\n")
    lines.append("| block | seat | w | h | area um2 | aspect | floor um2 | above floor |\n")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|\n")
    lines.append("| rx_tia_aaf_iq | (%.0f, %.0f)-(%.0f, %.0f) | %.2f | %.2f | %.1f | %.2f | %.1f | %.3f |\n" % (
        TIA_SEAT[0], TIA_SEAT[1], TIA_SEAT[2], TIA_SEAT[3],
        TIA_SEAT[2] - TIA_SEAT[0], TIA_SEAT[3] - TIA_SEAT[1],
        tia_area, aspect_of(TIA_SEAT), TIA_FLOOR, tia_area / TIA_FLOOR))
    lines.append("| rx_ctsd_i | (%.0f, %.0f)-(%.0f, %.0f) | %.2f | %.2f | %.1f | %.2f | %.1f | %.3f |\n" % (
        CTS_SEAT[0], CTS_SEAT[1], CTS_SEAT[2], CTS_SEAT[3],
        CTS_SEAT[2] - CTS_SEAT[0], CTS_SEAT[3] - CTS_SEAT[1],
        cts_area, aspect_of(CTS_SEAT), CTS_FLOOR, cts_area / CTS_FLOOR))
    lines.append("| rx_ctsd_q | no seat | | | | | %.1f | |\n" % CTS_FLOOR)
    lines.append("| tx_dac_filter | P4.16 seat | %.2f | %.2f | %.1f | %.2f | %.1f | %.3f |\n" % (
        placed["tx_dac_filter"][2] - placed["tx_dac_filter"][0],
        placed["tx_dac_filter"][3] - placed["tx_dac_filter"][1],
        area_of(placed["tx_dac_filter"]), aspect_of(placed["tx_dac_filter"]),
        dac_need, area_of(placed["tx_dac_filter"]) / dac_need))
    lines.append("| phase1l | P4.16 seat | %.2f | %.2f | %.1f | 1.00 | %.1f | 1.000 |\n\n" % (
        PHASE, PHASE, PHASE * PHASE, PHASE * PHASE))
    lines.append("## Placement [GDS / HAND]\n\n")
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
    d28_rx = p412.edge_gap(placed["rx_mixer_vhf"], placed["lo_vhf_top"])
    d28_tx = p412.edge_gap(placed["tx_mod_vhf"], placed["lo_vhf_top"])
    uhf_face = p412.edge_gap(placed["rx_mixer_uhf"], placed["lo_uhf_top"])
    uhf_mod = p412.edge_gap(placed["tx_uhf_mod"], placed["lo_uhf_top"])
    lines.append("## Keep-outs [GDS]\n\n")
    lines.append("- rf_in pin distance to RF_IN pad inner edge %.2f um\n" % rf_dist)
    lines.append("- D28 rx_mixer_vhf gap %.2f um, on face %s\n" % (
        d28_rx, placed["rx_mixer_vhf"][2] < placed["lo_vhf_top"][0]))
    lines.append("- D28 tx_mod_vhf gap %.2f um, on face %s\n" % (
        d28_tx, placed["tx_mod_vhf"][2] < placed["lo_vhf_top"][0]))
    lines.append("- rx_mixer_uhf south-face gap %.2f um, on face %s\n" % (
        uhf_face, placed["rx_mixer_uhf"][3] < placed["lo_uhf_top"][1]))
    lines.append("- tx_uhf_mod to lo_uhf_top %.2f um\n" % uhf_mod)
    lines.append("- CP to L2n0 %.2f um, gate 250 um, %s\n" % (
        d_cp, "PASS" if d_cp >= 250.0 else "FAIL"))
    lines.append("- phase1l to L2n0 %.2f um, gate 250 um, %s\n\n" % (
        d_phase, "PASS" if d_phase >= 250.0 else "FAIL"))
    lines.append("## Free area [GDS / HAND]\n\n")
    lines.append("Free area before the TIA and CTS outlines: %.1f um2.\n" % free_before)
    lines.append("Largest free rectangles before those outlines:\n\n")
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
    lines.append("\nrx_ctsd_q needs the same outline as rx_ctsd_i, %.1f um2. "
                 "No remaining rectangle holds that outline.\n" % cts_area)
    if rects_after:
        miss = CTS_FLOOR - rects_after[0][0]
        lines.append("The largest remaining rectangle is %.0f um2, %.0f um2 "
                     "below the rx_ctsd floor %.1f um2.\n\n" % (
                         rects_after[0][0], miss, CTS_FLOOR))
    else:
        lines.append("No remaining rectangle reaches the scan floor.\n\n")
    lines.append("## Route channel [GDS]\n\n")
    lines.append("Counted channel is parent route metal outside the block "
                 "rectangles, plus TopMetal1 and TopMetal2 over the RF and LO "
                 "keep-outs. Skipped routes: %s.\n" % (
                     "none" if not skipped else ", ".join(skipped)))
    lines.append("Counted route channel %.4f mm2.\n\n" % (channel_um2 / 1e6))
    lines.append("## Chip art [GDS]\n\n")
    if art:
        lines.append("A 10 um TopMetal2 scan finds a free rectangle of %.0f x %.0f um "
                     "at (%.0f, %.0f)-(%.0f, %.0f). The art was not moved. "
                     "Die cost stays 0 mm2.\n\n" % (
                         art[2] - art[0], art[3] - art[1],
                         art[0], art[1], art[2], art[3]))
    else:
        lines.append("The 10 um TopMetal2 scan finds no free rectangle.\n\n")
    lines.append("## Die margin [GDS / HAND]\n\n")
    lines.append("| Item | Value | Tag |\n|---|---:|---|\n")
    lines.append("| Block and outline area, placed only | %.4f mm2 | GDS / HAND |\n" % (
        block_um2 / 1e6))
    lines.append("| Pin-site pad cells | %.4f mm2 | GDS |\n" % (pad_um2 / 1e6))
    lines.append("| Counted route channel | %.4f mm2 | GDS |\n" % (channel_um2 / 1e6))
    lines.append("| Occupied, placed only | %.4f mm2 | GDS / HAND |\n" % (occupied / 1e6))
    lines.append("| Unplaced rx_ctsd_q outline | %.4f mm2 | HAND |\n" % (missing_um2 / 1e6))
    lines.append("| Occupied with rx_ctsd_q | %.4f mm2 | GDS / HAND |\n" % (
        occupied_all / 1e6))
    lines.append("| Die | 7.8400 mm2 | HAND |\n")
    lines.append("| Margin with rx_ctsd_q | %.2f percent | HAND |\n" % margin_all)
    lines.append("| 5 percent floor | 7.4480 mm2 | HAND |\n\n")
    lines.append("The floorplan is not accepted. rx_ctsd_q has no seat.\n")
    if occupied_all <= floor:
        lines.append("Adding the missing outline area stays at or below the "
                     "7.448 mm2 floor.\n")
    else:
        lines.append("Adding the missing outline area exceeds the 7.448 mm2 floor "
                     "by %.4f mm2.\n" % ((occupied_all - floor) / 1e6))
    summary = os.path.join(OUT, "summary_p417_floorplan.txt")
    with open(summary, "w") as fh:
        fh.writelines(lines)
    print("wrote", summary)
    print("pad_hits", pad_hits)
    print("spacing_fail", spacing_fail)
    print("outline_fail", outline_fail)
    print("skipped", skipped)
    print("channel", channel_um2 / 1e6)
    print("art", art)
    print("occupied", occupied / 1e6, "with_q", occupied_all / 1e6)
    print("dac_need", dac_need, "analog", mos["analog_laid_um2"])
    if (pad_hits or spacing_fail or outline_fail or rf_dist > RF_NEAR_UM
            or d_cp < 250.0 or d_phase < 250.0):
        raise SystemExit("placed-block check failed")


if __name__ == "__main__":
    build()
