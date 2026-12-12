#!/usr/bin/env python3
"""P2.7.6e — star divider domains at the tank-feed LO origins [HAND].

Places vr_lo + lo_uhf_top + lo_vhf_top (VHF R180) at the P2.7.6b chip
origins. TopMetal2 private spines from the vout hub to each band apron:
UHF still west, VHF east after R180. VHF 8-phase pins stay on the west
face (mixer-edge next to the divider); parent metal is a short M2 GAP
stub (no parent M1; leaf already has Via12 at the face). Domains meet
only at the hub. gnd is not starred from vout.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
VR_OUT = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo", "out"))
GEOM = os.path.join(REPO, "sim", "em", "lo_routes", "out", "tank_feed_geom.json")
sys.path[:0] = [
    HERE,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401
import pin_face as PF  # noqa: E402
from assembly_guard import ParentChildGuard  # noqa: E402

DBU = 0.001
CELL = "lo_div_supply_star"
DOMAINS = ("vbuf", "vdv", "vcv", "vdg", "vdd")
VHF_PHASES = (
    "x_r1", "x_r2", "x_r3", "x_r4",
    "x_r1b", "x_r2b", "x_r3b", "x_r4b",
)
# Face pins renamed on the parent (u_* / v_*); domains are internal (= vout).
UHF_FACE = {
    "tp": "u_tp", "tn": "u_tn", "nbias": "u_nbias", "en_lodiv": "u_en_lodiv",
    "x_p0": "u_x_p0", "x_p1": "u_x_p1", "x_p2": "u_x_p2", "x_p3": "u_x_p3",
}
VHF_FACE = {
    "tp": "v_tp", "tn": "v_tn", "nbias": "v_nbias", "en_lodiv": "v_en_lodiv",
    "vref": "v_vref",
    "x_r1": "v_x_r1", "x_r2": "v_x_r2", "x_r3": "v_x_r3", "x_r4": "v_x_r4",
    "x_r1b": "v_x_r1b", "x_r2b": "v_x_r2b", "x_r3b": "v_x_r3b",
    "x_r4b": "v_x_r4b",
}
# P2.7.6b tank-feed defaults if geom JSON is missing [GDS].
ORIG = {
    "uhf": (938.215, 1128.186),
    "vhf": (1568.410, 1571.120),
    "vrlo": (200.0, 713.1),
}
ROT = {"uhf": 0, "vhf": 180, "vrlo": 0}
VCO_BB = (200.0, 1100.0, 828.68, 1835.46)
VR_GAP = 20.0
TM_W = 10.0  # TopMetal2 width µm [HAND]
TM_PITCH = 14.0  # center-center ≥ W + 4 µm
GAP = 2.0  # parent M2 gap stub; no parent M1 [leaf method]
# RSTM2 typ 11 mΩ/sq [DS]; ×1.35 @125 °C [HAND prior]
RSTM2_125 = 0.011 * 1.35
# Parent M2 stub width (PDK M2 min 0.20; same 0.40 as prior wrap)
MW = 0.40
HW = 0.5 * MW
# HAND C' (M2 over substrate). PEX-RC is the sign-off number.
C_PRIME_F_PER_UM = 0.15e-15


def um(x):
    return int(round(float(x) / DBU))


def rot_xy(x, y, rot):
    if rot == 0:
        return x, y
    if rot == 180:
        return -x, -y
    raise ValueError(rot)


def load_geom():
    if not os.path.isfile(GEOM):
        return
    g = json.load(open(GEOM))
    ORIG["uhf"] = tuple(g["uhf_origin_um"])
    ORIG["vhf"] = tuple(g["vhf_origin_um"])
    ROT["uhf"] = int(g.get("uhf_rot", 0))
    ROT["vhf"] = int(g.get("vhf_rot", 180))
    bb = g.get("vco_bbox_um")
    if bb and len(bb) == 4:
        global VCO_BB
        VCO_BB = tuple(bb)


def load_cell(ly, path, cell_name):
    if not os.path.isfile(path) and os.path.isfile(path + ".gz"):
        with gzip.open(path + ".gz", "rb") as z, open(path, "wb") as f:
            shutil.copyfileobj(z, f)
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


def parse_pins(ly, cid):
    """M1 (8/25) and Metal2 (10/25) pin texts."""
    out = {}
    for lid in ((8, 25), (10, 25)):
        lyr = ly.layer(*lid)
        for s in ly.cell(cid).shapes(lyr).each():
            if not s.is_text():
                continue
            raw = s.text
            name = raw[0] if isinstance(raw, tuple) else str(raw)
            m = re.match(r"\('([^']+)'", name)
            if m:
                name = m.group(1)
            if name not in out:
                out[name] = (s.text_dtrans.disp.x, s.text_dtrans.disp.y)
    return out


def boxes_overlap(a, b):
    return not (a.right <= b.left or b.right <= a.left
                or a.top <= b.bottom or b.top <= a.bottom)


def manh(pts):
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        total += abs(b[0] - a[0]) + abs(b[1] - a[1])
    return total


def build():
    os.makedirs(OUT, exist_ok=True)
    load_geom()
    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    top = ly.create_cell(CELL)
    # Apron pins sit ~20–30 µm inside the top bbox; allow that inset
    # for supply M1/M4 gap stubs [HAND].
    guard = ParentChildGuard(face_allow=35.0)
    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    lib_ly = lib.layout()

    def pcell(name, params):
        return ly.add_pcell_variant(
            lib, lib_ly.pcell_declaration(name).id(), params)

    vs_tm2_m2 = pcell("via_stack", {
        "b_layer": "Metal2", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})
    vs_tm2_m4 = pcell("via_stack", {
        "b_layer": "Metal4", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})
    vs12 = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "Metal2",
        "vn_columns": 1, "vn_rows": 1})
    vs23 = pcell("via_stack", {
        "b_layer": "Metal2", "t_layer": "Metal3",
        "vn_columns": 1, "vn_rows": 1})

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m2pin = ly.layer(10, 2)
    m2txt = ly.layer(10, 25)
    m3 = ly.layer(30, 0)
    m4 = ly.layer(50, 0)
    tm2 = ly.layer(134, 0)

    hw = 0.5 * TM_W
    NECK = 2.0  # TM2.a min width [DS]
    hn = 0.5 * NECK
    ROT_T = {0: pya.Trans.R0, 180: pya.Trans.R180}

    def box(layer, x0, y0, x1, y1, tag, layer_name=""):
        b = pya.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        guard.add_parent_box(tag, b, allow_face=True, layer=layer_name)
        top.shapes(layer).insert(b)

    def via(vs, x, y, tag):
        tr = pya.Trans(pya.Trans.R0, um(x), um(y))
        top.insert(pya.CellInstArray(vs, tr))
        bb = ly.cell(vs).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_parent_inst(tag, bb, allow_face=True)

    def tm2_h(x0, y, x1, tag, w=None):
        h = hw if w is None else 0.5 * w
        box(tm2, min(x0, x1) - h, y - h, max(x0, x1) + h, y + h,
            tag, "TM2")

    def tm2_v(x, y0, y1, tag, w=None):
        h = hw if w is None else 0.5 * w
        box(tm2, x - h, min(y0, y1) - h, x + h, max(y0, y1) + h,
            tag, "TM2")

    def m2_h(x0, y, x1, tag):
        box(m2, min(x0, x1) - HW, y - HW, max(x0, x1) + HW, y + HW,
            tag, "M2")

    def m3_v(x, y0, y1, tag):
        box(m3, x - HW, min(y0, y1) - HW, x + HW, max(y0, y1) + HW,
            tag, "M3")

    # --- place children ---
    uhf_cid = load_cell(ly, os.path.join(OUT, "lo_uhf_top.gds"), "lo_uhf_top")
    vhf_cid = load_cell(ly, os.path.join(OUT, "lo_vhf_top.gds"), "lo_vhf_top")
    vr_cid = load_cell(ly, os.path.join(VR_OUT, "vr_lo.gds"), "vr_lo")

    vr_bb0 = ly.cell(vr_cid).bbox().to_dtype(ly.dbu)
    ORIG["vrlo"] = (VCO_BB[0], VCO_BB[1] - VR_GAP - vr_bb0.top)

    placed = {}
    for tag, cid in (("uhf", uhf_cid), ("vhf", vhf_cid), ("vrlo", vr_cid)):
        ox, oy = ORIG[tag]
        rot = ROT[tag]
        tr = pya.Trans(ROT_T[rot], um(ox), um(oy))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        pins0 = parse_pins(ly, cid)
        pins = {}
        for n, (x, y) in pins0.items():
            rx, ry = rot_xy(x, y, rot)
            pins[n] = (ox + rx, oy + ry)
        guard.add_child(tag, bb)
        placed[tag] = {"bb": bb, "pins": pins, "origin": (ox, oy),
                       "rot": rot, "cid": cid}
        print(f"  place {tag} origin=({ox:.3f},{oy:.3f}) rot={rot} "
              f"bb=({bb.left:.1f},{bb.bottom:.1f};"
              f"{bb.right:.1f},{bb.top:.1f})", flush=True)

    vout = placed["vrlo"]["pins"]["vout"]
    print(f"  hub vout=({vout[0]:.2f},{vout[1]:.2f})", flush=True)

    tags = ("uhf", "vhf", "vrlo")
    for i, ti in enumerate(tags):
        for tj in tags[i + 1:]:
            a, b = placed[ti]["bb"], placed[tj]["bb"]
            if boxes_overlap(a, b):
                raise RuntimeError(
                    f"child bbox overlap {ti}/{tj}: {a} vs {b}")

    vr_bb = placed["vrlo"]["bb"]
    vco_box = pya.DBox(*VCO_BB)
    if boxes_overlap(vr_bb, vco_box):
        raise RuntimeError(
            f"vr_lo overlaps VCO keep-out {vr_bb} vs {vco_box}")
    print(f"  vr_lo clear of VCO bbox {tuple(round(x, 2) for x in VCO_BB)}",
          flush=True)

    # Strip domain + face pin texts on tops; parent places u_*/v_* names.
    # Keep child gnd labels (same net as VR_LO gnd). VR_LO face pins stay.
    face_maps = {"uhf": UHF_FACE, "vhf": VHF_FACE}
    parent_pins = []  # (name, x, y)
    vhf_phase_child = {}
    for tag, cid in (("uhf", uhf_cid), ("vhf", vhf_cid)):
        ox, oy = placed[tag]["origin"]
        rot = placed[tag]["rot"]
        fmap = face_maps[tag]
        for lid in ((8, 25), (10, 25)):
            lyr = ly.layer(*lid)
            for s in list(ly.cell(cid).shapes(lyr).each()):
                if not s.is_text():
                    continue
                raw = s.text
                name = raw[0] if isinstance(raw, tuple) else str(raw)
                m = re.match(r"\('([^']+)'", name)
                if m:
                    name = m.group(1)
                if name in DOMAINS:
                    s.delete()
                    continue
                if name in fmap:
                    rx, ry = rot_xy(s.text_dtrans.disp.x,
                                    s.text_dtrans.disp.y, rot)
                    x, y = ox + rx, oy + ry
                    if tag == "vhf" and name in VHF_PHASES:
                        vhf_phase_child[name] = (x, y)
                    else:
                        parent_pins.append((fmap[name], x, y))
                    s.delete()

    # Hub pad on TM2 at vout; via from VR_LO M2 pin
    via(vs_tm2_m2, vout[0], vout[1], "hub_vs")
    box(tm2, vout[0] - hw, vout[1] - hw, vout[0] + hw, vout[1] + hw,
        "hub_pad", "TM2")

    routes = []
    # West of VCO / vr_lo so north-going spines miss the tank keep-out.
    x_west0 = min(placed["vrlo"]["bb"].left, VCO_BB[0]) - 25.0
    x_east0 = placed["vhf"]["bb"].right + 25.0
    y_north0 = placed["vhf"]["bb"].top + 25.0
    uhf_bb = placed["uhf"]["bb"]
    vhf_bb = placed["vhf"]["bb"]

    for i, net in enumerate(DOMAINS):
        x_col = x_west0 - i * TM_PITCH
        y_hub = vout[1]
        tm2_h(vout[0], y_hub, x_col, f"{net}_to_west")
        box(tm2, x_col - hw, y_hub - hw, x_col + hw, y_hub + hw,
            f"{net}_west_j", "TM2")

        # UHF: west apron, approach from the west (R0).
        pin = placed["uhf"]["pins"][net]
        x_gap = pin[0] - GAP
        y_pin = pin[1]
        x_neck = x_gap - 20.0
        tm2_v(x_col, y_hub, y_pin, f"{net}_uhf_v")
        box(tm2, x_col - hw, y_pin - hw, x_col + hw, y_pin + hw,
            f"{net}_uhf_j", "TM2")
        tm2_h(x_col, y_pin, x_neck, f"{net}_uhf_h")
        box(tm2, x_neck - hw, y_pin - hn, x_neck + hn, y_pin + hn,
            f"{net}_uhf_tap", "TM2")
        tm2_h(x_neck, y_pin, x_gap, f"{net}_uhf_neck", w=NECK)
        via(vs_tm2_m4, x_gap, y_pin, f"{net}_uhf_land")
        x_into = pin[0] + 0.30
        box(m4, x_gap - hn, y_pin - hn, x_into, y_pin + hn,
            f"{net}_uhf_m4", "M4")
        L_u = (abs(vout[0] - x_col) + abs(y_hub - y_pin)
               + abs(x_col - x_gap))
        routes.append({
            "net": net, "band": "uhf", "L_um": round(L_u, 2),
            "W_um": TM_W, "R_ohm_125": round(L_u / TM_W * RSTM2_125, 4),
            "pin": [round(pin[0], 3), round(pin[1], 3)],
            "x_col": round(x_col, 2), "side": "W",
        })
        print(f"  route {net}/uhf L={L_u:.1f} µm "
              f"R={L_u / TM_W * RSTM2_125:.3f} Ω", flush=True)

        # VHF: west apron is east after R180; approach from the east.
        pin = placed["vhf"]["pins"][net]
        y_n = y_north0 + i * TM_PITCH
        x_e = x_east0 + i * TM_PITCH
        x_gap = pin[0] + GAP
        y_pin = pin[1]
        x_neck = x_gap + 20.0
        tm2_v(x_col, y_hub, y_n, f"{net}_vhf_up")
        box(tm2, x_col - hw, y_n - hw, x_col + hw, y_n + hw,
            f"{net}_vhf_nj", "TM2")
        tm2_h(x_col, y_n, x_e, f"{net}_vhf_north")
        box(tm2, x_e - hw, y_n - hw, x_e + hw, y_n + hw,
            f"{net}_vhf_ej", "TM2")
        tm2_v(x_e, y_n, y_pin, f"{net}_vhf_down")
        box(tm2, x_e - hw, y_pin - hw, x_e + hw, y_pin + hw,
            f"{net}_vhf_pj", "TM2")
        tm2_h(x_e, y_pin, x_neck, f"{net}_vhf_h")
        box(tm2, x_neck - hn, y_pin - hn, x_neck + hw, y_pin + hn,
            f"{net}_vhf_tap", "TM2")
        tm2_h(x_neck, y_pin, x_gap, f"{net}_vhf_neck", w=NECK)
        via(vs_tm2_m4, x_gap, y_pin, f"{net}_vhf_land")
        x_into = pin[0] - 0.30
        box(m4, x_into, y_pin - hn, x_gap + hn, y_pin + hn,
            f"{net}_vhf_m4", "M4")
        L_v = (abs(vout[0] - x_col) + abs(y_hub - y_n)
               + abs(x_e - x_col) + abs(y_n - y_pin) + abs(x_e - x_gap))
        routes.append({
            "net": net, "band": "vhf", "L_um": round(L_v, 2),
            "W_um": TM_W, "R_ohm_125": round(L_v / TM_W * RSTM2_125, 4),
            "pin": [round(pin[0], 3), round(pin[1], 3)],
            "x_col": round(x_e, 2), "side": "E",
        })
        print(f"  route {net}/vhf L={L_v:.1f} µm "
              f"R={L_v / TM_W * RSTM2_125:.3f} Ω", flush=True)

    # VHF 8-phase: short west-face M2 stubs (mixer-edge next to the divider).
    # After R180 the leaf x_r* pins sit on the west with Via12 + M2 already
    # in the leaf. Parent metal is M2 only (no parent M1) [leaf method].
    # A 4 mm wrap to a south row is rejected (P2.7.6c / decisions 2026-12-12).
    if len(vhf_phase_child) != len(VHF_PHASES):
        raise RuntimeError(
            f"missing VHF phase pins {sorted(VHF_PHASES)} "
            f"got {sorted(vhf_phase_child)}")
    wrap = []
    wrap_pins = []
    for name in VHF_PHASES:
        px, py = vhf_phase_child[name]
        x_o = px - GAP
        pts = [(px, py), (x_o, py)]
        m2_h(px, py, x_o, f"{name}_m2")
        box(m2, x_o - 0.25, py - 0.25, x_o + 0.25, py + 0.25,
            f"{name}_m2p", "M2")
        pname = VHF_FACE[name]
        wrap_pins.append((pname, x_o, py))
        L = manh(pts)
        wrap.append({
            "name": name, "parent": pname, "L_um": round(L, 2),
            "layer": "M2",
            "child": [round(px, 3), round(py, 3)],
            "pin": [round(x_o, 3), round(py, 3)],
            "C_fF_hand": round(L * C_PRIME_F_PER_UM * 1e15, 2),
        })
        print(f"  stub {name} M2 L={L:.1f} µm pin=({x_o:.1f},{py:.1f})",
              flush=True)
    l_max = max(w["L_um"] for w in wrap)
    c_max = max(w["C_fF_hand"] for w in wrap)
    print(f"  VHF phase stub equal-L {l_max:.1f} µm M2, "
          f"HAND C ≈ {c_max:.1f} fF/phase", flush=True)

    for name, x, y in parent_pins:
        top.shapes(m1txt).insert(pya.DText(name, pya.DTrans(x, y)))
        top.shapes(m1pin).insert(
            pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))
    for name, x, y in wrap_pins:
        top.shapes(m2txt).insert(pya.DText(name, pya.DTrans(x, y)))
        top.shapes(m2pin).insert(
            pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))
    print(f"  parent face pins placed: {len(parent_pins) + len(wrap_pins)} "
          f"(M2 phases={len(wrap_pins)})", flush=True)

    guard.check_top_shapes(top, [(tm2, "TM2"), (m2, "M2"), (m3, "M3")])
    print(f"GUARD PASS children={len(guard.children)} "
          f"boxes={len(guard.parent_boxes)}", flush=True)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)
    print(f"{CELL} bbox {bb}; area {area:.5f} mm² [GDS]", flush=True)

    # Route-only GDS for Magic PEX of the eight VHF LO stubs (no leaf cells).
    rly = pya.Layout()
    rly.dbu = DBU
    rtop = rly.create_cell("vhf_lo_route")
    rm2 = rly.layer(10, 0)
    rm2pin = rly.layer(10, 2)
    rm2txt = rly.layer(10, 25)
    for w in wrap:
        px, py = w["child"]
        xo, yo = w["pin"]
        rtop.shapes(rm2).insert(pya.DBox(xo, py - HW, px, py + HW))
        rtop.shapes(rm2).insert(
            pya.DBox(xo - 0.25, py - 0.25, xo + 0.25, py + 0.25))
        rtop.shapes(rm2txt).insert(pya.DText(w["parent"], pya.DTrans(xo, yo)))
        rtop.shapes(rm2pin).insert(
            pya.DBox(xo - 0.2, yo - 0.2, xo + 0.2, yo + 0.2))
    rgds = os.path.join(OUT, "vhf_lo_route.gds")
    rly.write(rgds)
    print(f"wrote {rgds} stubs={len(wrap)}", flush=True)

    def merge_spice(texts):
        blocks = []
        seen = set()
        for text in texts:
            lines = text.splitlines()
            i = 0
            while i < len(lines):
                ln = lines[i]
                low = ln.lower().strip()
                if low.startswith(".subckt"):
                    name = low.split()[1].upper()
                    chunk = [ln]
                    i += 1
                    while i < len(lines):
                        chunk.append(lines[i])
                        if lines[i].lower().strip().startswith(".ends"):
                            i += 1
                            break
                        i += 1
                    if name not in seen:
                        seen.add(name)
                        blocks.append("\n".join(chunk))
                else:
                    i += 1
        return "\n\n".join(blocks) + "\n"

    uhf_sp = open(os.path.join(OUT, "lo_uhf_top.spice")).read()
    vhf_sp = open(os.path.join(OUT, "lo_vhf_top.spice")).read()
    vr_sp = open(os.path.join(VR_OUT, "vr_lo.spice")).read()
    ports = (
        "vin nref0 en_bp en_bpb gnd vout "
        "u_tp u_tn u_nbias u_en_lodiv "
        "u_x_p0 u_x_p1 u_x_p2 u_x_p3 "
        "v_tp v_tn v_nbias v_en_lodiv "
        "v_x_r1 v_x_r2 v_x_r3 v_x_r4 "
        "v_x_r1b v_x_r2b v_x_r3b v_x_r4b v_vref"
    )
    parent = (
        f"* {CELL} — domains starred at VR_LO vout [SCH]\n"
        f".subckt {CELL} {ports}\n"
        f"Xvrlo vin vout nref0 en_bp en_bpb gnd vr_lo\n"
        f"Xuhf u_tp u_tn u_nbias u_en_lodiv "
        f"u_x_p0 u_x_p1 u_x_p2 u_x_p3 "
        f"vout vout vout vout vout gnd lo_uhf_top\n"
        f"Xvhf v_tp v_tn v_nbias v_en_lodiv v_vref "
        f"v_x_r1 v_x_r2 v_x_r3 v_x_r4 "
        f"v_x_r1b v_x_r2b v_x_r3b v_x_r4b "
        f"vout vout vout vout vout gnd lo_vhf_top\n"
        f".ends\n"
    )
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(
        merge_spice([uhf_sp, vhf_sp, vr_sp, parent]))

    orig_out = {k: [round(v[0], 3), round(v[1], 3)] for k, v in ORIG.items()}
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"area={area:.5f}\nbb={bb}\n"
        f"origins={orig_out}\nrot={ROT}\nhub_vout={vout}\n"
        f"TM_W={TM_W}\nroutes={len(routes)}\n"
        f"vr_lo_origin={orig_out['vrlo']}\n"
        f"vhf_phase_wrap_L_um={l_max:.2f}\n"
        f"vhf_phase_wrap_C_fF_hand={c_max:.2f}\n"
    )
    json.dump({
        "routes": routes, "hub": [round(vout[0], 3), round(vout[1], 3)],
        "ORIG": orig_out, "ROT": ROT, "TM_W": TM_W,
        "RSTM2_125": RSTM2_125, "area": area,
        "VCO_BB": list(VCO_BB),
        "vr_lo_bbox": [vr_bb.left, vr_bb.bottom, vr_bb.right, vr_bb.top],
        "parent_bbox": [bb.left, bb.bottom, bb.right, bb.top],
        "vhf_phase_wrap": wrap,
    }, open(os.path.join(OUT, f"routes_{CELL}.json"), "w"), indent=2)
    return area, routes


def main():
    print(f"=== build {CELL} ===", flush=True)
    area, routes = build()
    print(f"DONE area={area:.5f} routes={len(routes)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
