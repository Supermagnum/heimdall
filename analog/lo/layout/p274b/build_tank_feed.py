#!/usr/bin/env python3
"""P2.7.6b — short VCO tank feed (tp/tn) to both LO buffer inputs.

Places vco_top, lo_vhf_top (R180) and lo_uhf_top so both buffer tn/tp
faces sit on the east side of the VCO, and draws the feed in TopMetal1
(w = 2 µm, pitch = 4 µm, the island tn/tp rule). tp crosses the existing
tn strap on a short TopMetal2 bridge. The bridge is the only non-TM1
segment.

Run inside hpretl/iic-osic-tools:2026.10.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import sys

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
LO_OUT = os.path.join(HERE, "out")
EM_DIR = os.path.join(REPO, "sim", "em", "lo_routes")
VCO_GDS = os.path.join(REPO, "analog/vco/layout/p272c/out/vco_top.gds")
VHF_GDS = os.path.join(LO_OUT, "lo_vhf_top.gds")
UHF_GDS = os.path.join(LO_OUT, "lo_uhf_top.gds")
VR_GDS = os.path.join(REPO, "analog/vco/layout/p27_vr_lo/out/vr_lo.gds")

DBU = 0.001
W = 2.0
PITCH = 4.0
# VCO bbox lower-left stays at the floorplan anchor (200, 1100) [floorplan].
VCO_LL = (200.0, 1100.0)
# East gap: VCO right edge to the LO left edges. 20 µm leaves a supply
# channel beside the UHF west apron [HAND].
EAST_GAP = 20.0
# Vertical gap between the rotated VHF bottom and the UHF top.
BAND_GAP = 12.0
# Pair tracks in vco_top local µm. Open TM1 channel above the bank and
# below the coil; pitch 4 µm [GDS].
TP_Y = 298.0
TN_Y = 302.0
# tp TM2 bridge across the tn strap (local x). Strap is x ≈ 81–84 [GDS].
TP_BRIDGE = (66.0, 100.0)
# Equalize spur, local x, on the tp track inside the open east channel.
SPUR_X0 = 180.0
SPUR_X1 = 190.0

CELL = "synth_island"


def um(x):
    return int(round(float(x) / DBU))


def text_name(raw):
    s = raw[0] if isinstance(raw, tuple) else str(raw)
    m = re.match(r"\('([^']+)'", s)
    if m:
        return m.group(1)
    m = re.match(r"^([A-Za-z0-9_]+)", s)
    return m.group(1) if m else s


def rot_xy(x, y, rot):
    if rot == 0:
        return x, y
    if rot == 180:
        return -x, -y
    raise ValueError(rot)


def length(pts):
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        dx = abs(b[0] - a[0])
        dy = abs(b[1] - a[1])
        if dx > 1e-6 and dy > 1e-6:
            raise SystemExit(f"not orthogonal {a} -> {b}")
        total += dx + dy
    return total


def load_cell(ly, path, cell_name):
    src = pya.Layout()
    src.read(path)
    src_top = None
    for c in src.each_cell():
        if c.name == cell_name:
            src_top = c
            break
    if src_top is None:
        src_top = src.top_cell()
    cid = ly.add_cell(cell_name)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = cell_name
    return cid


def pins_of(ly, cid, names):
    out = {n: [] for n in names}
    cell = ly.cell(cid)
    for li in ly.layer_indexes():
        info = ly.get_info(li)
        for s in cell.shapes(li).each():
            if not s.is_text():
                continue
            name = text_name(s.text)
            if name not in out:
                continue
            p = s.text_dtrans.disp
            out[name].append((info.layer, info.datatype, p.x, p.y))
    return out


def pick_pin(hits, layer, datatype):
    for lay, dt, x, y in hits:
        if lay == layer and dt == datatype:
            return (x, y)
    raise SystemExit(f"pin not found L{layer}/{datatype} in {hits}")


def box_of(ly, cid):
    return ly.cell(cid).bbox().to_dtype(ly.dbu)


def stroke(cell, layer, pts, w, dbu_layout):
    """Orthogonal centerline stroke with W×W caps at every vertex.

    Bare segment boxes leave an empty SW/NE quadrant at L-corners, which
    DRC flags as TM1.a (min width 1.64 µm). A square cap on each vertex
    fills the corner [TOOL].
    """
    hw = 0.5 * w
    for a, b in zip(pts, pts[1:]):
        x0, y0 = a
        x1, y1 = b
        if abs(y1 - y0) <= 1e-9:
            y = y0
            box = pya.DBox(min(x0, x1), y - hw, max(x0, x1), y + hw)
        else:
            x = x0
            box = pya.DBox(x - hw, min(y0, y1), x + hw, max(y0, y1))
        cell.shapes(layer).insert(box)
    for x, y in pts:
        cell.shapes(layer).insert(pya.DBox(x - hw, y - hw, x + hw, y + hw))


def region_of_shapes(cell, layer):
    reg = pya.Region()
    for s in cell.shapes(layer).each():
        if s.is_box() or s.is_polygon() or s.is_path():
            reg.insert(s.polygon)
    return reg


def overlap_area(reg, dbu):
    return reg.area() * dbu * dbu


def poly_region(pts, w):
    """Centerline stroke as a dbu Region. Width is in µm."""
    reg = pya.Region()
    hw = int(round(0.5 * w / DBU))
    for a, b in zip(pts, pts[1:]):
        x0, y0 = um(a[0]), um(a[1])
        x1, y1 = um(b[0]), um(b[1])
        if abs(y1 - y0) <= 1 and abs(x1 - x0) <= 1:
            continue
        if abs(y1 - y0) <= 1:
            y = y0
            reg.insert(pya.Box(min(x0, x1), y - hw, max(x0, x1), y + hw))
        else:
            x = x0
            reg.insert(pya.Box(x - hw, min(y0, y1), x + hw, max(y0, y1)))
    return reg


def loops_south(p_from, p_to, extra, y_track_local):
    """Horizontal run p_from -> p_to with south loops adding `extra` µm.

    Each loop of height h adds 2*h. Height is limited by the bank TM1.
    Returns the polyline (including both ends) and the length actually added.
    """
    max_h = y_track_local - (274.62 + 2.0 + 0.5 * W)
    if max_h < 1.0:
        raise SystemExit(f"no vertical room for an equalize loop ({max_h})")
    pts = [p_from]
    y = p_from[1]
    left = extra
    x_cursor = p_from[0] + 20.0
    added = 0.0
    while left > 0.05:
        h = min(max_h, 0.5 * left)
        x0 = x_cursor
        x1 = x0 + 8.0
        if x1 >= p_to[0] - 10.0:
            break
        y_low = y - h
        pts.extend([(x0, y), (x0, y_low), (x1, y_low), (x1, y)])
        added += 2.0 * h
        left -= 2.0 * h
        x_cursor = x1 + 12.0
    pts.append(p_to)
    return pts, added


def main():
    os.makedirs(LO_OUT, exist_ok=True)
    os.makedirs(os.path.join(EM_DIR, "out"), exist_ok=True)
    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    lib_ly = lib.layout()

    def pcell(name, params):
        return ly.add_pcell_variant(
            lib, lib_ly.pcell_declaration(name).id(), params)

    tm1 = ly.layer(126, 0)
    tm1txt = ly.layer(126, 25)
    tm2 = ly.layer(134, 0)
    m1 = ly.layer(8, 0)
    sub = ly.layer(210, 0)
    port_tp = ly.layer(201, 0)
    port_tn = ly.layer(202, 0)

    vco_id = load_cell(ly, VCO_GDS, "vco_top")
    vhf_id = load_cell(ly, VHF_GDS, "lo_vhf_top")
    uhf_id = load_cell(ly, UHF_GDS, "lo_uhf_top")

    vco_bb0 = box_of(ly, vco_id)
    vhf_bb0 = box_of(ly, vhf_id)
    uhf_bb0 = box_of(ly, uhf_id)
    vco_pins = pins_of(ly, vco_id, ("tp", "tn", "vt"))
    vhf_pins = pins_of(ly, vhf_id, ("tp", "tn"))
    uhf_pins = pins_of(ly, uhf_id, ("tp", "tn"))
    vco_tp = pick_pin(vco_pins["tp"], 126, 25)
    vco_tn = pick_pin(vco_pins["tn"], 126, 25)
    vhf_tp0 = pick_pin(vhf_pins["tp"], 8, 25)
    vhf_tn0 = pick_pin(vhf_pins["tn"], 8, 25)
    uhf_tp0 = pick_pin(uhf_pins["tp"], 8, 25)
    uhf_tn0 = pick_pin(uhf_pins["tn"], 8, 25)

    # Keep the recorded VCO lower-left. Origin follows the cell bbox.
    vco_ox = VCO_LL[0] - vco_bb0.left
    vco_oy = VCO_LL[1] - vco_bb0.bottom

    def vco_chip(x, y):
        return (vco_ox + x, vco_oy + y)

    vco_right = vco_ox + vco_bb0.right
    vhf_left = vco_right + EAST_GAP
    # R180: bbox left becomes -right, pin (x,y) -> (-x,-y), then + origin.
    vhf_ox = vhf_left - (-vhf_bb0.right)
    # Pins sit 4 µm south of the tp track, below both wires. A stub into
    # the 2 µm gap between the tracks would touch the other net [GDS].
    pin_y = (vco_oy + TP_Y) - 4.0
    vhf_oy = pin_y - (-vhf_tp0[1])
    vhf_tp = (vhf_ox + (-vhf_tp0[0]), vhf_oy + (-vhf_tp0[1]))
    vhf_tn = (vhf_ox + (-vhf_tn0[0]), vhf_oy + (-vhf_tn0[1]))
    vhf_bottom = vhf_oy + (-vhf_bb0.top)
    uhf_top = vhf_bottom - BAND_GAP
    uhf_oy = uhf_top - uhf_bb0.top
    uhf_ox = vhf_left - uhf_bb0.left
    uhf_tp = (uhf_ox + uhf_tp0[0], uhf_oy + uhf_tp0[1])
    uhf_tn = (uhf_ox + uhf_tn0[0], uhf_oy + uhf_tn0[1])

    tp_y = vco_oy + TP_Y
    tn_y = vco_oy + TN_Y
    tp_strap = vco_chip(vco_tp[0], TP_Y)
    tn_strap = vco_chip(vco_tn[0], TN_Y)
    br0 = vco_chip(TP_BRIDGE[0], TP_Y)
    br1 = vco_chip(TP_BRIDGE[1], TP_Y)

    # Tees. tp drops at the VHF tp x (west of tn). tn drops to its VHF
    # pin at its own x, then continues east and drops 4 µm past the UHF
    # pin so the two UHF approaches do not cross.
    tp_tee = (vhf_tp[0], tp_y)
    tn_tee = (vhf_tn[0], tn_y)
    uhf_dx = 4.0
    tn_drop = (uhf_tn[0] + uhf_dx, tn_y)

    def side_len(trunk, vhf_br, uhf_br):
        return length(trunk) + length(vhf_br) + length(uhf_br)

    tp_trunk_straight = [tp_strap, br0, br1, tp_tee]
    tp_vhf = [tp_tee, vhf_tp]
    tp_uhf = [vhf_tp, (vhf_tp[0], uhf_tp[1]), uhf_tp]
    tn_trunk = [tn_strap, tn_tee]
    tn_vhf = [tn_tee, vhf_tn]
    tn_uhf = [tn_tee, tn_drop, (tn_drop[0], uhf_tn[1]), uhf_tn]
    tp_base = side_len(tp_trunk_straight, tp_vhf, tp_uhf)
    tn_base = side_len(tn_trunk, tn_vhf, tn_uhf)
    deficit = tn_base - tp_base
    if deficit < -0.05:
        raise SystemExit(
            f"tp longer than tn by {-deficit:.2f}; route needs a tn loop")
    # Loops sit on the tp run after the TM2 bridge, before the tee.
    looped, added = loops_south(br1, tp_tee, deficit, TP_Y)
    if deficit - added > 0.5:
        raise SystemExit(
            f"equalize short by {deficit - added:.2f} µm "
            f"(added {added:.2f} of {deficit:.2f})")
    tp_trunk = [tp_strap, br0] + looped
    tp_unique = side_len(tp_trunk, tp_vhf, tp_uhf)
    tn_unique = tn_base
    h_spur = added
    tp_metal = poly_region([tp_strap, br0], W)
    tp_metal += poly_region(looped, W)
    tp_metal += poly_region(tp_vhf, W)
    tp_metal += poly_region(tp_uhf, W)
    tn_metal = poly_region(tn_trunk, W)
    tn_metal += poly_region(tn_vhf, W)
    tn_metal += poly_region(tn_uhf, W)
    short_um2 = overlap_area(tp_metal & tn_metal, DBU)
    # Min TM1 space 1.64 µm [DS]. A hit means the drawn gap is under that.
    space_um2 = overlap_area(tp_metal.sized(um(1.64)) & tn_metal, DBU)
    print(f"tp∩tn {short_um2:.4f} µm²  space<1.64 {space_um2:.4f} µm²")
    if short_um2 > 0.01 or space_um2 > 0.5:
        raise SystemExit("tp and tn metal short or violate TM1 space")

    top = ly.create_cell(CELL)
    rot180 = pya.Trans.R180
    top.insert(pya.CellInstArray(vco_id, pya.Trans(um(vco_ox), um(vco_oy))))
    top.insert(pya.CellInstArray(
        vhf_id, pya.Trans(rot180, um(vhf_ox), um(vhf_oy))))
    top.insert(pya.CellInstArray(uhf_id, pya.Trans(um(uhf_ox), um(uhf_oy))))

    def inst_bb(cid, trans):
        return ly.cell(cid).bbox().transformed(trans).to_dtype(ly.dbu)

    bb_vco = inst_bb(vco_id, pya.Trans(um(vco_ox), um(vco_oy)))
    bb_vhf = inst_bb(vhf_id, pya.Trans(rot180, um(vhf_ox), um(vhf_oy)))
    bb_uhf = inst_bb(uhf_id, pya.Trans(um(uhf_ox), um(uhf_oy)))

    def overlaps(a, b, gap=0.0):
        return not (a.right <= b.left + gap or b.right <= a.left + gap
                    or a.top <= b.bottom + gap or b.top <= a.bottom + gap)

    for na, a, nb, b in (
            ("vco", bb_vco, "vhf", bb_vhf),
            ("vco", bb_vco, "uhf", bb_uhf),
            ("vhf", bb_vhf, "uhf", bb_uhf)):
        if overlaps(a, b):
            raise SystemExit(f"overlap {na} {a} vs {nb} {b}")

    # Child TM1 before parent metal, for the short check.
    child_tm1 = pya.Region(top.begin_shapes_rec(tm1))
    child_tm1.merge()
    child_tm2 = pya.Region(top.begin_shapes_rec(tm2))
    child_tm2.merge()

    # tp: TM1, TM2 bridge, TM1. tn: TM1 only.
    stroke(top, tm1, [tp_strap, br0], W, ly)
    stroke(top, tm2, [br0, br1], W, ly)
    stroke(top, tm1, [br1] + tp_trunk[tp_trunk.index(br1) + 1:], W, ly)
    stroke(top, tm1, tp_vhf, W, ly)
    stroke(top, tm1, tp_uhf, W, ly)
    stroke(top, tm1, tn_trunk, W, ly)
    stroke(top, tm1, tn_vhf, W, ly)
    stroke(top, tm1, tn_uhf, W, ly)

    vs_tm = pcell("via_stack", {
        "b_layer": "TopMetal1", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1,
    })
    vs_m1 = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "TopMetal1",
        "vn_columns": 1, "vn_rows": 1,
    })

    def place_via(cid, x, y):
        bb0 = ly.cell(cid).bbox().to_dtype(ly.dbu)
        # Center the via bbox on (x, y).
        ox = x - 0.5 * (bb0.left + bb0.right)
        oy = y - 0.5 * (bb0.bottom + bb0.top)
        top.insert(pya.CellInstArray(cid, pya.Trans(um(ox), um(oy))))
        return bb0, (ox, oy)

    via_sites = {
        "tp_bridge_w": br0,
        "tp_bridge_e": br1,
        "vhf_tp": vhf_tp,
        "vhf_tn": vhf_tn,
        "uhf_tp": uhf_tp,
        "uhf_tn": uhf_tn,
    }
    # Bridge vias are TM1–TM2. Buffer vias are M1–TM1, on the pin.
    # via_stack TopMetal1 pad is exactly TM1.a min (1.64 µm) and DRC flags
    # those landings when they stick past the 2 µm feed end [TOOL]. Cover
    # every via with a parent TM1 pad ≥ 2.0 µm (use 2.2 for margin).
    TM1_VIA_PAD = 1.1  # half-side → 2.2 µm square
    for key in ("tp_bridge_w", "tp_bridge_e"):
        x, y = via_sites[key]
        place_via(vs_tm, x, y)
        top.shapes(tm1).insert(pya.DBox(
            x - TM1_VIA_PAD, y - TM1_VIA_PAD,
            x + TM1_VIA_PAD, y + TM1_VIA_PAD))
    m1_pads = []
    for key in ("vhf_tp", "vhf_tn", "uhf_tp", "uhf_tn"):
        x, y = via_sites[key]
        bb0, _ = place_via(vs_m1, x, y)
        # Parent M1 pad so the stack lands on the child pin metal.
        pad = 0.6
        top.shapes(m1).insert(pya.DBox(x - pad, y - pad, x + pad, y + pad))
        m1_pads.append((x, y, pad))
        top.shapes(tm1).insert(pya.DBox(
            x - TM1_VIA_PAD, y - TM1_VIA_PAD,
            x + TM1_VIA_PAD, y + TM1_VIA_PAD))

    # Labels at the tank end (the strap) for extract.
    top.shapes(tm1txt).insert(pya.DText("tp", pya.DTrans(*tp_strap)))
    top.shapes(tm1txt).insert(pya.DText("tn", pya.DTrans(*tn_strap)))

    parent_tm1 = region_of_shapes(top, tm1)
    parent_tm2 = region_of_shapes(top, tm2)
    # Intentional merge onto the existing straps.
    allow = pya.Region()
    for x, y in (tp_strap, tn_strap):
        allow.insert(pya.Box(um(x - 4), um(y - 6), um(x + 4), um(y + 6)))
    hit1 = (parent_tm1 & child_tm1) - allow
    hit2 = parent_tm2 & child_tm2
    a1 = overlap_area(hit1, ly.dbu)
    a2 = overlap_area(hit2, ly.dbu)
    print(f"TM1 parent∩child outside straps: {a1:.3f} µm²")
    print(f"TM2 parent∩child: {a2:.3f} µm²")
    if a1 > 0.05 or a2 > 0.05:
        for poly in list(hit1.each())[:12]:
            b = poly.bbox().to_dtype(ly.dbu)
            print(f"  TM1 hit ({b.left:.2f},{b.bottom:.2f});"
                  f"({b.right:.2f},{b.top:.2f})")
        for poly in list(hit2.each())[:8]:
            b = poly.bbox().to_dtype(ly.dbu)
            print(f"  TM2 hit ({b.left:.2f},{b.bottom:.2f});"
                  f"({b.right:.2f},{b.top:.2f})")
        raise SystemExit("feed metal shorts child TM1/TM2")

    # vr_lo in the pocket south of VCO, west of UHF, 20 µm gap [P2.7.6c].
    vr_id = load_cell(ly, VR_GDS, "vr_lo")
    vr_bb0 = box_of(ly, vr_id)
    vr_ox = VCO_LL[0]
    vr_oy = VCO_LL[1] - 20.0 - vr_bb0.top
    top.insert(pya.CellInstArray(vr_id, pya.Trans(um(vr_ox), um(vr_oy))))
    vr_bb = inst_bb(vr_id, pya.Trans(um(vr_ox), um(vr_oy)))
    vr_hits = []
    for name, bb in (("vco", bb_vco), ("vhf", bb_vhf), ("uhf", bb_uhf)):
        if overlaps(vr_bb, bb):
            vr_hits.append(name)
    print(f"vr_lo origin=({vr_ox:.3f},{vr_oy:.3f}) "
          f"bbox ({vr_bb.left:.2f},{vr_bb.bottom:.2f});"
          f"({vr_bb.right:.2f},{vr_bb.top:.2f}) overlaps {vr_hits or 'none'}")
    if vr_hits:
        raise SystemExit(f"vr_lo overlaps {vr_hits}")

    bb = top.bbox().to_dtype(ly.dbu)
    area = bb.width() * bb.height() * 1e-6
    gds = os.path.join(LO_OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as zfh:
        shutil.copyfileobj(fh, zfh)

    # Feed-only GDS for Magic and Palace. Same drawn polygons, no devices.
    fly = pya.Layout()
    fly.dbu = DBU
    feed = fly.create_cell("tank_feed")
    ftm1 = fly.layer(126, 0)
    ftm2 = fly.layer(134, 0)
    ftxt = fly.layer(126, 25)
    # Copy parent metal by re-stroking (vias omitted: the TM2 bridge is
    # butt-joined in this extract view by a 2 µm TM1 overlap under each
    # via so the net stays one piece; the overlap is the via landing).
    stroke(feed, ftm1, [tp_strap, br0], W, fly)
    stroke(feed, ftm2, [br0, br1], W, fly)
    stroke(feed, ftm1, [br1] + tp_trunk[tp_trunk.index(br1) + 1:], W, fly)
    stroke(feed, ftm1, tp_vhf, W, fly)
    stroke(feed, ftm1, tp_uhf, W, fly)
    stroke(feed, ftm1, tn_trunk, W, fly)
    stroke(feed, ftm1, tn_vhf, W, fly)
    stroke(feed, ftm1, tn_uhf, W, fly)
    # Via landing pads already included because the TM1 and TM2 strokes
    # share the endpoints br0/br1. Palace/Magic need the via cut as well
    # so the bridge conducts. Copy the via cell's shapes.
    via_cell = ly.cell(vs_tm)
    dst_via = fly.add_cell("tm12_via")
    fly.cell(dst_via).copy_tree(via_cell)
    for key in ("tp_bridge_w", "tp_bridge_e"):
        x, y = via_sites[key]
        bb0 = via_cell.bbox().to_dtype(ly.dbu)
        ox = x - 0.5 * (bb0.left + bb0.right)
        oy = y - 0.5 * (bb0.bottom + bb0.top)
        feed.insert(pya.CellInstArray(dst_via, pya.Trans(um(ox), um(oy))))
    feed.shapes(ftxt).insert(pya.DText("tp", pya.DTrans(*tp_strap)))
    feed.shapes(ftxt).insert(pya.DText("tn", pya.DTrans(*tn_strap)))
    feed_path = os.path.join(EM_DIR, "tank_feed.gds")
    fly.write(feed_path)

    # Palace view: SUBGND under the feed, one vertical port on each tank end.
    ply = pya.Layout()
    ply.dbu = DBU
    p_tm1 = ply.layer(126, 0)
    p_tm2 = ply.layer(134, 0)
    p_sub = ply.layer(210, 0)
    p1 = ply.layer(201, 0)
    p2 = ply.layer(202, 0)
    em = ply.create_cell("tank_feed_em")
    stroke(em, p_tm1, [tp_strap, br0], W, ply)
    stroke(em, p_tm2, [br0, br1], W, ply)
    stroke(em, p_tm1, [br1] + tp_trunk[tp_trunk.index(br1) + 1:], W, ply)
    stroke(em, p_tm1, tp_vhf, W, ply)
    stroke(em, p_tm1, tp_uhf, W, ply)
    stroke(em, p_tm1, tn_trunk, W, ply)
    stroke(em, p_tm1, tn_vhf, W, ply)
    stroke(em, p_tm1, tn_uhf, W, ply)
    em_via = ply.add_cell("tm12_via")
    ply.cell(em_via).copy_tree(via_cell)
    for key in ("tp_bridge_w", "tp_bridge_e"):
        x, y = via_sites[key]
        bb0 = via_cell.bbox().to_dtype(ly.dbu)
        ox = x - 0.5 * (bb0.left + bb0.right)
        oy = y - 0.5 * (bb0.bottom + bb0.top)
        em.insert(pya.CellInstArray(em_via, pya.Trans(um(ox), um(oy))))
    fbb = em.bbox().to_dtype(ply.dbu)
    margin = 40.0
    em.shapes(p_sub).insert(pya.DBox(
        fbb.left - margin, fbb.bottom - margin,
        fbb.right + margin, fbb.top + margin))
    # Port sheet across the trace (taller in y than in x) and short of the
    # neighbour 4 µm away. Half-height 1.4 µm on a 2 µm trace.
    ph = 1.4
    pw = 2.0
    em.shapes(p1).insert(pya.DBox(
        tp_strap[0], tp_strap[1] - ph, tp_strap[0] + pw, tp_strap[1] + ph))
    em.shapes(p2).insert(pya.DBox(
        tn_strap[0], tn_strap[1] - ph, tn_strap[0] + pw, tn_strap[1] + ph))
    em_path = os.path.join(EM_DIR, "tank_feed_em.gds")
    ply.write(em_path)

    old_union = (1619.73 - 127.03) * (1835.46 - (-727.69)) * 1e-6
    new_union = area
    report = {
        "vco_origin_um": [round(vco_ox, 3), round(vco_oy, 3)],
        "vhf_origin_um": [round(vhf_ox, 3), round(vhf_oy, 3)],
        "vhf_rot": 180,
        "uhf_origin_um": [round(uhf_ox, 3), round(uhf_oy, 3)],
        "uhf_rot": 0,
        "vco_bbox_um": [bb_vco.left, bb_vco.bottom, bb_vco.right, bb_vco.top],
        "vhf_bbox_um": [bb_vhf.left, bb_vhf.bottom, bb_vhf.right, bb_vhf.top],
        "uhf_bbox_um": [bb_uhf.left, bb_uhf.bottom, bb_uhf.right, bb_uhf.top],
        "parent_bbox_um": [bb.left, bb.bottom, bb.right, bb.top],
        "parent_area_mm2": area,
        "prior_union_mm2": old_union,
        "tp_um": {
            "trunk": length(tp_trunk),
            "vhf": length(tp_vhf),
            "uhf": length(tp_uhf),
            "unique": tp_unique,
        },
        "tn_um": {
            "trunk": length(tn_trunk),
            "vhf": length(tn_vhf),
            "uhf": length(tn_uhf),
            "unique": tn_unique,
        },
        "spur_h_um": h_spur,
        "w_um": W,
        "pitch_um": PITCH,
        "bridge_local_x": list(TP_BRIDGE),
        "tracks_local_y": {"tp": TP_Y, "tn": TN_Y},
        "vr_lo_origin_um": [round(vr_ox, 3), round(vr_oy, 3)],
        "vr_lo_bbox_um": [vr_bb.left, vr_bb.bottom, vr_bb.right, vr_bb.top],
        "vr_lo_overlaps": vr_hits,
        "ceiling_um": 700.0,
    }
    # JSON-safe bboxes
    for k in ("vco_bbox_um", "vhf_bbox_um", "uhf_bbox_um", "parent_bbox_um",
              "vr_lo_bbox_um"):
        report[k] = [round(float(v), 3) for v in report[k]]
    for side in ("tp_um", "tn_um"):
        report[side] = {kk: round(vv, 3) for kk, vv in report[side].items()}
    report["spur_h_um"] = round(h_spur, 3)
    report["parent_area_mm2"] = round(area, 5)
    report["prior_union_mm2"] = round(old_union, 5)

    summary = os.path.join(LO_OUT, "summary_tank_feed_place.txt")
    lines = [
        "# P2.7.6b tank-feed placement [GDS]\n\n",
        f"Parent `{CELL}` bbox "
        f"({bb.left:.2f},{bb.bottom:.2f})–({bb.right:.2f},{bb.top:.2f}) "
        f"area {area:.4f} mm².\n",
        f"Prior placement union (P2.7.6 polyline) {old_union:.4f} mm². "
        f"This parent is the abutment bbox, not a new die row.\n\n",
        "## Origins (cell origin, µm)\n\n",
        f"| cell | origin | rot |\n|---|---|---:|\n",
        f"| vco_top | ({vco_ox:.3f}, {vco_oy:.3f}) | 0 |\n",
        f"| lo_vhf_top | ({vhf_ox:.3f}, {vhf_oy:.3f}) | 180 |\n",
        f"| lo_uhf_top | ({uhf_ox:.3f}, {uhf_oy:.3f}) | 0 |\n",
        f"| vr_lo | ({vr_ox:.3f}, {vr_oy:.3f}) | 0 |\n\n",
        "## Bboxes (chip µm)\n\n",
        f"- vco ({bb_vco.left:.2f},{bb_vco.bottom:.2f})–"
        f"({bb_vco.right:.2f},{bb_vco.top:.2f})\n",
        f"- vhf ({bb_vhf.left:.2f},{bb_vhf.bottom:.2f})–"
        f"({bb_vhf.right:.2f},{bb_vhf.top:.2f})\n",
        f"- uhf ({bb_uhf.left:.2f},{bb_uhf.bottom:.2f})–"
        f"({bb_uhf.right:.2f},{bb_uhf.top:.2f})\n",
        f"- vr_lo ({vr_bb.left:.2f},{vr_bb.bottom:.2f})–"
        f"({vr_bb.right:.2f},{vr_bb.top:.2f})\n\n",
        "## Feed centerline (TM1 w=2 µm, pitch=4 µm)\n\n",
        f"| side | trunk | VHF branch | UHF branch | unique |\n",
        f"|---|---:|---:|---:|---:|\n",
        f"| tp | {length(tp_trunk):.2f} | {length(tp_vhf):.2f} | "
        f"{length(tp_uhf):.2f} | {tp_unique:.2f} |\n",
        f"| tn | {length(tn_trunk):.2f} | {length(tn_vhf):.2f} | "
        f"{length(tn_uhf):.2f} | {tn_unique:.2f} |\n\n",
        f"Ceiling 700 µm/side. Equalize loops on tp add {h_spur:.2f} µm "
        f"(south of the track, after the bridge).\n",
        f"tp TM2 bridge local x {TP_BRIDGE[0]:.0f}–{TP_BRIDGE[1]:.0f} "
        f"at y={TP_Y:.0f}, across the tn strap.\n",
        f"vr_lo at ({vr_ox:.1f}, {vr_oy:.1f}) overlaps: {vr_hits or 'none'}.\n",
        f"TM1 short check {a1:.3f} µm², TM2 {a2:.3f} µm² "
        f"(strap joins allowed).\n",
    ]
    open(summary, "w").write("".join(lines))
    geo = os.path.join(EM_DIR, "out", "tank_feed_geom.json")
    json.dump(report, open(geo, "w"), indent=2)
    open(geo, "a").write("\n")
    print("".join(lines))
    print(f"wrote {gds}")
    print(f"wrote {feed_path}")
    print(f"wrote {em_path}")
    print(f"tp unique {tp_unique:.2f}  tn unique {tn_unique:.2f}")
    if max(tp_unique, tn_unique) > 700.0:
        raise SystemExit("feed longer than 700 µm ceiling")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
