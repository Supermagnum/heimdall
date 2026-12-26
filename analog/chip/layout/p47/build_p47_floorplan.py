#!/usr/bin/env python3
"""P4.7 one-chip floorplan at 2.8 mm with a rough top-level route.

Signed leaf GDS cells stay unchanged. Placement, pad ring, HAND rectangles
and parent routes are new. The signed synth_top GDS is not overwritten.

    python3 build_p47_floorplan.py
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
IO_GDS = "/foss/pdks/ihp-sg13g2/libs.ref/sg13g2_io/gds/sg13g2_io.gds"

import klayout.db as db  # noqa: E402

DIE = 2800.0
PAD_DEPTH = 180.0
CELL = "chip_p47"
SYNTH = "synth_top_p47"

# Bbox lower-left on the 2800 um die. Signed sizes measured from GDS.
# HAND rectangles: TX path, VHF TX modulator, phase1l, regulators.
PLACE = {
    "rx_lna": (0.00, 0.00, 0),
    "tx_uhf_path": (1230.04, 0.00, 0),
    "lo_vhf_top": (1287.30, 620.00, 180),
    "rx_mixer_vhf": (773.32, 620.00, 0),
    "tx_mod_vhf": (773.32, 932.51, 0),
    "rx_tia_aaf_iq": (0.00, 593.43, 0),
    "rx_ctsd_i": (950.00, 1770.00, 0),
    "rx_ctsd_q": (643.06, 1235.30, 0),
    "vco_top": (2172.82, 1448.76, 0),
    "vr_lo": (0.00, 1960.26, 0),
    "lo_uhf_top": (606.01, 1772.72, 0),
    "rx_mixer_uhf": (176.03, 2320.13, 0),
    "pll_analog_top": (1620.34, 2233.84, 0),
    "pll_dig_slow": (518.90, 718.39, 0),
    "pll_mmd23_a": (982.89, 2424.66, 0),
    "pll_mmd23_b": (1300.37, 2506.04, 0),
    "pll_bandcal_rip": (1449.16, 483.78, 0),
    "phase1l": (1587.30, 1440.06, 0),
    "ldo_vr_ana1": (536.51, 1091.89, 0),
    "ldo_vr_ana2": (1347.48, 1550.60, 0),
    "ldo_vr_dig": (1304.86, 1424.85, 0),
    "ldo_vr_pa": (1643.75, 2041.14, 0),
    "bandgap": (106.17, 2619.64, 0),
    "por": (1364.78, 2718.23, 0),
    "level_shift": (405.11, 2573.48, 0),
}

HAND_SIZE = {
    "tx_uhf_path": (1520.00, 478.42),
    "tx_mod_vhf": (493.98, 292.51),
    "phase1l": (582.77, 582.77),
    "ldo_vr_ana1": (200.00, 125.00),
    "ldo_vr_ana2": (200.00, 125.00),
    "ldo_vr_dig": (160.00, 125.00),
    "ldo_vr_pa": (160.00, 125.00),
    "bandgap": (120.00, 120.00),
    "por": (80.00, 80.00),
    "level_shift": (180.00, 80.00),
}

GDS = {
    "rx_lna": ("analog/rx/layout/p38/out/rx_lna.gds.gz", "rx_lna"),
    "rx_mixer_vhf": ("analog/rx/layout/p38/out/rx_mixer_vhf.gds.gz", "rx_mixer_vhf"),
    "rx_mixer_uhf": ("analog/rx/layout/p38/out/rx_mixer_uhf.gds.gz", "rx_mixer_uhf"),
    "rx_tia_aaf_iq": ("analog/rx/layout/p38/out/rx_tia_aaf_iq.gds.gz", "rx_tia_aaf_iq"),
    "rx_ctsd_i": ("analog/rx/layout/p38/out/rx_ctsd.gds.gz", "rx_ctsd"),
    "rx_ctsd_q": ("analog/rx/layout/p38/out/rx_ctsd.gds.gz", "rx_ctsd"),
    "lo_vhf_top": ("analog/lo/layout/p274b/out/lo_vhf_top.gds.gz", "lo_vhf_top"),
    "lo_uhf_top": ("analog/lo/layout/p274b/out/lo_uhf_top.gds.gz", "lo_uhf_top"),
    "vco_top": ("analog/vco/layout/p272c/out/vco_top.gds.gz", "vco_top"),
    "vr_lo": ("analog/vco/layout/p27_vr_lo/out/vr_lo.gds.gz", "vr_lo"),
    "pll_analog_top": ("analog/pll/layout/p275a/out/pll_analog_top.gds.gz", "pll_analog_top"),
    "pll_dig_slow": ("analog/pll/layout/p275a/out/pll_dig_slow.gds.gz", "pll_dig_slow"),
    "pll_mmd23_a": ("analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    "pll_mmd23_b": ("analog/pll/layout/p275a/out/pll_mmd23.gds.gz", "pll_mmd23"),
    "pll_bandcal_rip": ("analog/pll/layout/p275a/out/pll_bandcal_rip.gds.gz", "pll_bandcal_rip"),
}

# SX1255 pin map on the p27 edges: north pins 1-8, south pins 25-32.
# West edge carries pins 17-24, east edge pins 9-16.
PINS = {
    "N": [(1, "VR_PA"), (2, "VBAT1"), (3, "VR_ANA1"), (4, "GND"),
          (5, "VR_DIG"), (6, "XTA"), (7, "GND"), (8, "XTB")],
    "E": [(9, "RESET"), (10, "CLK_OUT"), (11, "CLK_IN"), (12, "Q_IN"),
          (13, "I_IN"), (14, "Q_OUT"), (15, "I_OUT"), (16, "VBAT2")],
    "S": [(25, "VR_ANA2"), (26, "GND"), (27, "RF_IN"), (28, "GND"),
          (29, "RF_ON"), (30, "RF_OP"), (31, "GND"), (32, "VBAT3")],
    "W": [(24, "DIO3"), (23, "DIO2"), (22, "DIO1"), (21, "DIO0"),
          (20, "NSS"), (19, "MOSI"), (18, "MISO"), (17, "SCK")],
}

PIN_CELL = {
    "VR_PA": "sg13g2_IOPadAnalog",
    "VR_ANA1": "sg13g2_IOPadAnalog",
    "VR_ANA2": "sg13g2_IOPadAnalog",
    "VR_DIG": "sg13g2_IOPadVdd",
    "VBAT1": "sg13g2_IOPadVdd",
    "VBAT2": "sg13g2_IOPadVdd",
    "VBAT3": "sg13g2_IOPadVdd",
    "GND": "sg13g2_IOPadVss",
    "RF_IN": "sg13g2_IOPadAnalog",
    "RF_ON": "sg13g2_IOPadAnalog",
    "RF_OP": "sg13g2_IOPadAnalog",
    "RESET": "sg13g2_IOPadIn",
    "CLK_OUT": "sg13g2_IOPadOut4mA",
    "CLK_IN": "sg13g2_IOPadIn",
    "Q_IN": "sg13g2_IOPadIn",
    "I_IN": "sg13g2_IOPadIn",
    "Q_OUT": "sg13g2_IOPadOut4mA",
    "I_OUT": "sg13g2_IOPadOut4mA",
    "XTA": "sg13g2_IOPadAnalog",
    "XTB": "sg13g2_IOPadAnalog",
    "DIO0": "sg13g2_IOPadOut4mA",
    "DIO1": "sg13g2_IOPadOut4mA",
    "DIO2": "sg13g2_IOPadIn",
    "DIO3": "sg13g2_IOPadIn",
    "NSS": "sg13g2_IOPadIn",
    "MOSI": "sg13g2_IOPadIn",
    "MISO": "sg13g2_IOPadOut4mA",
    "SCK": "sg13g2_IOPadIn",
}

ROUTE_LAYER = 134  # TopMetal2 drawing
SIG_LAYER = 30     # Metal3 drawing
HAND_LAYER = 189
TEXT_LAYER = 63


def load_gz(ly, path, hint):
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
    src_top = src.cell(hint)
    if src_top is None:
        src_top = src.top_cell()
    cid = ly.add_cell(hint)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = hint
    return cid


def xform_bbox(bb, rot):
    pts = [(bb.left, bb.bottom), (bb.right, bb.bottom),
           (bb.right, bb.top), (bb.left, bb.top)]
    out = []
    for x, y in pts:
        if rot == 0:
            out.append((x, y))
        elif rot == 90:
            out.append((-y, x))
        elif rot == 180:
            out.append((-x, -y))
        elif rot == 270:
            out.append((y, -x))
        else:
            raise ValueError(rot)
    xs = [p[0] for p in out]
    ys = [p[1] for p in out]
    return min(xs), min(ys), max(xs), max(ys)


def place_cell(top, ly, cid, rot, x_ll, y_ll):
    cell = ly.cell(cid)
    bb = cell.bbox().to_dtype(ly.dbu)
    tb = xform_bbox(bb, rot)
    # Instance origin that puts the transformed bbox lower-left at (x_ll, y_ll).
    ox = x_ll - tb[0]
    oy = y_ll - tb[1]
    trans = db.DTrans(rot // 90, False, db.DVector(ox, oy))
    top.insert(db.DCellInstArray(cid, trans))
    placed = (x_ll, y_ll, x_ll + (tb[2] - tb[0]), y_ll + (tb[3] - tb[1]))
    return placed, (ox, oy)


def rect(top, ly, layer, x0, y0, x1, y1):
    top.shapes(ly.layer(layer, 0)).insert(db.DBox(x0, y0, x1, y1))


def wire(top, ly, layer, x0, y0, x1, y1, width):
    hw = 0.5 * width
    if abs(x0 - x1) < 1e-6:
        rect(top, ly, layer, x0 - hw, min(y0, y1) - hw, x0 + hw, max(y0, y1) + hw)
    elif abs(y0 - y1) < 1e-6:
        rect(top, ly, layer, min(x0, x1) - hw, y0 - hw, max(x0, x1) + hw, y0 + hw)
    else:
        raise ValueError("route segment is not orthogonal")


def route_l(top, ly, layer, a, b, width):
    mid = (b[0], a[1])
    wire(top, ly, layer, a[0], a[1], mid[0], mid[1], width)
    wire(top, ly, layer, mid[0], mid[1], b[0], b[1], width)


def centre(bb):
    return (0.5 * (bb[0] + bb[2]), 0.5 * (bb[1] + bb[3]))


def edge_gap(a, b):
    dx = max(0.0, max(a[0] - b[2], b[0] - a[2]))
    dy = max(0.0, max(a[1] - b[3], b[1] - a[3]))
    if dx == 0.0 and dy == 0.0:
        return 0.0
    if dx == 0.0:
        return dy
    if dy == 0.0:
        return dx
    return (dx * dx + dy * dy) ** 0.5


def overlap_area(a, b):
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    if dx > 0 and dy > 0:
        return dx * dy
    return 0.0


def pad_cell_for(name):
    return PIN_CELL[name]


def place_pads(top, ly, io):
    """Place a 32-pad ring. Returns pad records and the ring region."""
    records = []
    corner = io.cell("sg13g2_Corner")
    # Corners sit on the die corners. Rotation chosen so the 180.62 box stays inside.
    corner_place = {
        "SW": (0, 0.0, 0.0),
        "SE": (90, DIE, 0.0),
        "NE": (180, DIE, DIE),
        "NW": (270, 0.0, DIE),
    }
    cid_corner = ly.add_cell("sg13g2_Corner")
    ly.cell(cid_corner).copy_tree(corner)
    ly.cell(cid_corner).name = "sg13g2_Corner"
    for name, (rot, x, y) in corner_place.items():
        # Place by bbox after a trial origin, then shift inside the die.
        trans = db.DTrans(rot // 90, False, db.DVector(x, y))
        inst = top.insert(db.DCellInstArray(cid_corner, trans))
        bb = inst.bbox().to_dtype(ly.dbu)
        dx = 0.0
        dy = 0.0
        if bb.left < 0:
            dx = -bb.left
        if bb.bottom < 0:
            dy = -bb.bottom
        if bb.right > DIE:
            dx = DIE - bb.right
        if bb.top > DIE:
            dy = DIE - bb.top
        if dx or dy:
            top.erase(inst)
            trans = db.DTrans(rot // 90, False, db.DVector(x + dx, y + dy))
            inst = top.insert(db.DCellInstArray(cid_corner, trans))
            bb = inst.bbox().to_dtype(ly.dbu)
        records.append(("corner_" + name, "CORNER",
                        (bb.left, bb.bottom, bb.right, bb.top)))

    pad_w = 81.24
    span0 = 180.62
    span1 = DIE - 180.62
    usable = span1 - span0
    gap = (usable - 8 * pad_w) / 9.0

    def ensure(cell_name):
        if ly.cell(cell_name) is None:
            cid = ly.add_cell(cell_name)
            ly.cell(cid).copy_tree(io.cell(cell_name))
            ly.cell(cid).name = cell_name
        return ly.cell(cell_name).cell_index()

    for side, pins in PINS.items():
        for i, (num, name) in enumerate(pins):
            cell_name = pad_cell_for(name)
            cid = ensure(cell_name)
            along = span0 + gap + i * (pad_w + gap)
            if side == "S":
                rot, origin = 0, (along, 0.0)
            elif side == "N":
                rot, origin = 180, (along + pad_w, DIE)
            elif side == "W":
                rot, origin = 270, (0.0, along + pad_w)
            else:
                rot, origin = 90, (DIE, along)
            # West pin order is south to north in PINS["W"] reversed already
            # as 24..17 from the south. along increases with index, south first
            # only if index 0 is the south-most. PINS["W"] starts at pin 24,
            # which sits toward the south on a west edge. Good.
            trans = db.DTrans(rot // 90, False, db.DVector(*origin))
            inst = top.insert(db.DCellInstArray(cid, trans))
            bb = inst.bbox().to_dtype(ly.dbu)
            dx = dy = 0.0
            if bb.left < -0.01:
                dx = -bb.left
            if bb.bottom < -0.01:
                dy = -bb.bottom
            if bb.right > DIE + 0.01:
                dx = DIE - bb.right
            if bb.top > DIE + 0.01:
                dy = DIE - bb.top
            if dx or dy:
                top.erase(inst)
                trans = db.DTrans(rot // 90, False,
                                  db.DVector(origin[0] + dx, origin[1] + dy))
                inst = top.insert(db.DCellInstArray(cid, trans))
                bb = inst.bbox().to_dtype(ly.dbu)
            records.append((name, num, (bb.left, bb.bottom, bb.right, bb.top)))
            top.shapes(ly.layer(TEXT_LAYER, 0)).insert(
                db.DText("%d_%s" % (num, name),
                         db.DTrans(0.5 * (bb.left + bb.right),
                                   0.5 * (bb.bottom + bb.top))))

    # Fillers close the ring between pads. Use the 2 um filler and clip count.
    filler = "sg13g2_Filler200"
    fid = ensure(filler)
    # Fill the four edge strips with filler instances stepped by 2 um.
    # Overlap with pads is accepted for the ring drawing; area uses the
    # merged ring region, not the instance sum.
    step = 2.0
    x = span0
    while x + step <= span1 + 1e-6:
        top.insert(db.DCellInstArray(fid, db.DTrans(0, False, db.DVector(x, 0.0))))
        top.insert(db.DCellInstArray(
            fid, db.DTrans(2, False, db.DVector(x + step, DIE))))
        x += step
    y = span0
    while y + step <= span1 + 1e-6:
        # R90 maps +y to -x, so the origin sits on the inner edge of the west ring.
        top.insert(db.DCellInstArray(
            fid, db.DTrans(1, False, db.DVector(PAD_DEPTH, y))))
        top.insert(db.DCellInstArray(
            fid, db.DTrans(3, False, db.DVector(DIE - PAD_DEPTH, y + step))))
        y += step
    return records


def build():
    os.makedirs(OUT, exist_ok=True)
    ly = db.Layout()
    ly.dbu = 0.001
    top = ly.create_cell(CELL)
    io = db.Layout()
    io.read(IO_GDS)

    loaded = {}
    placed = {}
    origins = {}
    for name, (rel, hint) in GDS.items():
        key = hint
        if key not in loaded:
            loaded[key] = load_gz(ly, os.path.join(REPO, rel), hint)
        x, y, rot = PLACE[name]
        bb, origin = place_cell(top, ly, loaded[key], rot, x, y)
        placed[name] = bb
        origins[name] = {"origin_um": origin, "rot": rot, "bbox_um": bb}

    for name, size in HAND_SIZE.items():
        x, y, _rot = PLACE[name]
        bb = (x, y, x + size[0], y + size[1])
        rect(top, ly, HAND_LAYER, *bb)
        top.shapes(ly.layer(TEXT_LAYER, 0)).insert(
            db.DText(name, db.DTrans(0.5 * (bb[0] + bb[2]), 0.5 * (bb[1] + bb[3]))))
        placed[name] = bb
        origins[name] = {"origin_um": (x, y), "rot": 0, "bbox_um": bb,
                         "hand": True}

    pads = place_pads(top, ly, io)

    # Rough global route. Supply straps are 10 um TopMetal2. Signals are
    # 2 um Metal3. This is a length and area measure, not a DRC route.
    routes = []

    def add_route(net, a, b, layer, width):
        route_l(top, ly, layer, a, b, width)
        length = abs(a[0] - b[0]) + abs(a[1] - b[1])
        routes.append((net, length, width, layer))

    pad_xy = {}
    for name, num, bb in pads:
        if name.startswith("corner_"):
            continue
        pad_xy[name] = centre(bb)

    # Supply grid.
    for x in (400.0, 900.0, 1400.0, 1900.0, 2400.0):
        wire(top, ly, ROUTE_LAYER, x, 200.0, x, 2600.0, 10.0)
        routes.append(("vss_grid", 2400.0, 10.0, ROUTE_LAYER))
    for y in (400.0, 900.0, 1400.0, 1900.0, 2400.0):
        wire(top, ly, ROUTE_LAYER, 200.0, y, 2600.0, y, 10.0)
        routes.append(("vdd_grid", 2400.0, 10.0, ROUTE_LAYER))

    links = [
        ("RF_IN", "RF_IN", "rx_lna", SIG_LAYER, 4.0),
        ("rf_lna_vhf", "rx_lna", "rx_mixer_vhf", SIG_LAYER, 4.0),
        ("rf_lna_uhf", "rx_lna", "rx_mixer_uhf", SIG_LAYER, 4.0),
        ("vhf_lo", "lo_vhf_top", "rx_mixer_vhf", SIG_LAYER, 2.0),
        ("vhf_lo_tx", "lo_vhf_top", "tx_mod_vhf", SIG_LAYER, 2.0),
        ("uhf_lo", "lo_uhf_top", "rx_mixer_uhf", SIG_LAYER, 2.0),
        ("if_vhf", "rx_mixer_vhf", "rx_tia_aaf_iq", SIG_LAYER, 2.0),
        ("if_uhf", "rx_mixer_uhf", "rx_tia_aaf_iq", SIG_LAYER, 2.0),
        ("bb_i", "rx_tia_aaf_iq", "rx_ctsd_i", SIG_LAYER, 2.0),
        ("bb_q", "rx_tia_aaf_iq", "rx_ctsd_q", SIG_LAYER, 2.0),
        ("tx_rf_op", "tx_uhf_path", "RF_OP", SIG_LAYER, 4.0),
        ("tx_rf_on", "tx_uhf_path", "RF_ON", SIG_LAYER, 4.0),
        ("tx_vhf", "tx_mod_vhf", "tx_uhf_path", SIG_LAYER, 2.0),
        ("vr_ana1", "VR_ANA1", "ldo_vr_ana1", ROUTE_LAYER, 10.0),
        ("vr_ana1_vco", "ldo_vr_ana1", "vco_top", ROUTE_LAYER, 10.0),
        ("vr_ana1_pll", "ldo_vr_ana1", "pll_analog_top", ROUTE_LAYER, 10.0),
        ("vr_lo", "vr_lo", "lo_vhf_top", ROUTE_LAYER, 10.0),
        ("vr_ana2", "VR_ANA2", "ldo_vr_ana2", ROUTE_LAYER, 10.0),
        ("vr_ana2_rx", "ldo_vr_ana2", "rx_ctsd_i", ROUTE_LAYER, 10.0),
        ("vr_ana2_tx", "ldo_vr_ana2", "tx_uhf_path", ROUTE_LAYER, 10.0),
        ("vr_dig", "VR_DIG", "ldo_vr_dig", ROUTE_LAYER, 10.0),
        ("vr_dig_p1", "ldo_vr_dig", "phase1l", ROUTE_LAYER, 10.0),
        ("vr_pa", "VR_PA", "ldo_vr_pa", ROUTE_LAYER, 10.0),
        ("vr_pa_tx", "ldo_vr_pa", "tx_uhf_path", ROUTE_LAYER, 10.0),
        ("spi", "SCK", "phase1l", SIG_LAYER, 1.0),
        ("i2s", "I_OUT", "phase1l", SIG_LAYER, 1.0),
        ("vtune", "pll_analog_top", "vco_top", SIG_LAYER, 2.0),
        ("div", "lo_uhf_top", "pll_analog_top", SIG_LAYER, 2.0),
    ]
    for net, src, dst, layer, width in links:
        a = pad_xy[src] if src in pad_xy else centre(placed[src])
        b = pad_xy[dst] if dst in pad_xy else centre(placed[dst])
        add_route(net, a, b, layer, width)

    # Die outline.
    rect(top, ly, 189, 0.0, 0.0, DIE, 0.5)
    rect(top, ly, 189, 0.0, DIE - 0.5, DIE, DIE)
    rect(top, ly, 189, 0.0, 0.0, 0.5, DIE)
    rect(top, ly, 189, DIE - 0.5, 0.0, DIE, DIE)

    gds = os.path.join(OUT, "chip_p47.gds")
    ly.write(gds)
    with open(gds, "rb") as src, gzip.open(gds + ".gz", "wb") as dst:
        shutil.copyfileobj(src, dst)
    os.remove(gds)

    # Route metal area from the parent shapes only.
    # Parent shapes only. A recursive query would count leaf metal.
    route_region = db.Region()
    for layer in (ROUTE_LAYER, SIG_LAYER):
        route_region += db.Region(top.shapes(ly.layer(layer, 0)))
    route_region.merge()
    route_um2 = route_region.area() * ly.dbu * ly.dbu

    block_region = db.Region()
    for bb in placed.values():
        block_region.insert(db.DBox(*bb).to_itype(ly.dbu))
    block_region.merge()
    outside = route_region - block_region
    outside_um2 = outside.area() * ly.dbu * ly.dbu

    # Pad ring region: die minus core inset by pad depth.
    ring = db.Region()
    ring.insert(db.DBox(0, 0, DIE, DIE).to_itype(ly.dbu))
    ring -= db.Region(db.DBox(PAD_DEPTH, PAD_DEPTH,
                              DIE - PAD_DEPTH, DIE - PAD_DEPTH).to_itype(ly.dbu))
    ring_um2 = ring.area() * ly.dbu * ly.dbu

    pad_hits = []
    for name, bb in placed.items():
        hit = 0.0
        # bbox overlap with the 180 um ring
        core = (PAD_DEPTH, PAD_DEPTH, DIE - PAD_DEPTH, DIE - PAD_DEPTH)
        if bb[0] < core[0] or bb[1] < core[1] or bb[2] > core[2] or bb[3] > core[3]:
            # area of block outside core
            inside = overlap_area(bb, core)
            hit = (bb[2] - bb[0]) * (bb[3] - bb[1]) - inside
            pad_hits.append((name, hit))

    # D28 and CP-L2 from placed boxes and local keep-outs.
    vhf = placed["lo_vhf_top"]
    d28 = {}
    for name in ("rx_mixer_vhf", "tx_mod_vhf"):
        m = placed[name]
        d28[name] = {
            "gap_um": vhf[0] - m[2],
            "on_face": m[1] >= vhf[1] - 0.05 and m[3] <= vhf[3] + 0.05,
        }

    vco = origins["vco_top"]
    # origin stored is the instance displacement, not the cell origin after rot 0.
    vox, voy = vco["origin_um"]
    l2 = (vox - 60.1, voy + 500.0, vox + 127.0, voy + 713.8)
    pll = origins["pll_analog_top"]
    pox, poy = pll["origin_um"]
    cp = (pox + 426.0, poy + 205.6, pox + 826.8, poy + 532.1)
    d_cp = edge_gap(cp, l2)
    phase = placed["phase1l"]
    d_p1 = edge_gap(phase, l2)

    overlaps = []
    names = list(placed)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            oa = overlap_area(placed[a], placed[b])
            if oa > 0.01:
                overlaps.append((a, b, oa))

    block_um2 = sum((bb[2] - bb[0]) * (bb[3] - bb[1]) for bb in placed.values())
    # Union so a block that enters the pad ring is not counted twice.
    occ = db.Region()
    for bb in placed.values():
        occ.insert(db.DBox(*bb).to_itype(ly.dbu))
    occ += ring
    occ += outside
    occ.merge()
    occupied = occ.area() * ly.dbu * ly.dbu
    die_um2 = DIE * DIE
    margin = 100.0 * (1.0 - occupied / die_um2)
    floor_ok = occupied <= 7.448e6

    summary = os.path.join(OUT, "summary_p47_floorplan.txt")
    lines = []
    lines.append("# P4.7 one-chip floorplan and rough top-level route\n\n")
    lines.append("Die 2800 x 2800 um. Signed leaf GDS unchanged. ")
    lines.append("Pad cells from sg13g2_io, PDK a49358cc [GDS].\n")
    lines.append("South edge carries pins 25-32 so RF_IN pin 27 and ")
    lines.append("RF_OP pin 30 sit on the south edge [HAND from spec/p27-floorplan.md].\n\n")
    lines.append("## Placement [GDS / HAND]\n\n")
    lines.append("| block | x0 | y0 | x1 | y1 | rot | tag |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---|\n")
    for name, bb in placed.items():
        tag = "HAND" if name in HAND_SIZE else "GDS"
        rot = PLACE[name][2]
        lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %d | %s |\n" % (
            name, bb[0], bb[1], bb[2], bb[3], rot, tag))
    lines.append("\nOverlaps: %s\n" % ("none" if not overlaps else overlaps))
    lines.append("synth_top blocks sit inside 2800 um: %s\n" % (
        "yes" if all(placed[n][2] <= DIE and placed[n][3] <= DIE
                     for n in ("vco_top", "lo_vhf_top", "lo_uhf_top", "vr_lo",
                               "pll_analog_top", "pll_dig_slow",
                               "pll_mmd23_a", "pll_mmd23_b",
                               "pll_bandcal_rip")) else "no"))
    lines.append("\n## D28 and keep-outs [GDS]\n\n")
    for name, rec in d28.items():
        lines.append("- %s to lo_vhf west face gap %.2f um, on face %s\n" % (
            name, rec["gap_um"], "yes" if rec["on_face"] else "no"))
    lines.append("- CP to L2n0 %.2f um, gate 250 um, %s\n" % (
        d_cp, "PASS" if d_cp >= 250.0 else "FAIL"))
    lines.append("- phase1l to L2n0 %.2f um. Phase 2 note asked about 500-800 um.\n" % d_p1)
    lines.append("- L2n0 pocket (%.2f, %.2f)-(%.2f, %.2f)\n" % l2)
    lines.append("- CP box (%.2f, %.2f)-(%.2f, %.2f)\n" % cp)
    lines.append("\n## Pad ring [GDS]\n\n")
    lines.append("IO pad depth 180.00 um. Corner 180.62 um. ")
    lines.append("Ring bbox area %.4f mm2.\n" % (ring_um2 / 1e6))
    lines.append("Core inside the pad ring is %.2f x %.2f um, %.4f mm2.\n" % (
        DIE - 2 * PAD_DEPTH, DIE - 2 * PAD_DEPTH,
        ((DIE - 2 * PAD_DEPTH) ** 2) / 1e6))
    lines.append("Placed block rectangles %.4f mm2.\n" % (block_um2 / 1e6))
    lines.append("Blocks that enter the pad ring:\n")
    for name, hit in pad_hits:
        lines.append("- %s outside core %.1f um2\n" % (name, hit))
    lines.append("\n## Rough route [GDS]\n\n")
    lines.append("TopMetal2 supply width 10 um. Metal3 signal width 1-4 um.\n")
    lines.append("Drawn route metal %.4f mm2.\n" % (route_um2 / 1e6))
    lines.append("Route metal outside block rectangles %.4f mm2.\n" % (outside_um2 / 1e6))
    lines.append("P4.6 route budget for the 5 percent floor was 0.3655 mm2.\n")
    lines.append("Drawn route metal vs that budget: %s\n" % (
        "within" if route_um2 <= 0.3655e6 else "over"))
    lines.append("\n| net | length um | width um |\n|---|---:|---:|\n")
    for net, length, width, _layer in routes:
        lines.append("| %s | %.1f | %.1f |\n" % (net, length, width))
    lines.append("\n## Die margin [GDS / HAND]\n\n")
    lines.append("Occupied estimate = block rectangles + pad-ring bbox + ")
    lines.append("route metal outside blocks.\n")
    lines.append("Occupied %.4f mm2. Die 7.8400 mm2. Margin %.2f percent.\n" % (
        occupied / 1e6, margin))
    lines.append("5 percent floor needs occupied at or below 7.448 mm2: %s\n" % (
        "PASS" if floor_ok else "FAIL"))
    lines.append("Pad-ring fit: FAIL. %d blocks enter the 180 um IO ring. " % len(pad_hits))
    lines.append("The core is 5.9536 mm2 and the placed rectangles are %.4f mm2.\n" % (
        block_um2 / 1e6))
    lines.append("The union margin counts blocks that sit in the pad ring.\n")
    open(summary, "w").write("".join(lines))

    place_json = {
        "die_um": DIE,
        "placed": {k: list(v) for k, v in placed.items()},
        "origins": origins,
        "l2_bbox_um": list(l2),
        "cp_bbox_um": list(cp),
        "d_cp_l2_um": d_cp,
        "route_metal_mm2": route_um2 / 1e6,
        "route_outside_mm2": outside_um2 / 1e6,
        "pad_ring_mm2": ring_um2 / 1e6,
        "block_rect_mm2": block_um2 / 1e6,
        "occupied_mm2": occupied / 1e6,
        "margin_pct": margin,
        "pad_hits": pad_hits,
        "overlaps": overlaps,
    }
    with open(os.path.join(OUT, "p47_place.json"), "w") as fh:
        json.dump(place_json, fh, indent=2)
    print("wrote", summary)
    print("route_mm2", route_um2 / 1e6, "outside", outside_um2 / 1e6)
    print("occupied", occupied / 1e6, "margin", margin)
    print("cp_l2", d_cp, "pad_hits", len(pad_hits), "overlaps", overlaps)
    return place_json


if __name__ == "__main__":
    build()
