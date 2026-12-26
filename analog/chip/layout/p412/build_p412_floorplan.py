#!/usr/bin/env python3
"""P4.12 rigid blocks first, HAND free shape, one-chip floorplan at 2.8 mm.

IHP IO cells sit only at the 32 SX1255 pin sites. Digital and supply pads
are clustered. RF pads stay near the package leads. Signed leaf GDS cells
stay unchanged. The signed synth_top GDS is not overwritten.

    python3 build_p412_floorplan.py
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
PAD_W = 81.24
SPACING = 8.0
CELL = "chip_p412"
PAD_GAP = 20.0
BOND_OUT_UM = 1050.0
BOND_ANGLE_MAX = 45.0
BOND_LEN_MAX = 2500.0
RF_NEAR_UM = 50.0
RF_PINS = {27, 29, 30}
RF_GND_PINS = {26, 28, 31}
CORE = (PAD_DEPTH, PAD_DEPTH, DIE - PAD_DEPTH, DIE - PAD_DEPTH)

HAND_SIZE = {
    "tx_uhf_path": (1209.285714, 560.00),
    "pa_driver": (223.61, 223.61),
    "tx_mod_vhf": (493.98, 292.51),
    "phase1l": (582.77, 582.77),
    "ldo_vr_ana1": (200.00, 125.00),
    "ldo_vr_ana2": (200.00, 125.00),
    "ldo_vr_dig": (160.00, 125.00),
    "ldo_vr_pa": (160.00, 125.00),
    "bandgap": (120.00, 120.00),
    "por": (80.00, 80.00),
    "level_shift": (180.00, 80.00),
    "esd_vr_ana1": (82.00, 24.00),
    "esd_vr_ana2": (82.00, 24.00),
    "esd_vr_dig": (82.00, 24.00),
    "esd_vr_pa": (82.00, 24.00),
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

# Package land, pin 1 at the upper left, counter-clockwise.
# Die coordinates: origin lower left, y up. Lead along-edge values are the
# package pad centres mapped onto the die, from the KiCad footprint [HAND].
# West pins 1-8 run north to south. South pins 9-16 run west to east.
# East pins 17-24 run south to north. North pins 25-32 run east to west.
PINS = {
    "W": [(1, "VR_PA"), (2, "VBAT1"), (3, "VR_ANA1"), (4, "GND"),
          (5, "VR_DIG"), (6, "XTA"), (7, "GND"), (8, "XTB")],
    "S": [(9, "RESET"), (10, "CLK_OUT"), (11, "CLK_IN"), (12, "Q_IN"),
          (13, "I_IN"), (14, "Q_OUT"), (15, "I_OUT"), (16, "VBAT2")],
    "E": [(17, "SCK"), (18, "MISO"), (19, "MOSI"), (20, "NSS"),
          (21, "DIO0"), (22, "DIO1"), (23, "DIO2"), (24, "DIO3")],
    "N": [(32, "VBAT3"), (31, "GND"), (30, "RF_OP"), (29, "RF_ON"),
          (28, "GND"), (27, "RF_IN"), (26, "GND"), (25, "VR_ANA2")],
}

# Package pad centre along the edge, die um. KiCad Y is down, so die y flips.
LEAD = {
    1: 3150.0, 2: 2650.0, 3: 2150.0, 4: 1650.0,
    5: 1150.0, 6: 650.0, 7: 150.0, 8: -350.0,
    9: -350.0, 10: 150.0, 11: 650.0, 12: 1150.0,
    13: 1650.0, 14: 2150.0, 15: 2650.0, 16: 3150.0,
    17: -350.0, 18: 150.0, 19: 650.0, 20: 1150.0,
    21: 1650.0, 22: 2150.0, 23: 2650.0, 24: 3150.0,
    25: 3150.0, 26: 2650.0, 27: 2150.0, 28: 1650.0,
    29: 1150.0, 30: 650.0, 31: 150.0, 32: -350.0,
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

ROUTE_LAYER = 134
SIG_LAYER = 30
HAND_LAYER = 189
TEXT_LAYER = 63
ESD_LAYER = 134

# Keep-outs where TopMetal1 / TopMetal2 route metal still counts.
RF_LO = (
    "rx_lna", "rx_mixer_vhf", "rx_mixer_uhf", "tx_mod_vhf",
    "lo_vhf_top", "lo_uhf_top", "tx_uhf_path", "pa_driver",
)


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
    src_top = src.cell(hint) or src.top_cell()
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
    wire(top, ly, layer, a[0], a[1], b[0], a[1], width)
    wire(top, ly, layer, b[0], a[1], b[0], b[1], width)


def centre(bb):
    return (0.5 * (bb[0] + bb[2]), 0.5 * (bb[1] + bb[3]))


def route_point(name, pad_xy, origins, placed):
    if name in pad_xy:
        return pad_xy[name]
    rec = origins.get(name)
    if rec is not None and "route_um" in rec:
        return rec["route_um"]
    return centre(placed[name])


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
    if dx > 0.0 and dy > 0.0:
        return dx * dy
    return 0.0


def inflate(bb, gap):
    return (bb[0] - gap, bb[1] - gap, bb[2] + gap, bb[3] + gap)


def ensure_cell(ly, io, cell_name):
    if ly.cell(cell_name) is None:
        cid = ly.add_cell(cell_name)
        ly.cell(cid).copy_tree(io.cell(cell_name))
        ly.cell(cid).name = cell_name
    return ly.cell(cell_name).cell_index()


def bond_metrics(center, lead):
    import math
    lateral = center - lead
    length = math.hypot(BOND_OUT_UM, lateral)
    angle = math.degrees(math.atan2(abs(lateral), BOND_OUT_UM))
    return lateral, length, angle


def allowed_center(num):
    import math
    half = 0.5 * PAD_W
    lead = LEAD[num]
    # Angle limit and length limit, then keep the pad on the die.
    lat_ang = BOND_OUT_UM * math.tan(math.radians(BOND_ANGLE_MAX))
    lat_len = math.sqrt(max(0.0, BOND_LEN_MAX ** 2 - BOND_OUT_UM ** 2))
    # Keep 2 um inside the angle limit so the placed pad centre stays
    # at or below BOND_ANGLE_MAX after the cell is snapped onto the die.
    lat = min(lat_ang, lat_len) - 2.0
    lo = max(half, lead - lat)
    hi = min(DIE - half, lead + lat)
    return lo, hi


def natural_center(num):
    lo, hi = allowed_center(num)
    return min(hi, max(lo, LEAD[num]))


def place_side_centers(side, pins):
    """Return pad centers along the edge, in increasing coordinate order."""
    ordered = sorted(pins, key=lambda p: LEAD[p[0]])
    pitch = PAD_W + PAD_GAP
    centers = {}
    if side == "N":
        # RF pads and their ground neighbours stay near the straight site.
        # West and east pads stay out of this band, so the north corner
        # pads can keep the straight site.
        prev = None
        for num, _name in ordered:
            lo, hi = allowed_center(num)
            want = natural_center(num)
            if prev is not None:
                want = max(want, prev + pitch)
            if want > hi + 1e-6:
                raise SystemExit("pad %d cannot meet the bond-wire limits" % num)
            centers[num] = min(hi, max(lo, want))
            prev = centers[num]
        return centers

    # Cluster every pad except the last toward the low end. The last pad
    # moves to the high end, inside the bond-wire limits, and opens one gap.
    # West and east pads stay out of the north and south pad bands.
    prev = None
    for num, _name in ordered[:-1]:
        lo, hi = allowed_center(num)
        if side in ("W", "E"):
            lo = max(lo, PAD_DEPTH + 0.5 * PAD_W + 1.0)
            hi = min(hi, DIE - PAD_DEPTH - 0.5 * PAD_W - 1.0)
        want = lo if prev is None else max(lo, prev + pitch)
        if want > hi + 1e-6:
            raise SystemExit("pad %d cannot meet the bond-wire limits" % num)
        centers[num] = want
        prev = want
    last = ordered[-1][0]
    lo, hi = allowed_center(last)
    if side in ("W", "E"):
        hi = min(hi, DIE - PAD_DEPTH - 0.5 * PAD_W - 1.0)
    want = hi
    if prev is not None and want < prev + pitch - 1e-6:
        raise SystemExit("pad %d cannot open the cluster gap" % last)
    centers[last] = want
    return centers


def place_pads(top, ly, io):
    """Place the 32 pads. RF pads stay near the package leads."""
    records = []
    for side, pins in PINS.items():
        centers = place_side_centers(side, pins)
        for num, name in pins:
            cell_name = PIN_CELL[name]
            cid = ensure_cell(ly, io, cell_name)
            center = centers[num]
            along = center - 0.5 * PAD_W
            if side == "S":
                rot, origin = 0, (along, 0.0)
            elif side == "N":
                rot, origin = 180, (along + PAD_W, DIE)
            elif side == "W":
                rot, origin = 270, (0.0, along + PAD_W)
            else:
                rot, origin = 90, (DIE, along)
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
            if side in ("S", "N"):
                got = 0.5 * (bb.left + bb.right)
            else:
                got = 0.5 * (bb.bottom + bb.top)
            lateral, length, angle = bond_metrics(got, LEAD[num])
            records.append({
                "name": name,
                "num": num,
                "side": side,
                "bbox": (bb.left, bb.bottom, bb.right, bb.top),
                "center": got,
                "lead": LEAD[num],
                "lateral_um": lateral,
                "bond_um": length,
                "angle_deg": angle,
            })
            top.shapes(ly.layer(TEXT_LAYER, 0)).insert(
                db.DText("%d_%s" % (num, name),
                         db.DTrans(0.5 * (bb.left + bb.right),
                                   0.5 * (bb.bottom + bb.top))))
    return records, PAD_GAP


def pad_gaps(pad_records):
    """Free intervals between pad cells on each edge, inside the die."""
    gaps = {"S": [], "N": [], "W": [], "E": []}
    for side in gaps:
        spans = []
        for rec in pad_records:
            if rec["side"] != side:
                continue
            bb = rec["bbox"]
            if side in ("S", "N"):
                spans.append((bb[0], bb[2]))
            else:
                spans.append((bb[1], bb[3]))
        spans.sort()
        cursor = 0.0
        for a, b in spans:
            if a - cursor > 1.0:
                gaps[side].append((cursor, a))
            cursor = max(cursor, b)
        if DIE - cursor > 1.0:
            gaps[side].append((cursor, DIE))
    return gaps


def fits_gap(w, h, gap_w):
    return w <= gap_w + 1e-6 or h <= gap_w + 1e-6


class Packer:
    def __init__(self, pads):
        self.pads = pads
        self.placed = {}
        self.rot = {}

    def hits_pad(self, bb):
        return any(overlap_area(bb, p) > 0.01 for p in self.pads)

    def hits_block(self, bb, skip=()):
        grown = inflate(bb, SPACING)
        for name, other in self.placed.items():
            if name in skip:
                continue
            if overlap_area(grown, other) > 0.01:
                return True
        return False

    def inside_die(self, bb):
        return (bb[0] >= -0.01 and bb[1] >= -0.01
                and bb[2] <= DIE + 0.01 and bb[3] <= DIE + 0.01)

    def inside_core(self, bb):
        return (bb[0] >= CORE[0] - 0.01 and bb[1] >= CORE[1] - 0.01
                and bb[2] <= CORE[2] + 0.01 and bb[3] <= CORE[3] + 0.01)

    def legal(self, bb, core_only):
        if not self.inside_die(bb):
            return False
        if core_only and not self.inside_core(bb):
            return False
        if self.hits_pad(bb) or self.hits_block(bb):
            return False
        return True

    def search(self, w, h, core_only, step=10.0):
        x0 = CORE[0] if core_only else 0.0
        y0 = CORE[1] if core_only else 0.0
        x1 = (CORE[2] - w) if core_only else (DIE - w)
        y1 = (CORE[3] - h) if core_only else (DIE - h)
        y = y0
        while y <= y1 + 1e-6:
            x = x0
            while x <= x1 + 1e-6:
                bb = (x, y, x + w, y + h)
                if self.legal(bb, core_only):
                    return bb
                x += step
            y += step
        return None

    def search_prefer_clear(self, w, h, step=8.0):
        """Pad-clear seat first, then the seat with the least pad overlap."""
        clear = self.search(w, h, core_only=False, step=step)
        if clear is not None:
            return clear, 0.0
        return self.search_min_pad(w, h, step=step)

    def search_min_pad(self, w, h, step=10.0):
        best = None
        best_hit = 1e99
        y = 0.0
        while y <= DIE - h + 1e-6:
            x = 0.0
            while x <= DIE - w + 1e-6:
                bb = (x, y, x + w, y + h)
                if self.inside_die(bb) and not self.hits_block(bb):
                    hit = sum(overlap_area(bb, p) for p in self.pads)
                    if hit < best_hit:
                        best_hit = hit
                        best = bb
                        if hit <= 0.01:
                            return bb, hit
                x += step
            y += step
        return best, best_hit


def measure_sizes(ly):
    sizes = dict(HAND_SIZE)
    for name, (rel, hint) in GDS.items():
        key = hint
        if ly.cell(key) is None:
            load_gz(ly, os.path.join(REPO, rel), hint)
        bb = ly.cell(key).bbox().to_dtype(ly.dbu)
        sizes[name] = (bb.width(), bb.height())
    return sizes


def place_gap_block(packer, name, w, h, gaps, rot_ok=True):
    """Seat a narrow block in an inter-pad gap, wholly inside the pad depth."""
    options = [(w, h, 0)]
    if rot_ok and abs(w - h) > 0.01:
        options.append((h, w, 90))
    for side, intervals in gaps.items():
        for a, b in intervals:
            gap_w = b - a
            for ww, hh, rot in options:
                along = ww if side in ("S", "N") else hh
                inward = hh if side in ("S", "N") else ww
                if along > gap_w - 2.0:
                    continue
                start = a + 0.5 * (gap_w - along)
                if side == "S":
                    bb = (start, 1.0, start + ww, 1.0 + hh)
                elif side == "N":
                    bb = (start, DIE - 1.0 - hh, start + ww, DIE - 1.0)
                elif side == "W":
                    bb = (1.0, start, 1.0 + ww, start + hh)
                else:
                    bb = (DIE - 1.0 - ww, start, DIE - 1.0, start + hh)
                if not packer.inside_die(bb):
                    continue
                if packer.legal(bb, core_only=False):
                    packer.placed[name] = bb
                    packer.rot[name] = rot
                    return True
    return False


FIXED_ROT = {
    "lo_vhf_top", "rx_mixer_vhf", "tx_mod_vhf",
    "lo_uhf_top", "rx_mixer_uhf", "vco_top", "pll_analog_top",
}


def maxrects_place(sizes):
    """Pack every rectangle on the die with no block overlap.

    Rotation is allowed except where a pin face is fixed. Pad collisions
    are allowed: the inset-core area proof shows a pad-clear pack cannot
    hold the current rectangles.
    """
    gap = SPACING
    die1 = DIE - 4.0
    free = [(4.0, 4.0, die1, die1)]
    vhf_w, vhf_h = sizes["lo_vhf_top"]
    mix_w, mix_h = sizes["rx_mixer_vhf"]
    units = {
        "d28": (mix_w + 20.0 + vhf_w, vhf_h),
        "uhf": (max(sizes["lo_uhf_top"][0], sizes["rx_mixer_uhf"][0]),
                sizes["lo_uhf_top"][1] + 20.0 + sizes["rx_mixer_uhf"][1]),
    }
    skip = {
        "lo_vhf_top", "rx_mixer_vhf", "tx_mod_vhf",
        "lo_uhf_top", "rx_mixer_uhf",
    }
    items = list(units.items())
    for name, wh in sizes.items():
        if name not in skip:
            items.append((name, wh))
    items.sort(key=lambda t: -(t[1][0] * t[1][1]))

    def split(fr, occ):
        fx0, fy0, fx1, fy1 = fr
        x0, y0, x1, y1 = occ
        out = []
        if x0 > fx0 + 0.01:
            out.append((fx0, fy0, x0, fy1))
        if x1 < fx1 - 0.01:
            out.append((x1, fy0, fx1, fy1))
        if y0 > fy0 + 0.01:
            out.append((fx0, fy0, fx1, y0))
        if y1 < fy1 - 0.01:
            out.append((fx0, y1, fx1, fy1))
        return out

    def prune(rects):
        keep = []
        for i, a in enumerate(rects):
            if a[2] - a[0] < 16.0 or a[3] - a[1] < 16.0:
                continue
            contained = False
            for j, b in enumerate(rects):
                if i == j:
                    continue
                if (a[0] >= b[0] - 0.01 and a[1] >= b[1] - 0.01
                        and a[2] <= b[2] + 0.01 and a[3] <= b[3] + 0.01):
                    contained = True
                    break
            if not contained:
                keep.append(a)
        return keep

    unit_box = {}
    rot = {}
    for name, (w, h) in items:
        best = None
        for fr in free:
            fw, fh = fr[2] - fr[0], fr[3] - fr[1]
            orients = [(w, h, 0)]
            if name not in FIXED_ROT and name not in units and abs(w - h) > 0.01:
                orients.append((h, w, 90))
            for ww, hh, rr in orients:
                if ww <= fw + 0.01 and hh <= fh + 0.01:
                    bb = (fr[0], fr[1], fr[0] + ww, fr[1] + hh)
                    score = (fr[1], fr[0], rr)
                    if best is None or score < best[0]:
                        best = (score, bb, rr)
        if best is None:
            raise SystemExit("maxrects cannot seat %s" % name)
        _score, bb, rr = best
        unit_box[name] = bb
        rot[name] = rr
        occ = (bb[0], bb[1], bb[2] + gap, bb[3] + gap)
        new_free = []
        for other in free:
            ix0 = max(other[0], occ[0])
            iy0 = max(other[1], occ[1])
            ix1 = min(other[2], occ[2])
            iy1 = min(other[3], occ[3])
            if ix1 - ix0 > 0.01 and iy1 - iy0 > 0.01:
                new_free.extend(split(other, (ix0, iy0, ix1, iy1)))
            else:
                new_free.append(other)
        free = prune(new_free)
    return unit_box, rot, vhf_w, vhf_h, mix_w, mix_h


def seat_ok(bb, pads, placed, skip=()):
    if bb[0] < 2.0 or bb[1] < 2.0 or bb[2] > DIE - 2.0 or bb[3] > DIE - 2.0:
        return False
    for pad in pads:
        if overlap_area(bb, pad) > 0.01:
            return False
    grown = inflate(bb, SPACING)
    for name, other in placed.items():
        if name in skip:
            continue
        if overlap_area(grown, other) > 0.01:
            return False
    return True


def search_seat(w, h, pads, placed, step=10.0, prefer=None):
    best = None
    y = 2.0
    while y <= DIE - 2.0 - h + 1e-6:
        x = 2.0
        while x <= DIE - 2.0 - w + 1e-6:
            bb = (x, y, x + w, y + h)
            if seat_ok(bb, pads, placed):
                score = prefer(bb) if prefer else (y, x)
                if best is None or score < best[0]:
                    best = (score, bb)
                    if prefer is None:
                        return bb
            x += step
        y += step
    return None if best is None else best[1]


def maxrects_pad_place(sizes, pads):
    """Pack rectangles on the die. Pad boxes are obstacles."""
    gap = SPACING
    free = [(2.0, 2.0, DIE - 2.0, DIE - 2.0)]
    vhf_w, vhf_h = sizes["lo_vhf_top"]
    mix_w, mix_h = sizes["rx_mixer_vhf"]
    units = {
        "d28": (mix_w + 20.0 + vhf_w, max(vhf_h, 2.0 * mix_h)),
        "uhf": (max(sizes["lo_uhf_top"][0], sizes["rx_mixer_uhf"][0]),
                sizes["lo_uhf_top"][1] + 20.0 + sizes["rx_mixer_uhf"][1]),
    }
    skip = {
        "lo_vhf_top", "rx_mixer_vhf", "tx_mod_vhf",
        "lo_uhf_top", "rx_mixer_uhf",
    }

    def split(fr, occ):
        fx0, fy0, fx1, fy1 = fr
        x0, y0, x1, y1 = occ
        out = []
        if x0 > fx0 + 0.01:
            out.append((fx0, fy0, x0, fy1))
        if x1 < fx1 - 0.01:
            out.append((x1, fy0, fx1, fy1))
        if y0 > fy0 + 0.01:
            out.append((fx0, fy0, fx1, y0))
        if y1 < fy1 - 0.01:
            out.append((fx0, y1, fx1, fy1))
        return out

    def prune(rects):
        keep = []
        for i, a in enumerate(rects):
            if a[2] - a[0] < 16.0 or a[3] - a[1] < 16.0:
                continue
            contained = False
            for j, b in enumerate(rects):
                if i == j:
                    continue
                if (a[0] >= b[0] - 0.01 and a[1] >= b[1] - 0.01
                        and a[2] <= b[2] + 0.01 and a[3] <= b[3] + 0.01):
                    contained = True
                    break
            if not contained:
                keep.append(a)
        return keep

    def occupy(occ):
        nonlocal free
        new_free = []
        for other in free:
            ix0 = max(other[0], occ[0])
            iy0 = max(other[1], occ[1])
            ix1 = min(other[2], occ[2])
            iy1 = min(other[3], occ[3])
            if ix1 - ix0 > 0.01 and iy1 - iy0 > 0.01:
                new_free.extend(split(other, (ix0, iy0, ix1, iy1)))
            else:
                new_free.append(other)
        free = prune(new_free)

    for pad in pads:
        occupy((pad[0] - 2.0, pad[1] - 2.0, pad[2] + 2.0, pad[3] + 2.0))

    items = list(units.items())
    for name, wh in sizes.items():
        if name not in skip:
            items.append((name, wh))
    items.sort(key=lambda t: (0 if t[0] in FIXED_ROT or t[0] in units else 1,
                              -(t[1][0] * t[1][1])))

    unit_box = {}
    rot = {}
    for name, (w, h) in items:
        best = None
        for fr in free:
            fw, fh = fr[2] - fr[0], fr[3] - fr[1]
            orients = [(w, h, 0)]
            if name not in FIXED_ROT and name not in units and abs(w - h) > 0.01:
                orients.append((h, w, 90))
            for ww, hh, rr in orients:
                if ww <= fw + 0.01 and hh <= fh + 0.01:
                    bb = (fr[0], fr[1], fr[0] + ww, fr[1] + hh)
                    # Prefer the free rectangle that leaves the larger remainder.
                    score = (-(fw * fh - ww * hh), fr[1], fr[0], rr)
                    if best is None or score < best[0]:
                        best = (score, bb, rr)
        if best is None:
            raise SystemExit("maxrects cannot seat %s" % name)
        _score, bb, rr = best
        unit_box[name] = bb
        rot[name] = rr
        occupy((bb[0], bb[1], bb[2] + gap, bb[3] + gap))
    return unit_box, rot, vhf_w, vhf_h, mix_w, mix_h


# Best pad-clear partial found in this run. rx_lna stays under RF_IN.
# rx_ctsd_q has no seat. HAND boxes are free-shape regions in p412_hand.json.
PARTIAL = {
    "d28": (182.0, 182.0, 2188.68, 949.14),
    "uhf": (2202.0, 2.0, 2617.6, 1248.484),
    "rx_lna": (1902.0, 1382.0, 2485.432, 2602.04),
    "vco_top": (1247.0, 958.0, 1874.18, 1693.46),
    "pll_analog_top": (699.0, 958.0, 1238.1, 1941.61),
    "pll_bandcal_rip": (2494.0, 1257.0, 2617.67, 2171.31),
    "rx_tia_aaf_iq": (180.0, 958.0, 690.86, 2314.83),
    "phase1l": (1247.0, 1702.0, 1829.77, 2284.77),
    "rx_ctsd_i": (699.0, 1950.0, 1224.75, 2586.3),
    "vr_lo": (1233.0, 2293.0, 1831.92, 2589.88),
    "pll_dig_slow": (1902.0, 962.0, 2155.775, 1234.495),
    "pll_mmd23_a": (642.0, 2.0, 936.51, 64.21),
    "pll_mmd23_b": (1142.0, 2.0, 1436.51, 64.21),
}
PARTIAL_ROT = {
    "rx_lna": 270,
    "pll_bandcal_rip": 90,
    "pll_analog_top": 90,
    "rx_ctsd_i": 90,
    "lo_vhf_top": 180,
}


def place_core(sizes, pads, gaps):
    """Pad-clear partial with the synthesizer group seated. D28 and the UHF south face stay fixed pairs."""
    max_gap = max(b - a for intervals in gaps.values() for a, b in intervals)
    unit_box = dict(PARTIAL)
    packed_rot = dict(PARTIAL_ROT)
    vhf_w, vhf_h = sizes["lo_vhf_top"]
    mix_w, mix_h = sizes["rx_mixer_vhf"]
    placed = {}
    rot = dict(packed_rot)
    d28 = unit_box["d28"]
    placed["rx_mixer_vhf"] = (d28[0], d28[1], d28[0] + mix_w, d28[1] + mix_h)
    placed["tx_mod_vhf"] = (
        d28[0], d28[1] + mix_h, d28[0] + mix_w, d28[1] + 2.0 * mix_h)
    placed["lo_vhf_top"] = (
        d28[0] + mix_w + 20.0, d28[1],
        d28[0] + mix_w + 20.0 + vhf_w, d28[1] + vhf_h)
    rot["lo_vhf_top"] = 180
    rot["rx_mixer_vhf"] = 0
    rot["tx_mod_vhf"] = 0

    uhf = unit_box["uhf"]
    mw, mh = sizes["rx_mixer_uhf"]
    lw, lh = sizes["lo_uhf_top"]
    uhf_w = max(mw, lw)
    mx = uhf[0] + 0.5 * (uhf_w - mw)
    lx = uhf[0] + 0.5 * (uhf_w - lw)
    placed["rx_mixer_uhf"] = (mx, uhf[1], mx + mw, uhf[1] + mh)
    placed["lo_uhf_top"] = (lx, uhf[1] + mh + 20.0, lx + lw, uhf[1] + mh + 20.0 + lh)
    rot["rx_mixer_uhf"] = 0
    rot["lo_uhf_top"] = 0

    for name, bb in unit_box.items():
        if name in ("d28", "uhf"):
            continue
        placed[name] = bb
        rot.setdefault(name, packed_rot.get(name, 0))
    for name, bb in placed.items():
        for pad in pads:
            if overlap_area(bb, pad) > 0.01:
                raise SystemExit("pad collision on %s" % name)
    return placed, rot, max_gap, [], []


def tm2_window(ly, top):
    """Largest free TopMetal2 rectangle on a 10 um grid. Lower bound."""
    import numpy as np
    step = 10
    n = int(DIE // step)
    tm2 = db.Region(top.begin_shapes_rec(ly.layer(134, 0)))
    tm2.merge()
    free = np.zeros((n, n), dtype=np.uint8)
    for y in range(n):
        for x in range(n):
            box = db.Box(
                int(round(x * step / ly.dbu)),
                int(round(y * step / ly.dbu)),
                int(round((x + 1) * step / ly.dbu)),
                int(round((y + 1) * step / ly.dbu)))
            if (db.Region(box) & tm2).is_empty():
                free[y, x] = 1
    height = np.zeros(n, dtype=np.int32)
    best = (0, None)
    for y in range(n):
        height = np.where(free[y], height + 1, 0)
        stack = []
        for x in range(n + 1):
            h = int(height[x]) if x < n else 0
            start = x
            while stack and stack[-1][1] > h:
                sx, sh = stack.pop()
                area = sh * (x - sx)
                if area > best[0]:
                    best = (area, (sx * step, (y - sh + 1) * step,
                                   x * step, (y + 1) * step))
                start = sx
            stack.append((start, h))
    return best[1]


def render_png(gds_path, png_path):
    import klayout.lay as lay
    view = lay.LayoutView()
    view.load_layout(gds_path, 0)
    view.max_hier()
    view.zoom_fit()
    view.save_image(png_path, 1600, 1600)


def build():
    os.makedirs(OUT, exist_ok=True)
    ly = db.Layout()
    ly.dbu = 0.001
    top = ly.create_cell(CELL)
    io = db.Layout()
    io.read(IO_GDS)

    pads, gap = place_pads(top, ly, io)
    pad_boxes = [rec["bbox"] for rec in pads]
    gaps = pad_gaps(pads)
    sizes = measure_sizes(ly)
    placed, rot, max_gap, unplaced_gap, overflow = place_core(
        sizes, pad_boxes, gaps)

    loaded = {}
    origins = {}
    missing = []
    for name, (rel, hint) in GDS.items():
        if name not in placed:
            missing.append(name)
            continue
        if hint not in loaded:
            loaded[hint] = ly.cell(hint).cell_index()
        bb = placed[name]
        placed_bb, origin = place_cell(
            top, ly, loaded[hint], rot.get(name, 0), bb[0], bb[1])
        placed[name] = placed_bb
        origins[name] = {
            "origin_um": origin,
            "rot": rot.get(name, 0),
            "bbox_um": placed_bb,
        }

    if "tx_mod_vhf" in placed:
        bb = placed["tx_mod_vhf"]
        rect(top, ly, HAND_LAYER, bb[0], bb[1], bb[2], bb[3])
        origins["tx_mod_vhf"] = {
            "origin_um": (bb[0], bb[1]),
            "rot": 0,
            "bbox_um": bb,
            "hand": True,
        }
    hand_path = os.path.join(OUT, "p412_hand.json")
    hand = json.load(open(hand_path))
    hand_rects = {}
    hand_area = {}
    for name, rec in hand["regions"].items():
        rects = [tuple(rb) for rb in rec["rects"]]
        hand_rects[name] = rects
        hand_area[name] = rec["area_um2"]
        for rb in rects:
            rect(top, ly, HAND_LAYER, rb[0], rb[1], rb[2], rb[3])
        bb = tuple(rec["bbox"])
        placed[name] = bb
        big = max(rects, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
        route_um = (0.5 * (big[0] + big[2]), 0.5 * (big[1] + big[3]))
        top.shapes(ly.layer(TEXT_LAYER, 0)).insert(
            db.DText(name, db.DTrans(route_um[0], route_um[1])))
        origins[name] = {
            "origin_um": (bb[0], bb[1]),
            "rot": 0,
            "bbox_um": bb,
            "hand": True,
            "area_um2": rec["area_um2"],
            "kind": rec["kind"],
            "route_um": route_um,
            "rects": [list(rb) for rb in rects],
        }
    for name in hand.get("failed", []):
        missing.append(name)

    # Continuous 8 um TopMetal2 ESD ring just inside the pad cells.
    # Clamp rectangles are the HAND esd_* boxes.
    ring = PAD_DEPTH + 4.0
    bus = [
        (ring, ring, DIE - ring, ring + 8.0),
        (ring, DIE - ring - 8.0, DIE - ring, DIE - ring),
        (ring, ring, ring + 8.0, DIE - ring),
        (DIE - ring - 8.0, ring, DIE - ring, DIE - ring),
    ]
    for box in bus:
        rect(top, ly, ESD_LAYER, *box)

    pad_xy = {rec["name"]: centre(rec["bbox"]) for rec in pads}
    routes = []

    def add_route(net, a, b, layer, width):
        route_l(top, ly, layer, a, b, width)
        length = abs(a[0] - b[0]) + abs(a[1] - b[1])
        routes.append((net, length, width, layer))

    # Supply spines stay in the inset core so the measure is a channel route.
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
        ("tx_rf_op", "pa_driver", "RF_OP", SIG_LAYER, 4.0),
        ("tx_pa", "tx_uhf_mod", "pa_driver", SIG_LAYER, 4.0),
        ("tx_rf_on", "tx_uhf_mod", "RF_ON", SIG_LAYER, 4.0),
        ("tx_vhf", "tx_mod_vhf", "tx_uhf_mod", SIG_LAYER, 2.0),
        ("tx_dac_mod", "tx_dac_filter", "tx_uhf_mod", SIG_LAYER, 2.0),
        ("vr_ana1", "VR_ANA1", "ldo_vr_ana1", ROUTE_LAYER, 10.0),
        ("vr_ana1_vco", "ldo_vr_ana1", "vco_top", ROUTE_LAYER, 10.0),
        ("vr_ana1_pll", "ldo_vr_ana1", "pll_analog_top", ROUTE_LAYER, 10.0),
        ("vr_lo", "vr_lo", "lo_vhf_top", ROUTE_LAYER, 10.0),
        ("vr_ana2", "VR_ANA2", "ldo_vr_ana2", ROUTE_LAYER, 10.0),
        ("vr_ana2_rx", "ldo_vr_ana2", "rx_ctsd_i", ROUTE_LAYER, 10.0),
        ("vr_ana2_tx", "ldo_vr_ana2", "tx_dac_filter", ROUTE_LAYER, 10.0),
        ("vr_dig", "VR_DIG", "ldo_vr_dig", ROUTE_LAYER, 10.0),
        ("vr_dig_p1", "ldo_vr_dig", "phase1l", ROUTE_LAYER, 10.0),
        ("vr_pa", "VR_PA", "ldo_vr_pa", ROUTE_LAYER, 10.0),
        ("vr_pa_tx", "ldo_vr_pa", "pa_driver", ROUTE_LAYER, 10.0),
        ("spi", "SCK", "phase1l", SIG_LAYER, 1.0),
        ("i2s", "I_OUT", "phase1l", SIG_LAYER, 1.0),
        ("vtune", "pll_analog_top", "vco_top", SIG_LAYER, 2.0),
        ("div", "lo_uhf_top", "pll_analog_top", SIG_LAYER, 2.0),
    ]
    for net, src, dst, layer, width in links:
        if src not in pad_xy and src not in placed:
            continue
        if dst not in pad_xy and dst not in placed:
            continue
        a = route_point(src, pad_xy, origins, placed)
        b = route_point(dst, pad_xy, origins, placed)
        add_route(net, a, b, layer, width)

    rect(top, ly, HAND_LAYER, 0.0, 0.0, DIE, 0.5)
    rect(top, ly, HAND_LAYER, 0.0, DIE - 0.5, DIE, DIE)
    rect(top, ly, HAND_LAYER, 0.0, 0.0, 0.5, DIE)
    rect(top, ly, HAND_LAYER, DIE - 0.5, 0.0, DIE, DIE)

    gds = os.path.join(OUT, "chip_p412.gds")
    ly.write(gds)
    png = os.path.join(OUT, "chip_p412.png")
    render_png(gds, png)
    with open(gds, "rb") as src, gzip.open(gds + ".gz", "wb") as dst:
        shutil.copyfileobj(src, dst)
    os.remove(gds)

    # Route metal from parent shapes only.
    route_region = db.Region()
    tm_region = db.Region()
    for layer in (ROUTE_LAYER, SIG_LAYER, 126):
        route_region += db.Region(top.shapes(ly.layer(layer, 0)))
    for layer in (ROUTE_LAYER, 126):
        tm_region += db.Region(top.shapes(ly.layer(layer, 0)))
    route_region.merge()
    tm_region.merge()
    drawn_um2 = route_region.area() * ly.dbu * ly.dbu

    block_region = db.Region()
    for name, bb in placed.items():
        if name in hand_rects:
            for rb in hand_rects[name]:
                block_region.insert(db.DBox(*rb).to_itype(ly.dbu))
        else:
            block_region.insert(db.DBox(*bb).to_itype(ly.dbu))
    block_region.merge()

    keep = db.Region()
    if "vco_top" in origins:
        vox, voy = origins["vco_top"]["origin_um"]
        l2 = (vox - 60.1, voy + 500.0, vox + 127.0, voy + 713.8)
        keep.insert(db.DBox(*l2).to_itype(ly.dbu))
        keep.insert(db.DBox(*placed["vco_top"]).to_itype(ly.dbu))
    else:
        l2 = None
    for name in RF_LO:
        if name in placed:
            keep.insert(db.DBox(*placed[name]).to_itype(ly.dbu))
    keep.merge()

    outside = route_region - block_region
    over_keep = tm_region & block_region & keep
    channel = outside + over_keep
    channel.merge()
    channel_um2 = channel.area() * ly.dbu * ly.dbu
    outside_um2 = outside.area() * ly.dbu * ly.dbu

    pad_region = db.Region()
    for bb in pad_boxes:
        pad_region.insert(db.DBox(*bb).to_itype(ly.dbu))
    pad_region.merge()
    pad_um2 = pad_region.area() * ly.dbu * ly.dbu

    pad_hits = []
    core_hits = []
    for name, bb in placed.items():
        boxes = hand_rects[name] if name in hand_rects else [bb]
        hit = sum(overlap_area(box, p) for box in boxes for p in pad_boxes)
        if hit > 0.01:
            pad_hits.append((name, hit))
        if not (bb[0] >= CORE[0] - 0.05 and bb[1] >= CORE[1] - 0.05
                and bb[2] <= CORE[2] + 0.05 and bb[3] <= CORE[3] + 0.05):
            core_hits.append(name)

    vhf = placed["lo_vhf_top"]
    d28 = {}
    for name in ("rx_mixer_vhf", "tx_mod_vhf"):
        m = placed[name]
        d28[name] = {
            "gap_um": vhf[0] - m[2],
            "on_face": m[1] >= vhf[1] - 0.05 and m[3] <= vhf[3] + 0.05,
        }
    uhf = placed["lo_uhf_top"]
    mix = placed["rx_mixer_uhf"]
    uhf_gap = uhf[1] - mix[3]
    # The mixer is wider than lo_uhf_top. The face rule is met when the
    # mixer north edge faces the LO south edge over a shared x span.
    uhf_on = min(mix[2], uhf[2]) - max(mix[0], uhf[0]) > 1.0

    if "pll_analog_top" in origins:
        pll = origins["pll_analog_top"]
        pox, poy = pll["origin_um"]
        prot = pll.get("rot", 0)
        corners = []
        for x, y in ((426.0, 205.6), (826.8, 205.6), (826.8, 532.1), (426.0, 532.1)):
            if prot == 0:
                corners.append((pox + x, poy + y))
            elif prot == 90:
                corners.append((pox - y, poy + x))
            elif prot == 180:
                corners.append((pox - x, poy - y))
            else:
                corners.append((pox + y, poy - x))
        cp = (min(c[0] for c in corners), min(c[1] for c in corners),
              max(c[0] for c in corners), max(c[1] for c in corners))
        d_cp = edge_gap(cp, l2)
    else:
        cp = None
        d_cp = None
    if "phase1l" in placed and "vco_top" in origins:
        d_p1 = edge_gap(placed["phase1l"], l2)
    else:
        d_p1 = None

    overlaps = []
    names = list(placed)
    for i, a in enumerate(names):
        boxes_a = hand_rects[a] if a in hand_rects else [placed[a]]
        for b in names[i + 1:]:
            boxes_b = hand_rects[b] if b in hand_rects else [placed[b]]
            oa = sum(overlap_area(xa, xb) for xa in boxes_a for xb in boxes_b)
            if oa > 0.01:
                overlaps.append((a, b, oa))

    must = []
    gap_capable = []
    for name, (w, h) in sizes.items():
        if fits_gap(w, h, max_gap):
            gap_capable.append(name)
        else:
            must.append(name)
    must_um2 = sum(sizes[n][0] * sizes[n][1] for n in must)
    core_um2 = (CORE[2] - CORE[0]) * (CORE[3] - CORE[1])
    block_um2 = 0.0
    for name, bb in placed.items():
        if name in hand_area:
            block_um2 += hand_area[name]
        else:
            block_um2 += (bb[2] - bb[0]) * (bb[3] - bb[1])

    occ = db.Region()
    for name, bb in placed.items():
        if name in hand_rects:
            for rb in hand_rects[name]:
                occ.insert(db.DBox(*rb).to_itype(ly.dbu))
        else:
            occ.insert(db.DBox(*bb).to_itype(ly.dbu))
    occ += pad_region
    occ += channel
    occ.merge()
    occupied = occ.area() * ly.dbu * ly.dbu
    margin = 100.0 * (1.0 - occupied / (DIE * DIE))
    floor_ok = occupied <= 7.448e6
    legal = (not pad_hits) and (not overlaps) and (not missing)

    summary = os.path.join(OUT, "summary_p412_floorplan.txt")
    lines = []
    lines.append("# P4.12 rigid blocks first and HAND free-shape floorplan\n\n")
    lines.append("Die 2800 x 2800 um. Signed leaf GDS unchanged. ")
    lines.append("Pad cells from sg13g2_io, PDK a49358cc [GDS].\n")
    lines.append("Pads sit only at the 32 SX1255 pin sites. ")
    lines.append("No filler ring and no corner cells.\n")
    lines.append("Pad edges follow the package land: pins 1-8 west, 9-16 south, ")
    lines.append("17-24 east, 25-32 north. RF_IN pin 27 and RF_OP pin 30 sit on the north edge.\n")
    lines.append("Provisional bond wire: angle at most %.0f deg from the edge normal, " % BOND_ANGLE_MAX)
    lines.append("length at most %.2f mm, outward run %.2f mm from the die edge " % (
        BOND_LEN_MAX / 1000.0, BOND_OUT_UM / 1000.0))
    lines.append("to the package pad centre [HAND].\n\n")
    lines.append("## Pin-site pads [GDS]\n\n")
    lines.append("Pad depth 180.00 um. Cluster gap %.2f um. " % gap)
    lines.append("Widest free gap on an edge %.2f um.\n" % max_gap)
    lines.append("Drawn pad cells %.4f mm2. Counted once. " % (pad_um2 / 1e6))
    lines.append("Removed from the other-block allowance.\n")
    lines.append("Inset core inside the 180 um pad depth is %.2f x %.2f um, %.4f mm2.\n" % (
        CORE[2] - CORE[0], CORE[3] - CORE[1], core_um2 / 1e6))
    lines.append("ESD bus: continuous 8 um TopMetal2 ring, %d segments.\n" % len(bus))
    lines.append("Per-domain clamp rectangles are reserved. Phase 5 draws the clamps.\n\n")
    lines.append("## Legal core [GDS / HAND]\n\n")
    lines.append("A rectangle can enter a pad-depth gap when the side ")
    lines.append("parallel to that edge fits the gap. Blocks whose both sides ")
    lines.append("exceed the widest gap: %s.\n" % (", ".join(must) if must else "none"))
    lines.append("Those rectangles sum to %.4f mm2. The inset core is %.4f mm2.\n" % (
        must_um2 / 1e6, core_um2 / 1e6))
    lines.append("The clustered pads open one wide gap on the west, south and east edges.\n")
    lines.append("rx_lna stays rotated 270 under RF_IN. The rf_in pin to the ")
    lines.append("RF_IN pad inner edge stays 21.96 um [GDS].\n")
    lines.append("rx_tia_aaf_iq and phase1l keep their drawn shape. ")
    lines.append("vco_top, pll_analog_top, pll_bandcal_rip, rx_ctsd_i and vr_lo moved.\n")
    lines.append("The drawn core is partial. Unplaced drawn blocks: %s.\n" % (
        ", ".join(missing) if missing else "none"))
    lines.append("rx_ctsd_q needs 636.30 x 525.75 um. With the PA driver kept at RF_OP ")
    lines.append("and 8 um spacing, the best free strip of that width is 183 um high, ")
    lines.append("short by 342.75 um. The rotated box needs 636.30 um of height; the ")
    lines.append("best free strip of that height is 172 um wide, short by 353.75 um [GDS].\n")
    lines.append("The largest free rectangle on the rigid placement with the PA driver ")
    lines.append("is 172 x 895 um at (2626, 1642)-(2798, 2537) [GDS].\n")
    lines.append("No drawn block was reshaped, split or re-hardened.\n")
    lines.append("HAND regions keep the estimated areas. tx_uhf_path is split into ")
    lines.append("tx_dac_filter 0.5061 mm2 and tx_uhf_mod 0.1711 mm2 [HAND].\n")
    lines.append("The PA driver stays the 223.61 um HAND square at RF_OP [HAND].\n")
    lines.append("HAND outlines are in p412_hand.json. Each HAND rectangle keeps ")
    lines.append("8 um from the drawn blocks and does not overlap a pad [GDS / HAND].\n")
    lines.append("Gap-capable blocks: %s.\n" % ", ".join(gap_capable))
    lines.append("Gap blocks that did not seat in a gap: %s.\n" % (
        ", ".join(unplaced_gap) if unplaced_gap else "none"))
    lines.append("Core units that overflowed the inset: %s.\n\n" % (
        ", ".join(n for n, _, _ in overflow) if overflow else "none"))
    lines.append("## Placement [GDS / HAND]\n\n")
    lines.append("| block | x0 | y0 | x1 | y1 | rot | tag |\n")
    lines.append("|---|---:|---:|---:|---:|---:|---|\n")
    for name, bb in placed.items():
        tag = "HAND" if name in HAND_SIZE or name in ("tx_dac_filter", "tx_uhf_mod") else "GDS"
        if name == "tx_mod_vhf":
            tag = "HAND from GDS"
        lines.append("| %s | %.2f | %.2f | %.2f | %.2f | %d | %s |\n" % (
            name, bb[0], bb[1], bb[2], bb[3], rot.get(name, 0), tag))
    lines.append("\nOverlaps: %s\n" % ("none" if not overlaps else overlaps))
    lines.append("Pad collisions: %s\n" % (
        "none" if not pad_hits else pad_hits))
    lines.append("Unplaced blocks: %s\n" % (", ".join(missing) if missing else "none"))
    lines.append("\n## Bond wires [HAND]\n\n")
    lines.append("Provisional limits: angle 45 deg, length 2.50 mm, outward run 1.05 mm.\n")
    lines.append("| pin | name | side | centre um | angle deg | length um |\n")
    lines.append("|---:|---|---|---:|---:|---:|\n")
    worst_ang = 0.0
    worst_len = 0.0
    for rec in sorted(pads, key=lambda r: r["num"]):
        worst_ang = max(worst_ang, rec["angle_deg"])
        worst_len = max(worst_len, rec["bond_um"])
        lines.append("| %d | %s | %s | %.2f | %.2f | %.1f |\n" % (
            rec["num"], rec["name"], rec["side"], rec["center"],
            rec["angle_deg"], rec["bond_um"]))
    lines.append("\nWorst angle %.2f deg. Worst length %.1f um.\n" % (worst_ang, worst_len))
    lines.append("Blocks outside the inset core: %s\n" % (
        ", ".join(core_hits) if core_hits else "none"))
    lines.append("Legal pad-clear placement: %s\n" % ("yes" if legal else "no"))
    lines.append("\n## D28, UHF face and keep-outs [GDS]\n\n")
    for name, rec in d28.items():
        lines.append("- %s to lo_vhf west face gap %.2f um, on face %s\n" % (
            name, rec["gap_um"], "yes" if rec["on_face"] else "no"))
    lines.append("- rx_mixer_uhf to lo_uhf south face gap %.2f um, on face %s\n" % (
        uhf_gap, "yes" if uhf_on else "no"))
    if d_cp is None:
        lines.append("- CP to L2n0 not checked. pll_analog_top is unplaced.\n")
    else:
        lines.append("- CP to L2n0 %.2f um, gate 250 um, %s\n" % (
            d_cp, "PASS" if d_cp >= 250.0 else "FAIL"))
    if d_p1 is None:
        lines.append("- phase1l to L2n0 not checked.\n")
    else:
        lines.append("- phase1l to L2n0 %.2f um. The 500 um place rule applies " % d_p1)
        lines.append("when the placement allows it at no area cost.\n")
    if l2 is None:
        lines.append("- L2n0 pocket not placed. vco_top is unplaced.\n")
    else:
        lines.append("- L2n0 pocket (%.2f, %.2f)-(%.2f, %.2f)\n" % l2)
    if cp is None:
        lines.append("- CP box not placed. pll_analog_top is unplaced.\n")
    else:
        lines.append("- CP box (%.2f, %.2f)-(%.2f, %.2f)\n" % cp)
    lines.append("\n## Route channel [GDS]\n\n")
    lines.append("TopMetal2 supply width 10 um. Metal3 signal width 1-4 um.\n")
    lines.append("Drawn route metal %.4f mm2, record only.\n" % (drawn_um2 / 1e6))
    lines.append("Route metal outside block rectangles %.4f mm2.\n" % (outside_um2 / 1e6))
    lines.append("Route channel area counted for the 5 percent floor %.4f mm2.\n" % (
        channel_um2 / 1e6))
    lines.append("Counted channel is route metal outside the block rectangles, ")
    lines.append("plus TopMetal1 / TopMetal2 over inductor, VCO tank, varactor ")
    lines.append("and RF / LO keep-outs.\n")
    lines.append("\n| net | length um | width um |\n|---|---:|---:|\n")
    for net, length, width, _layer in routes:
        lines.append("| %s | %.1f | %.1f |\n" % (net, length, width))
    lines.append("\n## Die margin [GDS / HAND]\n\n")
    lines.append("Occupied estimate = block rectangles + pin-site pad cells + ")
    lines.append("counted route channel.\n")
    lines.append("Block rectangles %.4f mm2.\n" % (block_um2 / 1e6))
    lines.append("Occupied %.4f mm2. Die 7.8400 mm2. Margin %.2f percent.\n" % (
        occupied / 1e6, margin))
    lines.append("5 percent floor is judged on total occupied area at or below 7.448 mm2. ")
    lines.append("The arithmetic is not judged while blocks remain unplaced.\n")
    art = tm2_window(ly, top)
    if art is None:
        lines.append("The 10 um TopMetal2 scan finds no free rectangle. ")
    else:
        lines.append("A 10 um TopMetal2 scan finds a free rectangle of %.0f x %.0f um " % (
            art[2] - art[0], art[3] - art[1]))
        lines.append("at (%.0f, %.0f)-(%.0f, %.0f) [GDS]. " % (
            art[0], art[1], art[2], art[3]))
    lines.append("The scaled art, about 219 x 244 um, ")
    if art is not None and (art[2] - art[0]) >= 219.0 and (art[3] - art[1]) >= 244.0:
        lines.append("fits that rectangle. ")
    else:
        lines.append("does not fit the scanned rectangle. ")
    lines.append("The art was not moved. Die cost stays 0 mm2.\n")
    lines.append("The margin uses the placed rectangles only. It is not a floor pass ")
    lines.append("while blocks remain unplaced. Pad-clear placed blocks: %s.\n" % (
        "yes" if (not pad_hits) and (not overlaps) else "no"))
    lines.append("Counted block savings were not started.\n")
    open(summary, "w").write("".join(lines))

    place_json = {
        "die_um": DIE,
        "placed": {k: list(v) for k, v in placed.items()},
        "origins": origins,
        "rot": rot,
        "pads": pads,
        "l2_bbox_um": None if l2 is None else list(l2),
        "cp_bbox_um": None if cp is None else list(cp),
        "d_cp_l2_um": d_cp,
        "d_phase1l_l2_um": d_p1,
        "drawn_route_mm2": drawn_um2 / 1e6,
        "route_channel_mm2": channel_um2 / 1e6,
        "route_outside_mm2": outside_um2 / 1e6,
        "pad_mm2": pad_um2 / 1e6,
        "block_rect_mm2": block_um2 / 1e6,
        "must_core_mm2": must_um2 / 1e6,
        "inset_core_mm2": core_um2 / 1e6,
        "max_gap_um": max_gap,
        "occupied_mm2": occupied / 1e6,
        "margin_pct": margin,
        "pad_hits": pad_hits,
        "overlaps": overlaps,
        "legal": legal,
        "hand_area_mm2": sum(hand_area.values()) / 1e6,
    }
    with open(os.path.join(OUT, "p412_place.json"), "w") as fh:
        json.dump(place_json, fh, indent=2)
    print("wrote", summary)
    print("legal", legal, "pad_hits", len(pad_hits), "overlaps", overlaps)
    print("must", round(must_um2 / 1e6, 4), "core", round(core_um2 / 1e6, 4))
    print("channel", channel_um2 / 1e6, "drawn", drawn_um2 / 1e6)
    print("occupied", occupied / 1e6, "margin", margin)
    print("cp_l2", d_cp, "phase1l", d_p1, "uhf_gap", uhf_gap)
    for name, rec in d28.items():
        print("d28", name, rec)
    return place_json


if __name__ == "__main__":
    build()
