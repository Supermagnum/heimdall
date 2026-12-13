#!/usr/bin/env python3
"""P2.7.8k — synthesizer top: island + PLL + dig, parent routing, pin promote.

PLL origin (200.000, 2156.330) sits north of VHF (flat DRC). Dig is the
STA-clean LibreLane GDS. Parent M2/M3 routes dig↔PLL (hold, up, dn,
div_out→div0) and true shared straps (vdd, hold island, gate/clr, nbias,
vref). MMD local pin texts get instance-path names on the parent so flat
LVS does not collide leaf nets [decisions 2026-12-12 LVS equates].

    python3 build_synth_top.py
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PLL_OUT = os.path.join(REPO, "analog", "pll", "layout", "p275a", "out")
DIG_DEF = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow_sta", "final", "def", "pll_dig_slow.def")
DIG_GDS = os.path.join(PLL_OUT, "pll_dig_slow.gds.gz")
# Fallbacks if the STA run tree is absent.
DIG_DEF_CTS = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow_gds", "final", "def", "pll_dig_slow.def")
DIG_DEF_OLD = os.path.join(
    REPO, "analog", "pll", "layout", "p275a", "digital", "runs",
    "p275a_pll_dig_slow", "final", "def", "pll_dig_slow.def")
GEOM = os.path.join(REPO, "sim", "em", "lo_routes", "out", "tank_feed_geom.json")

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402

DBU = 0.001
CELL = "synth_top"
# PLL/dig must sit north of the full synth_island bbox (not only VHF).
# Island top ≈ 2219 µm; placing at VHF_TOP (2133) overlapped island metal
# and shorted dig↔PLL↔power in flat LVS [P2.7.8h].
PLL_LOCAL_BOTTOM = -3.0
DIG_GAP = 20.0
CUSTOM_GAP = 20.0
PLL_ORIGIN_X = 200.000
ROUTE_HW = 0.30  # M2/M3 half-width (matches pll_analog_top parent)
# TopMetal1: TM1.a min width 1.64 µm; TV1.a = 0.42; TV1.d enclosure 0.42 [DS].
TM1_HW = 0.85  # → 1.70 µm tracks/pads


def um(x):
    return int(round(float(x) / DBU))


def load_gz(ly, path, name_hint):
    src = pya.Layout()
    if path.endswith(".gz"):
        with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
            with gzip.open(path, "rb") as f:
                t.write(f.read())
            tmp = t.name
        src.read(tmp)
        os.unlink(tmp)
    else:
        src.read(path)
    src_top = None
    for c in src.each_cell():
        if c.name == name_hint:
            src_top = c
            break
    if src_top is None:
        tops = [c for c in src.each_cell()
                if not any(True for _ in c.each_parent_inst())]
        src_top = tops[0] if tops else src.top_cell()
    cid = ly.add_cell(name_hint)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = name_hint
    return cid


def def_die_um(path):
    """Parse DIEAREA from a LEF/DEF (DBU/µm = 1000 for LibreLane IHP)."""
    txt = open(path, errors="ignore").read()
    m = re.search(
        r"DIEAREA\s*\(\s*([0-9.]+)\s+([0-9.]+)\s*\)\s*\(\s*([0-9.]+)\s+([0-9.]+)\s*\)",
        txt)
    if not m:
        raise SystemExit(f"no DIEAREA in {path}")
    x0, y0, x1, y1 = map(float, m.groups())
    # OpenROAD DEF units: 1000 DBU per µm for this flow [TOOL].
    return (x0 / 1000.0, y0 / 1000.0, x1 / 1000.0, y1 / 1000.0)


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


def shift(bb, ox, oy):
    return (bb[0] + ox, bb[1] + oy, bb[2] + ox, bb[3] + oy)


def parse_def_pins(path):
    """Return {name: (x_um, y_um, layer)} from a LibreLane DEF."""
    txt = open(path, errors="ignore").read()
    m = re.search(r"PINS\s+(\d+)\s*;(.*?)END PINS", txt, re.S)
    if not m:
        return {}
    pins = {}
    for block in re.finditer(
            r"-\s+(\S+)\s+\+ NET\s+\S+.*?\+ LAYER\s+(\S+)\s+"
            r"\(\s*([-\d]+)\s+([-\d]+)\s*\)\s*\(\s*([-\d]+)\s+([-\d]+)\s*\)"
            r".*?\+ (?:PLACED|FIXED)\s+\(\s*([-\d]+)\s+([-\d]+)\s*\)",
            m.group(2), re.S):
        name = block.group(1)
        layer = block.group(2)
        x = int(block.group(7)) / 1000.0
        y = int(block.group(8)) / 1000.0
        pins[name] = (x, y, layer)
    return pins


def pll_face_pins(ly, pll_cid):
    """Top-level Metal2 pin texts on pll_analog_top → {name: (x,y)} local."""
    cell = ly.cell(pll_cid)
    out = {}
    for li in ly.layer_indices():
        info = ly.get_info(li)
        if info.datatype != 25:
            continue
        for sh in cell.shapes(li).each():
            if sh.is_text():
                t = sh.text
                out[t.string] = (t.trans.disp.x * ly.dbu,
                                 t.trans.disp.y * ly.dbu)
    return out


def box_metal(top, ly, layer_name, x0, y0, x1, y1, hw=ROUTE_HW):
    # IHP: M2=10/0, Via2=29/0 (M2↔M3), M3=30/0. Via1=19/0 is
    # forbidden on the parent (M2/M3 only) [P2.7.8h / GDS].
    layers = {
        "Metal2": ly.layer(10, 0),
        "Metal3": ly.layer(30, 0),
        "Via2": ly.layer(29, 0),
    }
    li = layers[layer_name]
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    top.shapes(li).insert(pya.DBox(xa - hw, ya - hw, xb + hw, yb + hw))


def via2(top, ly, x, y, hw=0.095):
    """Via2 (layer 29) between Metal2 and Metal3 — not Via1 (19).

    IHP V2.a: Via2 width is min=max=0.19 µm → half-width 0.095.
    """
    li = ly.layer(29, 0)
    top.shapes(li).insert(pya.DBox(x - hw, y - hw, x + hw, y + hw))
    # Landing pads so M2 and M3 enclose the via (Vn.c is tiny; keep
    # ≥ ROUTE_HW metal for manufacturable enclosure).
    pad = max(ROUTE_HW, hw + 0.05)
    for L in (10, 30):
        top.shapes(ly.layer(L, 0)).insert(
            pya.DBox(x - pad, y - pad, x + pad, y + pad))


def label_pin(top, ly, net, x, y, metal="Metal2"):
    """Promote a top-level pin text on metal datatype 25."""
    lnum = {
        "Metal1": 8, "Metal2": 10, "Metal3": 30,
        "TopMetal1": 126, "TopMetal2": 134,
    }.get(metal, 8)
    li = ly.layer(lnum, 25)
    top.shapes(li).insert(pya.DText(net, pya.DTrans(x, y)))


def route_orth(top, ly, metal, pts):
    """Draw an orthogonal polyline on one metal."""
    for a, b in zip(pts, pts[1:]):
        box_metal(top, ly, metal, a[0], a[1], b[0], b[1])


def dig_land(dig_bb, side, pin_xy, clearance=None):
    """Landing centre so parent metal touches the dig edge from outside.

    With half-width ROUTE_HW, clearance=ROUTE_HW puts the inner metal edge
    on the dig bbox — no interior entry [decisions 2026-12-12].
    """
    if clearance is None:
        clearance = ROUTE_HW
    x0, y0, x1, y1 = dig_bb
    px, py = pin_xy
    if side == "west":
        return (x0 - clearance, py)
    if side == "east":
        return (x1 + clearance, py)
    if side == "south":
        return (px, y0 - clearance)
    if side == "north":
        return (px, y1 + clearance)
    raise ValueError(side)


def route_dig_pll(top, ly, dig_bb, dig_pins, dig_ox, dig_oy, pll_faces,
                  pll_origin, pll_bb, south_y_up, south_y_dn, south_y_div):
    """Dig↔PLL parent routes — outside dig; no long runs through PLL [P2.7.8i].

    PLL up/dn/hold pin metal ends ~140 µm west of the PLL east face and does
    not reach the outer bbox. Approach from the dig–PLL gap at the pin Y and
    enter only with a short horizontal stub to the pin tip. Verticals stay
    outside the PLL footprint (same failure mode as parent-in-dig).
    """
    labels = []
    ox, oy = pll_origin
    # Shared gap column: up stays on M2; dn uses M3 for the long run so
    # the two nets can occupy the same corridor without shorting [P2.7.8i].
    pll_east_out = pll_bb[2] + ROUTE_HW
    pll_west_out = pll_bb[0] - ROUTE_HW
    gap_col = pll_bb[2] + 4.0
    hold_col = pll_bb[2] + 10.0
    dig_stub_hw = 0.20

    def abs_pll(name):
        x, y = pll_faces[name]
        return (ox + x, oy + y)

    def abs_dig(name):
        x, y, _ = dig_pins[name]
        return (dig_ox + x, dig_oy + y)

    def box_hw(metal, x0, y0, x1, y1, hw):
        box_metal(top, ly, metal, x0, y0, x1, y1, hw=hw)

    # ---- hold: dig west M3 → gap Via2 → M2 along pin Y into PLL tip ----
    if "hold" in dig_pins and "hold" in pll_faces:
        dh = abs_dig("hold")
        ph = abs_pll("hold")
        land = dig_land(dig_bb, "west", dh)
        gap_x = 0.5 * (land[0] + hold_col)
        route_orth(top, ly, "Metal3", [land, (gap_x, land[1])])
        via2(top, ly, gap_x, land[1])
        route_orth(top, ly, "Metal2", [
            (gap_x, land[1]), (gap_x, ph[1]),
            (hold_col, ph[1]), ph,
        ])
        labels.append(("hold", ph[0], ph[1], "Metal2"))

    # ---- up: M2 south of dig → gap column → north → stub into PLL ----
    if "up" in dig_pins and "up" in pll_faces:
        dd = abs_dig("up")
        pp = abs_pll("up")
        land = dig_land(dig_bb, "south", dd, clearance=dig_stub_hw)
        box_hw("Metal2", land[0], land[1], land[0], south_y_up, dig_stub_hw)
        route_orth(top, ly, "Metal2", [
            (land[0], south_y_up), (gap_col, south_y_up),
            (gap_col, pp[1]), pp,
        ])
        labels.append(("up", pp[0], pp[1], "Metal2"))

    # ---- dn: M2 dig land → Via2 → M3 corridor (outside PLL) → Via2 → M2 stub ----
    if "dn" in dig_pins and "dn" in pll_faces:
        dd = abs_dig("dn")
        pp = abs_pll("dn")
        land = dig_land(dig_bb, "south", dd, clearance=dig_stub_hw)
        # Drop via 1 µm south so the Via2 M2 pad does not touch the up stub.
        via_y = dig_bb[1] - 1.0
        box_hw("Metal2", land[0], land[1], land[0], via_y, dig_stub_hw)
        via2(top, ly, land[0], via_y)
        # Stay on M3 only outside the PLL; drop to M2 at the east face.
        route_orth(top, ly, "Metal3", [
            (land[0], via_y), (land[0], south_y_dn), (gap_col, south_y_dn),
            (gap_col, pp[1]), (pll_east_out, pp[1]),
        ])
        via2(top, ly, pll_east_out, pp[1])
        route_orth(top, ly, "Metal2", [(pll_east_out, pp[1]), pp])
        labels.append(("dn", pp[0], pp[1], "Metal2"))

    # ---- div_out: jog east of dig → south → west of PLL → stub to div0 ----
    if "div_out" in dig_pins and "div0" in pll_faces:
        dd = abs_dig("div_out")
        pd = abs_pll("div0")
        land = dig_land(dig_bb, "east", dd)
        jog_x = land[0] + 6.0
        sy = south_y_div
        route_orth(top, ly, "Metal3", [
            land, (jog_x, land[1]), (jog_x, sy), (pll_west_out, sy),
            (pll_west_out, pd[1]),
        ])
        via2(top, ly, pll_west_out, pd[1])
        route_orth(top, ly, "Metal2", [(pll_west_out, pd[1]), pd])
        # Sch maps dig.div_out → div0; one label avoids div0|div_out pipe.
        labels.append(("div0", pd[0], pd[1], "Metal2"))

    return labels


def rename_dig_supply_texts(ly, dig_cid):
    """Rename dig supply / feedback pin texts on the cell copy.

    VPWR/VGND → VR_DIG/gnd_dig; div_out → div0 (sch naming, not an equate)
    [decisions 2026-12-12 LVS equates].
    """
    cell = ly.cell(dig_cid)
    mapping = {"VPWR": "VR_DIG", "VGND": "gnd_dig", "div_out": "div0"}
    n = 0
    for li in ly.layer_indices():
        info = ly.get_info(li)
        if info.datatype != 25:
            continue
        for sh in cell.shapes(li).each():
            if not sh.is_text():
                continue
            new = mapping.get(sh.text.string)
            if new is None:
                continue
            t = sh.text
            t.string = new
            sh.text = t
            n += 1
    return n


def label_dig_supplies(top, ly, dig_bb, dig_pins, dig_ox, dig_oy):
    """Top pin texts VR_DIG / gnd_dig on dig TM2 pin coordinates.

    Texts only (no parent TM2 into the dig). Soft-merge with dig supply
    metal; schematic maps dig VPWR/VGND → these names.
    """
    labels = []
    for dig_name, top_name in (("VPWR", "VR_DIG"), ("VGND", "gnd_dig")):
        if dig_name not in dig_pins:
            continue
        px = dig_ox + dig_pins[dig_name][0]
        py = dig_oy + dig_pins[dig_name][1]
        label_pin(top, ly, top_name, px, py, "TopMetal2")
        labels.append((top_name, px, py, "TopMetal2"))
    return labels


MMD_LOCAL_PINS = ("fin", "modin", "p", "fo", "modout")


def clear_cell_pin_texts(cell, ly, names):
    """Erase datatype-25 texts whose string is in names (shared-cell safe)."""
    want = set(names)
    for li in ly.layer_indices():
        if ly.get_info(li).datatype != 25:
            continue
        erase = [sh for sh in cell.shapes(li).each()
                 if sh.is_text() and sh.text.string in want]
        for sh in erase:
            cell.shapes(li).erase(sh)


def via1_m2_lift(cell, ly, x, y, pad=0.30):
    """M1→M2 lift inside a child cell (not synth_top parent Via1).

    IHP Via1 width 0.19 µm; M1/M2 pads enclose for V1.c.
    """
    hw = 0.095
    cell.shapes(ly.layer(19, 0)).insert(
        pya.DBox(x - hw, y - hw, x + hw, y + hw))
    for L in (8, 10):
        cell.shapes(ly.layer(L, 0)).insert(
            pya.DBox(x - pad, y - pad, x + pad, y + pad))


def via_stack_m1_to_m4(cell, ly, x, y, pad=0.30):
    """Via1/Via2/Via3 stack landing on existing child M1 → M4.

    Do not draw a new M1 pad: escapes are M4 and parent/island M1 at the
    pin causes M1.b; use the leaf's M1 and stack up [P2.7.8m].
    """
    hw = 0.095
    for Lvia in (19, 29, 49):
        cell.shapes(ly.layer(Lvia, 0)).insert(
            pya.DBox(x - hw, y - hw, x + hw, y + hw))
    for Lmet in (10, 30, 50):
        cell.shapes(ly.layer(Lmet, 0)).insert(
            pya.DBox(x - pad, y - pad, x + pad, y + pad))


def via_stack_m2_to_m4(cell, ly, x, y, pad=0.30):
    """Via2+Via3 stack M2→M4 (face pin drop)."""
    hw = 0.095
    for Lvia in (29, 49):
        cell.shapes(ly.layer(Lvia, 0)).insert(
            pya.DBox(x - hw, y - hw, x + hw, y + hw))
    for Lmet in (10, 30, 50):
        cell.shapes(ly.layer(Lmet, 0)).insert(
            pya.DBox(x - pad, y - pad, x + pad, y + pad))


def via_stack_m2_to_tm1(cell, ly, x, y, pad=0.30):
    """Via2..TopVia1 stack M2→TM1 (over M4 island spines).

    Via2–Via4: 0.19 µm (Vn.a). TopVia1: 0.42 µm (TV1.a). M5/TM1 pads
    1.70 µm so TM1.a and TV1.d (0.42 µm enclosure) pass [P2.7.8o].
    """
    hw_vn = 0.095
    hw_tv1 = 0.21
    for Lvia in (29, 49, 66):
        cell.shapes(ly.layer(Lvia, 0)).insert(
            pya.DBox(x - hw_vn, y - hw_vn, x + hw_vn, y + hw_vn))
    cell.shapes(ly.layer(125, 0)).insert(
        pya.DBox(x - hw_tv1, y - hw_tv1, x + hw_tv1, y + hw_tv1))
    for Lmet in (10, 30, 50):
        cell.shapes(ly.layer(Lmet, 0)).insert(
            pya.DBox(x - pad, y - pad, x + pad, y + pad))
    for Lmet in (67, 126):
        cell.shapes(ly.layer(Lmet, 0)).insert(
            pya.DBox(x - TM1_HW, y - TM1_HW, x + TM1_HW, y + TM1_HW))


def stroke_tm1(cell, ly, pts, hw=TM1_HW):
    """Orthogonal TM1 polyline with W×W vertex caps (avoids TM1.a at L-corners)."""
    tm1 = ly.layer(126, 0)
    for a, b in zip(pts, pts[1:]):
        cell.shapes(tm1).insert(pya.DBox(
            min(a[0], b[0]) - hw, min(a[1], b[1]) - hw,
            max(a[0], b[0]) + hw, max(a[1], b[1]) + hw))
    for x, y in pts:
        cell.shapes(tm1).insert(pya.DBox(x - hw, y - hw, x + hw, y + hw))


def collect_child_pin_abs(top, ly, cell_name, pin_name):
    """Absolute (x,y) of pin_name texts whose shape cell matches cell_name."""
    hits = []
    for li in ly.layer_indices():
        if ly.get_info(li).datatype != 25:
            continue
        it = top.begin_shapes_rec(li)
        while not it.at_end():
            sh = it.shape()
            if (sh.is_text() and sh.text.string == pin_name
                    and it.cell().name == cell_name):
                tr = it.dtrans()
                pt = tr * pya.DPoint(sh.text.x * ly.dbu, sh.text.y * ly.dbu)
                hits.append((pt.x, pt.y))
            it.next()
    return hits


# Island child M2 pin → north-face escape. Coords are real pin texts with
# existing child Via1→M2 — no new stacks into M1 [decisions 2026-12-13].
# metal: M4 default; TM1 where M4 spines block the north run (vref).
# escape_x must clear foreign M4: nbias old ex=980.59 hit lo_vhf M4 spine.
ISLAND_FACE_ESCAPES = {
    # net: (m2_x, m2_y, escape_x, metal)
    "vdd": (822.18, 1782.26, 822.18, "M4"),
    "hold": (292.54, 1663.50, 292.54, "M4"),
    "nbias": (976.59, 1372.39, 976.59, "M4"),
    "vref": (1588.76, 1509.22, 1588.76, "TM1"),
}


def add_island_north_escapes(isl_cell, ly, isl_bb):
    """North escapes from child M2 pins; M2 face pads on the rim.

    Land only on existing child M2. Run on M4 when the column is clear;
    vref uses TM1 to clear lo_vhf / johnson M4 spines that shorted
    gnd|vout|vref [P2.7.8n escape bisect].
    """
    rim_y = isl_bb[3]
    face_y = rim_y - 0.40
    faces = {}
    hw = 0.30
    escape_allow = os.environ.get("ESCAPE_NETS", "").strip()
    allow = set(escape_allow.split(",")) if escape_allow else None
    for net, (px, py, ex, metal) in ISLAND_FACE_ESCAPES.items():
        if allow is not None and net not in allow:
            continue
        if metal == "TM1":
            via_stack_m2_to_tm1(isl_cell, ly, px, py)
            via_stack_m2_to_tm1(isl_cell, ly, ex, face_y)
            stroke_tm1(isl_cell, ly, [(px, py), (ex, py), (ex, face_y)])
        else:
            via_stack_m2_to_m4(isl_cell, ly, px, py)
            via_stack_m2_to_m4(isl_cell, ly, ex, face_y)
            isl_cell.shapes(ly.layer(50, 0)).insert(
                pya.DBox(min(px, ex) - hw, py - hw, max(px, ex) + hw, py + hw))
            isl_cell.shapes(ly.layer(50, 0)).insert(
                pya.DBox(ex - hw, py - hw, ex + hw, face_y + hw))
        isl_cell.shapes(ly.layer(10, 0)).insert(
            pya.DBox(ex - 0.40, face_y - 0.40, ex + 0.40, rim_y))
        isl_cell.shapes(ly.layer(10, 25)).insert(
            pya.DText(net, pya.DTrans(ex, face_y)))
        faces[net] = (ex, face_y)
    return faces


# Strap bisect groups [P2.7.8m]: dig→rip first, then each island face.
STRAP_GROUP_ALL = ("dig_rip", "vdd", "hold", "nbias", "vref")


def route_true_straps(top, ly, dig_bb, isl_cid, isl_bb, island_faces,
                      pll_origin, pll_faces_abs, pll_bb, groups=None):
    """Parent M2/M3 straps for nets that are truly one net in the sch.

    Classification [decisions 2026-12-12 / 2026-12-13]:
      STRAP (outside children): vdd among pll/mmd/rip + island face;
        hold / nbias / vref island face ↔ pll; gate; clr (dig land → rip).
      PATH-NAME: mmd fin/fo/modin/modout/p
    Parent metal never enters the island or dig footprint; island↔pll
    jogs west of PLL so verticals do not cross the PLL body.

    groups: iterable of STRAP_GROUP_ALL names; None → all. Used to bisect
    strap shorts (device-count drop) one group at a time [P2.7.8m].
    """
    del isl_cid
    if groups is None:
        groups = STRAP_GROUP_ALL
    groups = set(groups)
    labels = []
    west_x = min(isl_bb[0] - 10.0, pll_bb[0] - 10.0, 100.0)
    # Island-north M2 westbound tracks: must stay south of PLL bottom
    # (≈2239.33). nbias/vref at +12/+18 entered PLL X×Y [P2.7.8n].
    # Then Via2 → M3 north on a west-of-PLL column.
    north_gap_y0 = isl_bb[3] + 8.0
    face_gap_y = {
        "hold": north_gap_y0,          # ≈2227.3
        "vdd": north_gap_y0 + 3.0,     # ≈2230.3
        "nbias": north_gap_y0 + 6.0,   # ≈2233.3
        "vref": north_gap_y0 + 9.0,    # ≈2236.3  (PLL bottom ≈2239.3)
    }
    # Lower gap_y nets → west-er clear column (higher-Y M2 westbound must
    # not cross a lower net's M2 stub; M3 north is per-column).
    face_clear_x = {
        "hold": pll_bb[0] - 30.0,
        "vdd": pll_bb[0] - 24.0,
        "nbias": pll_bb[0] - 18.0,
        "vref": pll_bb[0] - 12.0,
    }
    clear_x = face_clear_x["vdd"]

    def island_land(fx):
        """Parent landing just north of the island rim (no interior entry)."""
        return (fx, isl_bb[3] + ROUTE_HW)

    # --- vdd among PLL + customs (+ optional island north face) ---
    if "vdd" in groups:
        vdd_pll = pll_faces_abs.get(
            "vdd", (pll_origin[0] - 13.0, pll_origin[1] + 535.8))
        vdd_mmd0 = (1479.52, 2860.39)
        vdd_mmd1 = (1794.03, 2860.39)
        vdd_rip = (2728.34, 2921.85)
        # Spine north of rip (top ≈ 2922) — old spine_y=2870 ran M3 through
        # rip and shorted vdd|gnd|q0|q1|q2|div8 [P2.7.8n].
        spine_y = max(vdd_pll[1] + 20.0, pll_bb[3] + 20.0, vdd_rip[1] + 8.0)
        via2(top, ly, vdd_pll[0], vdd_pll[1])
        via2(top, ly, vdd_mmd0[0], spine_y)
        via2(top, ly, vdd_mmd1[0], spine_y)
        via2(top, ly, vdd_rip[0], spine_y)
        route_orth(top, ly, "Metal3", [
            (vdd_pll[0], vdd_pll[1]), (west_x, vdd_pll[1]),
            (west_x, spine_y), (vdd_rip[0], spine_y),
        ])
        route_orth(top, ly, "Metal2", [(vdd_mmd0[0], spine_y), vdd_mmd0])
        route_orth(top, ly, "Metal2", [(vdd_mmd1[0], spine_y), vdd_mmd1])
        route_orth(top, ly, "Metal2", [(vdd_rip[0], spine_y), vdd_rip])
        labels.append(("vdd", vdd_pll[0], vdd_pll[1], "Metal2"))
        if "vdd" in island_faces:
            fx, _fy = island_faces["vdd"]
            land = island_land(fx)
            gap_y = face_gap_y["vdd"]
            cx = face_clear_x["vdd"]
            # M2: land → west to clear_x; Via2; M3 north to spine.
            route_orth(top, ly, "Metal2", [
                land, (fx, gap_y), (cx, gap_y),
            ])
            via2(top, ly, cx, gap_y)
            via2(top, ly, cx, spine_y)
            route_orth(top, ly, "Metal3", [(cx, gap_y), (cx, spine_y)])
            labels.append(("vdd", land[0], land[1], "Metal2"))

    # --- hold / nbias / vref: island north → west of PLL → PLL face ---
    for net in ("hold", "nbias", "vref"):
        if net not in groups:
            continue
        if net not in island_faces or net not in pll_faces_abs:
            continue
        fx, _fy = island_faces[net]
        land = island_land(fx)
        px, py = pll_faces_abs[net]
        cx = face_clear_x[net]
        gap_y = face_gap_y[net]
        # vref fx is east of dig: M2 westbound crossed up; M3 westbound
        # crossed div0 M3. Use TM1 for the long west+north run [P2.7.8n].
        route_orth(top, ly, "Metal2", [land, (fx, gap_y)])
        if net == "vref":
            via_stack_m2_to_tm1(top, ly, fx, gap_y)
            via_stack_m2_to_tm1(top, ly, cx, py)
            stroke_tm1(top, ly, [(fx, gap_y), (cx, gap_y), (cx, py)])
        else:
            route_orth(top, ly, "Metal2", [(fx, gap_y), (cx, gap_y)])
            via2(top, ly, cx, gap_y)
            via2(top, ly, cx, py)
            route_orth(top, ly, "Metal3", [(cx, gap_y), (cx, py)])
        route_orth(top, ly, "Metal2", [(cx, py), (px, py)])
        labels.append((net, land[0], land[1], "Metal2"))
        labels.append((net, px, py, "Metal2"))

    # --- gate / clr: dig north → mmd–rip gap → rip west face ---
    # Both rip pins on west face (x=1817.58). Spines west of rip bb (1817.33).
    # Rise above dig before going east (land-Y eastbound shorted clr to dig
    # north ports). West net (gate) uses the higher gap Y so its east run
    # clears the east net (clr) riser [P2.7.8n].
    if "dig_rip" in groups:
        gate_rip = (1817.58, 2895.13)
        clr_rip = (1817.58, 2874.33)
        gate_land = dig_land(dig_bb, "north", (1230.07, dig_bb[3]))
        clr_land = dig_land(dig_bb, "north", (1239.67, dig_bb[3]))
        gap_y_c = dig_bb[3] + 8.0   # east land — lower corridor
        gap_y_g = dig_bb[3] + 14.0  # west land — higher corridor
        # mmd1 east ≈ 1797.3, rip west ≈ 1817.3 — two columns in that gap.
        spine_g = 1805.0
        spine_c = 1811.0
        route_orth(top, ly, "Metal2", [
            clr_land, (clr_land[0], gap_y_c),
            (spine_c, gap_y_c), (spine_c, clr_rip[1]), clr_rip,
        ])
        route_orth(top, ly, "Metal2", [
            gate_land, (gate_land[0], gap_y_g),
            (spine_g, gap_y_g), (spine_g, gate_rip[1]), gate_rip,
        ])
        labels.append(("gate", gate_rip[0], gate_rip[1], "Metal2"))
        labels.append(("clr", clr_rip[0], clr_rip[1], "Metal2"))
    return labels


def strip_nw_texts(ly):
    """Remove TEXT-63 NW/SUB net-naming labels on well/substrate.

    Real Cont+M1 taps + Metal1 pin text name the bulk; the TEXT-63
    soft-connect hid missing straps [decisions 2026-12-13].
    """
    n = 0
    for c in ly.each_cell():
        for li in ly.layer_indices():
            if ly.get_info(li).layer != 63:
                continue
            erase = []
            for sh in c.shapes(li).each():
                if not sh.is_text():
                    continue
                tu = sh.text.string.upper()
                if tu.startswith("NW") or tu.startswith("SUB"):
                    erase.append(sh)
            for sh in erase:
                c.shapes(li).erase(sh)
                n += 1
    return n


def label_mmd_instance_paths(top, ly):
    """Replace shared-cell MMD local texts with parent instance-path labels."""
    labels = []
    mmd_cid = None
    for inst in top.each_inst():
        if inst.cell.name == "pll_mmd23":
            mmd_cid = inst.cell.cell_index()
            break
    if mmd_cid is None:
        return labels
    cell = ly.cell(mmd_cid)
    local_pins = {}
    for li in ly.layer_indices():
        if ly.get_info(li).datatype != 25:
            continue
        for sh in cell.shapes(li).each():
            if sh.is_text() and sh.text.string in MMD_LOCAL_PINS:
                t = sh.text
                local_pins[t.string] = (t.trans.disp.x * ly.dbu,
                                        t.trans.disp.y * ly.dbu)
    clear_cell_pin_texts(cell, ly, MMD_LOCAL_PINS)
    insts = [inst for inst in top.each_inst()
             if inst.cell.name == "pll_mmd23"]
    insts.sort(key=lambda i: i.dcplx_trans.disp.x)
    for idx, inst in enumerate(insts):
        prefix = f"mmd{idx}"
        tr = inst.dcplx_trans
        for pin, (lx, ly_) in local_pins.items():
            pt = tr * pya.DPoint(lx, ly_)
            name = f"{prefix}_{pin}"
            label_pin(top, ly, name, pt.x, pt.y, "Metal1")
            labels.append((name, pt.x, pt.y, "Metal1"))
    return labels


def promote_child_pins(top, ly, keep_names):
    """Copy named pin texts from direct children onto synth_top.

    Skips nets already labelled by parent routing. keep_names is the set
    of top ports to promote; others stay hierarchical only.
    """
    already = set()
    for li in ly.layer_indices():
        info = ly.get_info(li)
        if info.datatype != 25:
            continue
        for sh in top.shapes(li).each():
            if sh.is_text():
                already.add(sh.text.string)

    promoted = []
    for inst in top.each_inst():
        dx = inst.trans.disp.x * ly.dbu
        dy = inst.trans.disp.y * ly.dbu
        # Flattened text walk one level (child top shapes only).
        for li in ly.layer_indices():
            info = ly.get_info(li)
            if info.datatype != 25:
                continue
            for sh in inst.cell.shapes(li).each():
                if not sh.is_text():
                    continue
                name = sh.text.string
                if name not in keep_names or name in already:
                    continue
                x = dx + sh.text.trans.disp.x * ly.dbu
                y = dy + sh.text.trans.disp.y * ly.dbu
                metal = ("Metal2" if info.layer == 10
                         else "Metal3" if info.layer == 30
                         else "Metal1")
                label_pin(top, ly, name, x, y, metal)
                already.add(name)
                promoted.append((name, x, y, metal, inst.cell.name))
    return promoted


def main():
    os.makedirs(OUT, exist_ok=True)
    # STRAP_GROUPS=dig_rip,vdd,... or "none" / "all" [P2.7.8m bisect].
    sg = os.environ.get("STRAP_GROUPS", "all").strip().lower()
    if sg in ("", "all"):
        strap_groups = list(STRAP_GROUP_ALL)
    elif sg in ("none", "off", "0"):
        strap_groups = []
    else:
        strap_groups = [g.strip() for g in sg.split(",") if g.strip()]
        bad = [g for g in strap_groups if g not in STRAP_GROUP_ALL]
        if bad:
            raise SystemExit(f"unknown STRAP_GROUPS {bad}; "
                             f"want {STRAP_GROUP_ALL}")
    print(f"STRAP_GROUPS={strap_groups}", flush=True)
    geom = json.load(open(GEOM)) if os.path.exists(GEOM) else {}
    vco_bb = tuple(geom.get("vco_bbox_um", (200.0, 1100.0, 827.18, 1835.46)))
    vco_ox, vco_oy = geom.get("vco_origin_um", (420.78, 1115.2))

    ly = pya.Layout()
    ly.dbu = DBU
    top = ly.create_cell(CELL)

    island = load_gz(ly, os.path.join(OUT, "synth_island.gds.gz"), "synth_island")
    top.insert(pya.CellInstArray(island, pya.Trans(0, 0)))
    isl_bb0 = ly.cell(island).bbox().to_dtype(ly.dbu)
    # Sit PLL/dig north of the full island (clear DIG_GAP).
    pll_origin_y = isl_bb0.top + DIG_GAP - PLL_LOCAL_BOTTOM
    pll_origin = (PLL_ORIGIN_X, pll_origin_y)
    # South-channel tracks just under the PLL/dig bottom edge.
    south_base = isl_bb0.top + DIG_GAP - 8.0
    south_y_up = south_base
    south_y_dn = south_base - 2.0
    south_y_div = south_base - 4.0

    pll = load_gz(ly, os.path.join(PLL_OUT, "pll_analog_top.gds.gz"),
                  "pll_analog_top")
    pll_bb0 = ly.cell(pll).bbox().to_dtype(ly.dbu)
    # Origin is cell (0,0) place; pll local bbox starts at -15.3.
    top.insert(pya.CellInstArray(
        pll, pya.Trans(um(pll_origin[0]), um(pll_origin[1]))))
    pll_bb = (
        pll_origin[0] + pll_bb0.left, pll_origin[1] + pll_bb0.bottom,
        pll_origin[0] + pll_bb0.right, pll_origin[1] + pll_bb0.top,
    )
    # CP local from inventory / prior measure.
    cp_local = (426.0, 205.6, 826.8, 532.1)
    cp_bb = shift(cp_local, *pll_origin)

    # L2n0 pocket (core-tank north) [GDS/HAND].
    l2_local = (-60.1, 500.0, 127.0, 713.8)
    l2_bb = shift(l2_local, vco_ox, vco_oy)
    d_cp_l2 = edge_gap(cp_bb, l2_bb)

    # AFE dig east of PLL — real LibreLane GDS when present [GDS].
    if os.path.exists(DIG_DEF):
        dig_def = DIG_DEF
    elif os.path.exists(DIG_DEF_CTS):
        dig_def = DIG_DEF_CTS
    else:
        dig_def = DIG_DEF_OLD
    dig_die = def_die_um(dig_def)
    dig_w = dig_die[2] - dig_die[0]
    dig_h = dig_die[3] - dig_die[1]
    dig_ox = pll_bb[2] + DIG_GAP
    dig_oy = pll_bb[1]
    dig_note = "LibreLane DEF abstract (no GDS)"
    places = []
    dig_pins = parse_def_pins(dig_def) if os.path.exists(dig_def) else {}

    def place_by_ll(cid, bb0, x_ll, y_ll, name):
        ox = x_ll - bb0.left
        oy = y_ll - bb0.bottom
        top.insert(pya.CellInstArray(cid, pya.Trans(um(ox), um(oy))))
        places.append((name, x_ll, y_ll, x_ll + bb0.width(), y_ll + bb0.height()))
        return x_ll + bb0.width()

    dig = None
    if os.path.exists(DIG_GDS):
        dig = load_gz(ly, DIG_GDS, "pll_dig_slow")
        dig_bb0 = ly.cell(dig).bbox().to_dtype(ly.dbu)
        place_by_ll(dig, dig_bb0, dig_ox, dig_oy, "pll_dig_slow")
        dig_bb = (dig_ox, dig_oy, dig_ox + dig_bb0.width(), dig_oy + dig_bb0.height())
        dig_w, dig_h = dig_bb0.width(), dig_bb0.height()
        dig_note = "LibreLane STA-clean GDS (p275a_pll_dig_slow_sta)"
        rename_dig_supply_texts(ly, dig)
    else:
        dig_bb = (dig_ox, dig_oy, dig_ox + dig_w, dig_oy + dig_h)
        txt = ly.layer(8, 25)
        top.shapes(txt).insert(pya.DText(
            "pll_dig_slow_abs",
            pya.DTrans(0.5 * (dig_bb[0] + dig_bb[2]),
                       0.5 * (dig_bb[1] + dig_bb[3]))))

    # Custom TSPC cells north of dig. Cell origins are not at the bbox LL
    # (negative local Y on mmd/rip) — place so real bboxes abut with
    # CUSTOM_GAP and stay clear of the PLL top [GDS].
    mmd = load_gz(ly, os.path.join(PLL_OUT, "pll_mmd23.gds.gz"), "pll_mmd23")
    rip = load_gz(ly, os.path.join(PLL_OUT, "pll_bandcal_rip.gds.gz"),
                  "pll_bandcal_rip")
    mmd_bb0 = ly.cell(mmd).bbox().to_dtype(ly.dbu)
    rip_bb0 = ly.cell(rip).bbox().to_dtype(ly.dbu)
    custom_bot = max(dig_bb[3], pll_bb[3]) + CUSTOM_GAP
    x_left = dig_ox
    x_left = place_by_ll(mmd, mmd_bb0, x_left, custom_bot, "pll_mmd23")
    x_left = place_by_ll(mmd, mmd_bb0, x_left + CUSTOM_GAP, custom_bot, "pll_mmd23")
    place_by_ll(rip, rip_bb0, x_left + CUSTOM_GAP, custom_bot, "pll_bandcal_rip")
    custom_y = custom_bot

    # ---- P2.7.8i dig↔PLL parent routing (outside dig only) ----
    pll_faces = pll_face_pins(ly, pll)
    route_labels = []
    supply_labels = []
    if dig_pins and pll_faces:
        route_labels = route_dig_pll(
            top, ly, dig_bb, dig_pins, dig_ox, dig_oy, pll_faces,
            pll_origin, pll_bb, south_y_up, south_y_dn, south_y_div)
        for net, x, y, metal in route_labels:
            label_pin(top, ly, net, x, y, metal)
        supply_labels = label_dig_supplies(
            top, ly, dig_bb, dig_pins, dig_ox, dig_oy)

    # Island north-face escapes (M4) then parent straps to those pins only.
    isl_cell = ly.cell(island)
    if os.environ.get("SKIP_ESCAPES", "").strip() in ("1", "yes", "true"):
        island_faces = {}
        print("SKIP_ESCAPES=1 — no island face escapes", flush=True)
    else:
        island_faces = add_island_north_escapes(
            isl_cell, ly,
            [isl_bb0.left, isl_bb0.bottom, isl_bb0.right, isl_bb0.top])
    print(f"island_face_escapes={island_faces}", flush=True)
    # Absolute PLL face pins for island↔pll straps.
    pll_faces_abs = {
        n: (pll_origin[0] + xy[0], pll_origin[1] + xy[1])
        for n, xy in pll_faces.items()
    }
    strap_labels = route_true_straps(
        top, ly, dig_bb, island,
        [isl_bb0.left, isl_bb0.bottom, isl_bb0.right, isl_bb0.top],
        island_faces, pll_origin, pll_faces_abs, pll_bb,
        groups=strap_groups)
    mmd_labels = label_mmd_instance_paths(top, ly)
    route_labels = list(route_labels) + list(strap_labels) + list(mmd_labels)
    n_strip = strip_nw_texts(ly)
    print(f"stripped TEXT-63 NW/SUB labels: {n_strip}; "
          f"straps={len(strap_labels)}", flush=True)

    if dig_pins and pll_faces:
        # Gate: no parent M2/M3/Via2 may enter dig or island interior.
        dig_inner = pya.DBox(
            dig_bb[0] + 0.01, dig_bb[1] + 0.01,
            dig_bb[2] - 0.01, dig_bb[3] - 0.01)
        isl_inner = pya.DBox(
            isl_bb0.left + 0.01, isl_bb0.bottom + 0.01,
            isl_bb0.right - 0.01, isl_bb0.top - 0.01)
        # Gate: parent metal inside PLL only as short east/west pin stubs
        # (≤ 150 µm from east face, or ≤ 40 µm from west face).
        pll_inner = pya.DBox(
            pll_bb[0] + 0.01, pll_bb[1] + 0.01,
            pll_bb[2] - 0.01, pll_bb[3] - 0.01)
        for L, name in ((10, "M2"), (30, "M3"), (29, "Via2")):
            for sh in top.shapes(ly.layer(L, 0)).each():
                if not sh.is_box():
                    continue
                if sh.dbox.overlaps(dig_inner):
                    raise SystemExit(
                        f"parent {name} enters dig footprint: {sh.dbox}")
                if sh.dbox.overlaps(isl_inner):
                    raise SystemExit(
                        f"parent {name} enters island footprint: {sh.dbox}")
                if sh.dbox.overlaps(pll_inner):
                    b = sh.dbox
                    near_east = b.left >= pll_bb[2] - 150.0
                    near_west = b.right <= pll_bb[0] + 40.0
                    near_north = b.bottom >= pll_bb[3] - 40.0
                    if not (near_east or near_west or near_north):
                        raise SystemExit(
                            f"parent {name} deep in PLL: {b}")

    # Promote remaining external pins from PLL / island / dig / customs.
    # Dig VPWR/VGND → VR_DIG / gnd_dig via label_dig_supplies (not island
    # vdd/gnd) [decisions 2026-12-12 dig landing and supply].
    # Promote island/PLL/customs only. Dig pin texts stay inside pll_dig_slow
    # (promoting them onto parent metals next to dig was joining dig nets to
    # analog gnd/vdd in flat extract) [P2.7.8i].
    keep = set(pll_faces) | {
        "tp", "tn", "vdd", "gnd", "lock", "mc",
        "div_clk", "f2", "rst_n", "porb", "ref0", "vtune",
        "hold", "up", "dn", "div0", "VR_DIG", "gnd_dig",
        "gate", "clr", "f1", "div8", "q0", "q1", "q2",
        "nbias", "vref",
    }
    # Customs / island extras already in pll_faces or listed above.
    promoted = promote_child_pins(top, ly, keep)

    bb = top.bbox().to_dtype(ly.dbu)
    area = bb.width() * bb.height() * 1e-6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as zfh:
        shutil.copyfileobj(fh, zfh)

    # Leaf-sum die row (same accounting as p27-floorplan §8).
    vco_a = 0.4624
    lo_a = 1.47976
    vr_a = 0.1778
    pll_a = 0.5303
    dig_core_a = round(dig_w * dig_h * 1e-6, 5)
    dig_a = dig_core_a + 0.14971
    other = 0.90 + 0.65 + 0.340 + 0.55  # RX TX phase1l pads
    leaf_sum = vco_a + lo_a + vr_a + pll_a + dig_a + other
    with_route = leaf_sum * 1.15
    die_26 = 2.6 * 2.6
    margin = 100.0 * (1.0 - with_route / die_26)
    cluster = area
    island_area = float(geom.get("parent_area_mm2", 3.7547))

    summary = {
        "cell": CELL,
        "bbox_um": [bb.left, bb.bottom, bb.right, bb.top],
        "area_mm2": round(area, 4),
        "pll_origin_um": list(pll_origin),
        "island_bbox_um": [isl_bb0.left, isl_bb0.bottom, isl_bb0.right,
                           isl_bb0.top],
        "south_y_um": [south_y_up, south_y_dn, south_y_div],
        "pll_bbox_um": list(pll_bb),
        "cp_bbox_um": list(cp_bb),
        "l2_bbox_um": list(l2_bb),
        "d_cp_l2_um": round(d_cp_l2, 2),
        "d_cp_l2_gate_um": 250.0,
        "d_cp_l2_pass": d_cp_l2 >= 250.0 - 1e-6,
        "dig_slow_bbox_um": list(dig_bb),
        "dig_slow_note": dig_note,
        "custom_places": places,
        "island_area_mm2": island_area,
        "parent_routes": [list(r) for r in route_labels],
        "dig_supply_labels": [list(r) for r in supply_labels],
        "pins_promoted": len(promoted),
        "pll_face_pins": sorted(pll_faces),
        "die_tally": {
            "synth_top_cluster_mm2": round(cluster, 4),
            "other_mm2": other,
            "sum_mm2": round(leaf_sum, 4),
            "with_15pct_route_mm2": round(with_route, 4),
            "vs_2p6_margin_pct": round(margin, 1),
        },
    }
    open(os.path.join(OUT, "synth_top_place.json"), "w").write(
        json.dumps(summary, indent=2) + "\n")

    ok = "PASS" if d_cp_l2 >= 250 else "FAIL"
    route_nets = ", ".join(sorted({r[0] for r in route_labels})) or "(none)"
    open(os.path.join(OUT, "summary_build_synth_top.txt"), "w").write(
        "# P2.7.8c synth_top placement + dig↔PLL routes [GDS/TOOL/HAND]\n\n"
        f"Cell `{CELL}` bbox ({bb.left:.2f},{bb.bottom:.2f})–"
        f"({bb.right:.2f},{bb.top:.2f}) **{area:.4f} mm²** [GDS].\n\n"
        "## Origins\n\n"
        "| block | origin / note |\n|---|---|\n"
        "| synth_island | (0, 0) nested |\n"
        f"| pll_analog_top | **{pll_origin}** "
        f"(north of island top {isl_bb0.top:.2f}) |\n"
        f"| pll_dig_slow | ({dig_ox:.3f}, {dig_oy:.3f}) "
        f"{dig_w:.2f}×{dig_h:.2f} µm — {dig_note} |\n"
        f"| custom TSPC | y={custom_y:.3f} east of dig |\n\n"
        "## CP → L2n0 keep-out\n\n"
        f"| gap | **{d_cp_l2:.2f} µm** Euclidean | gate ≥ 250 | {ok} |\n\n"
        "## Dig ↔ PLL parent routing\n\n"
        f"Nets routed: **{route_nets}** "
        f"(south y up/dn/div={south_y_up:.1f}/{south_y_dn:.1f}/{south_y_div:.1f}). "
        f"Pin texts promoted: {len(promoted)} "
        f"(+ {len(route_labels)} route labels).\n\n"
        "## Die tally (leaf-sum §8)\n\n"
        "| row | mm² |\n|---|---:|\n"
        f"| VCO island | {vco_a:.4f} |\n"
        f"| lo_uhf+lo_vhf | {lo_a:.5f} |\n"
        f"| VR_LO | {vr_a:.4f} |\n"
        f"| pll_analog_top | {pll_a:.4f} |\n"
        f"| AFE dig (slow+custom) | {dig_a:.5f} |\n"
        f"| RX+TX+phase1l+pads | {other:.4f} |\n"
        f"| sum | {leaf_sum:.5f} |\n"
        f"| +15 % routing | {with_route:.4f} |\n"
        f"| margin vs 2.6×2.6 | **{margin:.1f} %** |\n\n"
        f"Placed `synth_top` bbox (whitespace incl.) {cluster:.4f} mm² — "
        f"not used for the die row.\n"
    )
    print(open(os.path.join(OUT, "summary_build_synth_top.txt")).read())
    print(f"wrote {gds}.gz d_cp_l2={d_cp_l2:.2f} {ok} "
          f"routes={route_nets} promoted={len(promoted)}", flush=True)
    return 0 if d_cp_l2 >= 250 else 1


if __name__ == "__main__":
    raise SystemExit(main())
