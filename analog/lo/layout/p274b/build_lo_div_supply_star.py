#!/usr/bin/env python3
"""P2.7.4 — star divider domains from VR_LO.vout to both band tops [HAND].

Places vr_lo + lo_uhf_top + lo_vhf_top at chip-local origins; TopMetal2
private spines per domain from the vout hub to each top west-apron pin.
Domains meet only at the hub. gnd is not starred from vout.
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
VR_OUT = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo", "out"))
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
# Chip-local origins — VHF bbox extends ≈530 µm below its origin, so oy=555
# overlapped UHF (top ≈276). Separate by ≥20 µm [GDS/HAND].
ORIG = {
    "uhf": (900.0, 50.0),
    "vhf": (900.0, 830.0),
    # West of tops, north of VHF after the Y separation [HAND]
    "vrlo": (50.0, 990.0),
}
TM_W = 10.0  # TopMetal2 width µm [HAND]
TM_PITCH = 14.0  # center-center ≥ W + 4 µm
GAP = 2.0  # parent M1 gap stub ≤ 2.5 µm [assembly_guard]
# RSTM2 typ 11 mΩ/sq [DS]; ×1.35 @125 °C [HAND prior]
RSTM2_125 = 0.011 * 1.35


def um(x):
    return int(round(float(x) / DBU))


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


def build():
    os.makedirs(OUT, exist_ok=True)
    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    top = ly.create_cell(CELL)
    # Apron pins sit ~20–30 µm inside the top bbox (west of leaves, east of
    # LO stubs); allow that inset for supply M1 gap stubs [HAND].
    guard = ParentChildGuard(face_allow=35.0)
    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    lib_ly = lib.layout()

    def pcell(name, params):
        return ly.add_pcell_variant(
            lib, lib_ly.pcell_declaration(name).id(), params)

    vs_tm2_m1 = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})
    vs_tm2_m2 = pcell("via_stack", {
        "b_layer": "Metal2", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})
    vs_tm2_m4 = pcell("via_stack", {
        "b_layer": "Metal4", "t_layer": "TopMetal2",
        "vn_columns": 1, "vn_rows": 1})

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m4 = ly.layer(50, 0)
    tm2 = ly.layer(134, 0)
    tm2pin = ly.layer(134, 2)
    tm2txt = ly.layer(134, 25)

    hw = 0.5 * TM_W
    # Neck to TM2 min width at apron; 4 µm pitch diagonal → edge gap OK [DRC]
    NECK = 2.0  # TM2.a min width [DS]
    hn = 0.5 * NECK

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

    # --- place children ---
    uhf_cid = load_cell(ly, os.path.join(OUT, "lo_uhf_top.gds"), "lo_uhf_top")
    vhf_cid = load_cell(ly, os.path.join(OUT, "lo_vhf_top.gds"), "lo_vhf_top")
    vr_cid = load_cell(ly, os.path.join(VR_OUT, "vr_lo.gds"), "vr_lo")

    placed = {}
    for tag, cid, (ox, oy) in (
            ("uhf", uhf_cid, ORIG["uhf"]),
            ("vhf", vhf_cid, ORIG["vhf"]),
            ("vrlo", vr_cid, ORIG["vrlo"])):
        tr = pya.Trans(pya.Trans.R0, um(ox), um(oy))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        pins0 = parse_pins(ly, cid)
        pins = {n: (ox + x, oy + y) for n, (x, y) in pins0.items()}
        guard.add_child(tag, bb)
        placed[tag] = {"bb": bb, "pins": pins, "origin": (ox, oy)}
        print(f"  place {tag} origin=({ox:.1f},{oy:.1f}) "
              f"bb=({bb.left:.1f},{bb.bottom:.1f};"
              f"{bb.right:.1f},{bb.top:.1f})", flush=True)

    vout = placed["vrlo"]["pins"]["vout"]
    print(f"  hub vout=({vout[0]:.2f},{vout[1]:.2f})", flush=True)

    # Overlap guard — prior oy=555 put VHF bottom through UHF [GDS]
    tags = ("uhf", "vhf", "vrlo")
    for i, ti in enumerate(tags):
        for tj in tags[i + 1:]:
            a, b = placed[ti]["bb"], placed[tj]["bb"]
            if not (a.right <= b.left or b.right <= a.left
                    or a.top <= b.bottom or b.top <= a.bottom):
                raise RuntimeError(
                    f"child bbox overlap {ti}/{tj}: {a} vs {b}")

    # Strip domain + face pin texts on tops; parent places u_*/v_* names.
    # Keep child gnd labels (same net as VR_LO gnd). VR_LO face pins stay.
    face_maps = {"uhf": UHF_FACE, "vhf": VHF_FACE}
    parent_pins = []  # (name, x, y)
    for tag, cid in (("uhf", uhf_cid), ("vhf", vhf_cid)):
        ox, oy = placed[tag]["origin"]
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
                    x = ox + s.text_dtrans.disp.x
                    y = oy + s.text_dtrans.disp.y
                    parent_pins.append((fmap[name], x, y))
                    s.delete()

    for name, x, y in parent_pins:
        top.shapes(m1txt).insert(pya.DText(name, pya.DTrans(x, y)))
        # Pin marker so extract sees a top-level port [LVS]
        top.shapes(m1pin).insert(
            pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))
    print(f"  parent face pins placed: {len(parent_pins)}", flush=True)

    # Hub pad on TM2 at vout; via from VR_LO M2 pin
    via(vs_tm2_m2, vout[0], vout[1], "hub_vs")
    box(tm2, vout[0] - hw, vout[1] - hw, vout[0] + hw, vout[1] + hw,
        "hub_pad", "TM2")

    routes = []  # for IR
    # West channel clear of all children [GUARD]
    x_west0 = min(placed[t]["bb"].left for t in placed) - 25.0
    # Private spine Y per domain just below hub (still above VHF top)
    for i, net in enumerate(DOMAINS):
        y_spine = vout[1] - 20.0 - i * TM_PITCH
        x_col = x_west0 - i * TM_PITCH
        # hub → west column on spine Y
        tm2_v(vout[0], vout[1], y_spine, f"{net}_hub_v")
        box(tm2, vout[0] - hw, y_spine - hw, vout[0] + hw, y_spine + hw,
            f"{net}_hub_j", "TM2")
        tm2_h(vout[0], y_spine, x_col, f"{net}_to_west")
        box(tm2, x_col - hw, y_spine - hw, x_col + hw, y_spine + hw,
            f"{net}_west_j", "TM2")

        for band in ("uhf", "vhf"):
            pin = placed[band]["pins"][net]
            x_gap = pin[0] - GAP
            y_pin = pin[1]
            # Fat west column to a jog short of the apron, then NECK to pin
            # so 10 µm TM2 cannot bridge 4 µm apron pitch [LVS gnd|vout].
            x_neck = x_gap - 20.0
            tm2_v(x_col, y_spine, y_pin, f"{net}_{band}_v")
            box(tm2, x_col - hw, y_pin - hw, x_col + hw, y_pin + hw,
                f"{net}_{band}_j", "TM2")
            tm2_h(x_col, y_pin, x_neck, f"{net}_{band}_h")
            # taper + neck
            box(tm2, x_neck - hw, y_pin - hn, x_neck + hn, y_pin + hn,
                f"{net}_{band}_tap", "TM2")
            tm2_h(x_neck, y_pin, x_gap, f"{net}_{band}_neck", w=NECK)
            # Drop TM2→M4 at gap; M4 stub into apron pin so parent land
            # overlaps child M4 (gap-only land left a ~0.8 µm open) [LVS]
            via(vs_tm2_m4, x_gap, y_pin, f"{net}_{band}_land")
            x_into = pin[0] + 0.30  # into child face over apron M4 pad
            box(m4, x_gap - hn, y_pin - hn, x_into, y_pin + hn,
                f"{net}_{band}_m4", "M4")
            L = (abs(vout[1] - y_spine) + abs(vout[0] - x_col)
                 + abs(y_spine - y_pin) + abs(x_col - x_gap))
            # R: fat segment ≈ L−20 at TM_W; neck 20 µm at NECK (conservative
            # use all L at TM_W — neck adds ≪ IR) [HAND]
            routes.append({
                "net": net, "band": band, "L_um": round(L, 2),
                "W_um": TM_W, "R_ohm_125": round(L / TM_W * RSTM2_125, 4),
                "pin": [round(pin[0], 3), round(pin[1], 3)],
                "x_col": round(x_col, 2),
            })
            print(f"  route {net}/{band} L={L:.1f} µm "
                  f"R={L / TM_W * RSTM2_125:.3f} Ω", flush=True)

    # Child face pins remain the top ports (no parent M1 re-place into
    # children). Domain nets are internal (= vout). TM2 is OVER_CHILD_OK.
    guard.check_top_shapes(top, [(tm2, "TM2")])
    print(f"GUARD PASS children={len(guard.children)} "
          f"boxes={len(guard.parent_boxes)}", flush=True)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
        shutil.copyfileobj(f, z)
    print(f"{CELL} bbox {bb}; area {area:.5f} mm² [GDS]", flush=True)

    # Hierarchical spice: dedupe .subckt blocks by name (UHF+VHF share leaves)
    def merge_spice(texts):
        blocks = []  # (name, text)
        seen = set()
        order = []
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
                        order.append(name)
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

    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"area={area:.5f}\nbb={bb}\n"
        f"origins={ORIG}\nhub_vout={vout}\n"
        f"TM_W={TM_W}\nroutes={len(routes)}\n"
    )
    json.dump({"routes": routes, "hub": list(vout), "ORIG": ORIG,
               "TM_W": TM_W, "RSTM2_125": RSTM2_125, "area": area},
              open(os.path.join(OUT, f"routes_{CELL}.json"), "w"), indent=2)
    return area, routes


def main():
    print(f"=== build {CELL} ===", flush=True)
    area, routes = build()
    print(f"DONE area={area:.5f} routes={len(routes)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
