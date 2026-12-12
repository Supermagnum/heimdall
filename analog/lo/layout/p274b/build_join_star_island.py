#!/usr/bin/env python3
"""P2.7.8d — join lo_div_supply_star TM2 spines into synth_island [GDS].

synth_island already places vco_top + lo_vhf_top + lo_uhf_top + vr_lo and
the tank feed. Domain rails (vbuf/vdv/vcv/vdg/vdd on the LO leaves) are
still open top ports. This script draws the proven star TopMetal2 spines
at the island pin coordinates so those domains meet at vr_lo.vout, and
drops the domain pin texts (same method as build_lo_div_supply_star).

VHF phase M2 GAP stubs are also drawn (leaf method: parent M2 only).

    python3 build_join_star_island.py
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
sys.path[:0] = [
    HERE,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401
from assembly_guard import ParentChildGuard  # noqa: E402

DBU = 0.001
CELL = "synth_island"
DOMAINS = ("vbuf", "vdv", "vcv", "vdg", "vdd")
VHF_PHASES = (
    "x_r1", "x_r2", "x_r3", "x_r4",
    "x_r1b", "x_r2b", "x_r3b", "x_r4b",
)
# Parent stub labels must match sch / child pin names (x_r*), not the
# old star-hierarchy v_x_r* aliases — those produced extract pipes
# v_x_r*|x_r* on the same M2 stub [P2.7.8f / TOOL].
VHF_FACE = {
    "x_r1": "x_r1", "x_r2": "x_r2", "x_r3": "x_r3", "x_r4": "x_r4",
    "x_r1b": "x_r1b", "x_r2b": "x_r2b", "x_r3b": "x_r3b",
    "x_r4b": "x_r4b",
}
TM_W = 10.0
TM_PITCH = 14.0
GAP = 2.0
NECK = 2.0
HW_M2 = 0.20
RSTM2_125 = 0.011 * 1.35


def um(x):
    return int(round(float(x) / DBU))


def load_island(ly):
    path = os.path.join(OUT, f"{CELL}.gds.gz")
    src = pya.Layout()
    with tempfile.NamedTemporaryFile(suffix=".gds", delete=False) as t:
        with gzip.open(path, "rb") as f:
            t.write(f.read())
        tmp = t.name
    src.read(tmp)
    os.unlink(tmp)
    src_top = None
    for c in src.each_cell():
        if c.name == CELL:
            src_top = c
            break
    if src_top is None:
        src_top = src.top_cell()
    cid = ly.add_cell(CELL)
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = CELL
    return cid


def collect_texts(ly, cell):
    """Return {name: (x,y)} from pin text layers on the top cell only."""
    out = {}
    for lid in ((8, 25), (10, 25), (30, 25), (126, 25), (134, 25)):
        lyr = ly.layer(*lid)
        for s in cell.shapes(lyr).each():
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


def delete_domain_texts(ly, cell):
    """Remove LO domain labels so extract sees one net at vout [star method].

    Only lo_vhf_top / lo_uhf_top lose domain texts. vco_top.vdd and
    vr_lo.vout stay — VCO keeps the chip vdd rail.
    """
    n = 0
    strip_cells = {"lo_vhf_top", "lo_uhf_top"}
    # Top-level promoted texts for domains (from prior pin promote).
    for lid in ((8, 25), (10, 25), (30, 25), (50, 25), (126, 25), (134, 25)):
        lyr = ly.layer(*lid)
        for s in list(cell.shapes(lyr).each()):
            if not s.is_text():
                continue
            raw = s.text
            name = raw[0] if isinstance(raw, tuple) else str(raw)
            m = re.match(r"\('([^']+)'", name)
            if m:
                name = m.group(1)
            if name in DOMAINS:
                s.delete()
                n += 1
    for inst in cell.each_inst():
        if inst.cell.name not in strip_cells:
            continue
        c = inst.cell
        for lid in ((8, 25), (10, 25), (30, 25), (50, 25)):
            lyr = ly.layer(*lid)
            for s in list(c.shapes(lyr).each()):
                if not s.is_text():
                    continue
                raw = s.text
                name = raw[0] if isinstance(raw, tuple) else str(raw)
                m = re.match(r"\('([^']+)'", name)
                if m:
                    name = m.group(1)
                if name in DOMAINS:
                    s.delete()
                    n += 1
    return n


def child_pin_world(ly, top, child_name, pin):
    """World coords of a pin text inside a named child instance.

    Walks all text layers on the child cell (domains sit on 8/25).
    """
    for inst in top.each_inst():
        if inst.cell.name != child_name:
            continue
        tr = inst.dtrans  # DTrans in µm
        for li in ly.layer_indexes():
            info = ly.get_info(li)
            if info.datatype != 25:
                continue
            for s in inst.cell.shapes(li).each():
                if not s.is_text():
                    continue
                raw = s.text
                name = raw[0] if isinstance(raw, tuple) else str(raw)
                m = re.match(r"\('([^']+)'", name)
                if m:
                    name = m.group(1)
                if name != pin:
                    continue
                loc = s.text_dtrans.disp
                p = tr * pya.DPoint(loc.x, loc.y)
                return (p.x, p.y)
    return None



def build():
    os.makedirs(OUT, exist_ok=True)
    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    cid = load_island(ly)
    top = ly.cell(cid)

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
    vs_m2_m3 = pcell("via_stack", {
        "b_layer": "Metal2", "t_layer": "Metal3",
        "vn_columns": 1, "vn_rows": 1})

    m2 = ly.layer(10, 0)
    m2pin = ly.layer(10, 2)
    m2txt = ly.layer(10, 25)
    m3 = ly.layer(30, 0)
    m4 = ly.layer(50, 0)
    tm2 = ly.layer(134, 0)

    hw = 0.5 * TM_W
    hn = 0.5 * NECK
    guard = ParentChildGuard(face_allow=35.0)

    # Child bboxes for apron geometry.
    kids = {}
    for inst in top.each_inst():
        name = inst.cell.name
        if name in ("vco_top", "lo_vhf_top", "lo_uhf_top", "vr_lo"):
            bb = inst.bbox().to_dtype(ly.dbu)
            kids[name] = bb
            guard.add_child(name, bb)

    for need in ("vco_top", "lo_vhf_top", "lo_uhf_top", "vr_lo"):
        if need not in kids:
            raise SystemExit(f"island missing child {need}")

    # Pin coords: prefer child-local (before domain strip); fall back to top.
    def pin_xy(child, name):
        p = child_pin_world(ly, top, child, name)
        if p is None:
            raise SystemExit(f"missing pin {child}.{name}")
        return p

    vout = pin_xy("vr_lo", "vout")
    uhf_dom = {n: pin_xy("lo_uhf_top", n) for n in DOMAINS}
    vhf_dom = {n: pin_xy("lo_vhf_top", n) for n in DOMAINS}
    vhf_phase = {n: pin_xy("lo_vhf_top", n) for n in VHF_PHASES}

    print(f"  hub vout=({vout[0]:.2f},{vout[1]:.2f})", flush=True)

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

    # Hub pad
    via(vs_tm2_m2, vout[0], vout[1], "hub_vs")
    box(tm2, vout[0] - hw, vout[1] - hw, vout[0] + hw, vout[1] + hw,
        "hub_pad", "TM2")

    vco_bb = kids["vco_top"]
    vr_bb = kids["vr_lo"]
    uhf_bb = kids["lo_uhf_top"]
    vhf_bb = kids["lo_vhf_top"]
    x_west0 = min(vr_bb.left, vco_bb.left) - 25.0
    x_east0 = vhf_bb.right + 25.0
    y_north0 = vhf_bb.top + 25.0

    routes = []
    for i, net in enumerate(DOMAINS):
        x_col = x_west0 - i * TM_PITCH
        y_hub = vout[1]
        tm2_h(vout[0], y_hub, x_col, f"{net}_to_west")
        box(tm2, x_col - hw, y_hub - hw, x_col + hw, y_hub + hw,
            f"{net}_west_j", "TM2")

        pin = uhf_dom[net]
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
        routes.append({"net": net, "band": "uhf", "L_um": round(L_u, 2)})
        print(f"  route {net}/uhf L={L_u:.1f} µm", flush=True)

        pin = vhf_dom[net]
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
        routes.append({"net": net, "band": "vhf", "L_um": round(L_v, 2)})
        print(f"  route {net}/vhf L={L_v:.1f} µm", flush=True)

    # VHF phase M2 stubs (west face after R180).
    wrap = []
    for name in VHF_PHASES:
        px, py = vhf_phase[name]
        x_o = px - GAP
        box(m2, min(px, x_o) - HW_M2, py - HW_M2,
            max(px, x_o) + HW_M2, py + HW_M2, f"{name}_m2", "M2")
        box(m2, x_o - 0.25, py - 0.25, x_o + 0.25, py + 0.25,
            f"{name}_m2p", "M2")
        pname = VHF_FACE[name]
        top.shapes(m2txt).insert(pya.DText(pname, pya.DTrans(x_o, py)))
        top.shapes(m2pin).insert(
            pya.DBox(x_o - 0.2, py - 0.2, x_o + 0.2, py + 0.2))
        wrap.append({"name": name, "parent": pname, "L_um": GAP})
        print(f"  stub {name} M2 L={GAP:.1f} µm pin=({x_o:.1f},{py:.1f})",
              flush=True)

    # Tie VHF↔UHF en_lodiv and nbias (sch shares one net each). Child
    # west-face stubs stop short of each other (~26 µm). Corridor must
    # sit west of the LO *cell* left edges (aprons land there); pin_x-8
    # still crossed the M2 apron H and shorted en|nb via the apron
    # [P2.7.8f / GDS].
    def m2_seg(x0, y0, x1, y1, tag):
        hw = HW_M2
        if abs(x1 - x0) >= abs(y1 - y0):
            box(m2, min(x0, x1) - hw, y0 - hw, max(x0, x1) + hw, y0 + hw,
                tag, "M2")
        else:
            box(m2, x0 - hw, min(y0, y1) - hw, x0 + hw, max(y0, y1) + hw,
                tag, "M2")

    uhf_en = pin_xy("lo_uhf_top", "en_lodiv")
    vhf_en = pin_xy("lo_vhf_top", "en_lodiv")
    uhf_nb = pin_xy("lo_uhf_top", "nbias")
    vhf_nb = pin_xy("lo_vhf_top", "nbias")
    lo_left = min(
        inst.dbbox().left
        for inst in top.each_inst()
        if inst.cell.name in ("lo_uhf_top", "lo_vhf_top")
    )
    x_en_west = lo_left - 4.0
    x_nb_west = x_en_west - 2.0
    x_bridge_e = x_en_west + 1.50
    y_nb_jog = uhf_en[1] + 1.20
    # en: west, north, east onto VHF stub (M2)
    m2_seg(uhf_en[0], uhf_en[1], x_en_west, uhf_en[1], "en_lodiv_w")
    m2_seg(x_en_west, uhf_en[1], x_en_west, vhf_en[1], "en_lodiv_n")
    m2_seg(x_en_west, vhf_en[1], vhf_en[0], vhf_en[1], "en_lodiv_e")
    # nbias: jog above UHF en stub, M2 to bridge_e, M3 over en spine
    # (UHF/VHF pin order swaps → nets cross) [P2.7.8f / GDS].
    def m3_seg(x0, y0, x1, y1, tag):
        hw = HW_M2
        if abs(x1 - x0) >= abs(y1 - y0):
            box(m3, min(x0, x1) - hw, y0 - hw, max(x0, x1) + hw, y0 + hw,
                tag, "M3")
        else:
            box(m3, x0 - hw, min(y0, y1) - hw, x0 + hw, max(y0, y1) + hw,
                tag, "M3")

    def via23(x, y, tag):
        tr = pya.Trans(pya.Trans.R0, um(x), um(y))
        top.insert(pya.CellInstArray(vs_m2_m3, tr))
        bb = ly.cell(vs_m2_m3).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_parent_inst(tag, bb, allow_face=True)
        box(m2, x - HW_M2, y - HW_M2, x + HW_M2, y + HW_M2,
            f"{tag}_m2p", "M2")
        box(m3, x - HW_M2, y - HW_M2, x + HW_M2, y + HW_M2,
            f"{tag}_m3p", "M3")

    m2_seg(uhf_nb[0], uhf_nb[1], uhf_nb[0], y_nb_jog, "nbias_jog")
    m2_seg(uhf_nb[0], y_nb_jog, x_bridge_e, y_nb_jog, "nbias_w")
    via23(x_bridge_e, y_nb_jog, "nbias_v23e")
    m3_seg(x_bridge_e, y_nb_jog, x_nb_west, y_nb_jog, "nbias_m3")
    via23(x_nb_west, y_nb_jog, "nbias_v23w")
    m2_seg(x_nb_west, y_nb_jog, x_nb_west, vhf_nb[1], "nbias_n")
    m2_seg(x_nb_west, vhf_nb[1], vhf_nb[0], vhf_nb[1], "nbias_e")
    print(
        f"  tie en_lodiv UHF({uhf_en[0]:.2f},{uhf_en[1]:.2f})->"
        f"VHF({vhf_en[0]:.2f},{vhf_en[1]:.2f}) via x={x_en_west:.2f} "
        f"(lo_left={lo_left:.2f})",
        flush=True)
    print(
        f"  tie nbias UHF({uhf_nb[0]:.2f},{uhf_nb[1]:.2f})->"
        f"VHF({vhf_nb[0]:.2f},{vhf_nb[1]:.2f}) via x={x_nb_west:.2f} "
        f"jog_y={y_nb_jog:.2f} M3 {x_bridge_e:.2f}->{x_nb_west:.2f}",
        flush=True)

    n_del = delete_domain_texts(ly, top)
    print(f"  deleted domain texts: {n_del}", flush=True)

    guard.check_top_shapes(
        top, [(tm2, "TM2"), (m2, "M2"), (m3, "M3"), (m4, "M4")])
    print(f"GUARD PASS children={len(guard.children)}", flush=True)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)

    summary = (
        f"# P2.7.8d join lo_div_supply_star into synth_island [GDS]\n\n"
        f"bbox ({bb.left:.2f},{bb.bottom:.2f})-"
        f"({bb.right:.2f},{bb.top:.2f}) area {area:.4f} mm²\n"
        f"hub vout=({vout[0]:.3f},{vout[1]:.3f})\n"
        f"domain routes={len(routes)}; VHF stubs={len(wrap)}; "
        f"domain texts deleted={n_del}\n"
        f"Domains vbuf/vdv/vcv/vdg/vdd shorted to vout on TM2.\n"
    )
    open(os.path.join(OUT, "summary_join_star_island.txt"), "w").write(summary)
    json.dump({
        "hub": [round(vout[0], 3), round(vout[1], 3)],
        "routes": routes, "vhf_stubs": wrap, "area": area,
        "bbox": [bb.left, bb.bottom, bb.right, bb.top],
    }, open(os.path.join(OUT, "routes_join_star_island.json"), "w"), indent=2)
    print(summary, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
