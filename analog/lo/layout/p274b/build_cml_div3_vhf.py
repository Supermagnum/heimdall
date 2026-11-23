#!/usr/bin/env python3
"""P2.7.4c — assemble cml_div3_vhf from NOR + 2× cml_dff_vhf [SCH].

Floor: NOR (W) | DFF1 | DFF2 (E). Feedback q1p/q2p overhead to NOR N.
Ports: ckp ckn q2p q2n vref nb_lo vdv gnd
"""
from __future__ import annotations

import gzip
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
    HERE,
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401
import pin_face as PF  # noqa: E402
from assembly_guard import ParentChildGuard  # noqa: E402

CELL = "cml_div3_vhf"
NOR_GDS, NOR_CELL = "cml_nor_vhf.gds", "cml_nor_vhf"
DFF_GDS, DFF_CELL = "cml_dff_vhf.gds", "cml_dff_vhf"
DBU = 0.001
GAP = 3.0  # compact [P2.7.4c]; was 10.0
HW = 0.20
M1_PAD = 0.40
FACE_IN = 0.20
VIA_PITCH = 0.46
BUS_PITCH = 1.0


def um(x):
    return int(round(float(x) / DBU))


def parse_pins(ly, cid, m1txt):
    pins = {}
    for s in ly.cell(cid).shapes(m1txt).each():
        if not s.is_text():
            continue
        raw = s.text
        name = raw[0] if isinstance(raw, tuple) else str(raw)
        m = re.match(r"\('([^']+)'", name)
        if m:
            name = m.group(1)
        pins[name] = (s.text_dtrans.disp.x, s.text_dtrans.disp.y)
    return pins


def load_cell(ly, gds_name, cell_name, as_name=None):
    src = pya.Layout()
    src.read(os.path.join(OUT, gds_name))
    src_top = None
    for c in src.each_cell():
        if c.name == cell_name:
            src_top = c
            break
    if src_top is None:
        src_top = src.top_cell()
    cid = ly.add_cell(as_name or (cell_name + "_lib"))
    ly.cell(cid).copy_tree(src_top)
    ly.cell(cid).name = cell_name if as_name is None else as_name
    return cid


def main():
    ly = pya.Layout()
    ly.dbu = DBU
    ly.technology_name = "sg13g2"
    lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
    lib_ly = lib.layout()

    def pcell(name, params):
        return ly.add_pcell_variant(
            lib, lib_ly.pcell_declaration(name).id(), params)

    vs12 = pcell("via_stack", {
        "b_layer": "Metal1", "t_layer": "Metal2",
        "vn_columns": 1, "vn_rows": 1})
    vs23 = pcell("via_stack", {
        "b_layer": "Metal2", "t_layer": "Metal3",
        "vn_columns": 1, "vn_rows": 1})
    vs34 = pcell("via_stack", {
        "b_layer": "Metal3", "t_layer": "Metal4",
        "vn_columns": 1, "vn_rows": 1})

    m1 = ly.layer(8, 0)
    m1pin = ly.layer(8, 2)
    m1txt = ly.layer(8, 25)
    m2 = ly.layer(10, 0)
    m3 = ly.layer(30, 0)
    m4 = ly.layer(50, 0)

    top = ly.create_cell(CELL)
    guard = ParentChildGuard()

    nor_cid = load_cell(ly, NOR_GDS, NOR_CELL, as_name="_nor_vhf")
    dff_cid = load_cell(ly, DFF_GDS, DFF_CELL, as_name="_dff_vhf")
    bb_nor0 = ly.cell(nor_cid).bbox().to_dtype(ly.dbu)
    bb_dff0 = ly.cell(dff_cid).bbox().to_dtype(ly.dbu)
    pins_nor0 = parse_pins(ly, nor_cid, m1txt)
    pins_dff0 = parse_pins(ly, dff_cid, m1txt)
    PF.strip_pin_texts(ly.cell(nor_cid), m1txt)
    PF.strip_pin_texts(ly.cell(dff_cid), m1txt)
    print(f"nor bb0={bb_nor0} pins={sorted(pins_nor0)}", flush=True)
    print(f"dff bb0={bb_dff0} pins={sorted(pins_dff0)}", flush=True)

    def box(layer, x0, y0, x1, y1, tag, layer_name=""):
        b = pya.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        guard.add_parent_box(tag, b, allow_face=True, layer=layer_name)
        top.shapes(layer).insert(b)

    def place_inst(cid, ox, oy, tag):
        tr = pya.Trans(pya.Trans.R0, um(ox), um(oy))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_child(tag, bb)
        return bb

    _via_xy = []

    def via(cid, x, y, tag, allow_face=True):
        x = round(float(x), 2)
        y = round(float(y), 2)
        for _ in range(12):
            clash = False
            for (px, py) in _via_xy:
                if abs(px - x) < 1e-6 and abs(py - y) < 1e-6:
                    clash = False
                    break
                if max(abs(px - x), abs(py - y)) < VIA_PITCH - 1e-9:
                    x = round(px + VIA_PITCH, 2)
                    clash = True
                    break
            if not clash:
                break
        if not any(abs(px - x) < 1e-6 and abs(py - y) < 1e-6
                   for (px, py) in _via_xy):
            _via_xy.append((x, y))
        tr = pya.Trans(pya.Trans.R0, um(x), um(y))
        top.insert(pya.CellInstArray(cid, tr))
        bb = ly.cell(cid).bbox().transformed(tr).to_dtype(ly.dbu)
        guard.add_parent_inst(tag, bb, allow_face=allow_face)
        return x, y

    def m1_pad(x, y, tag, face=None):
        h = 0.5 * M1_PAD
        if face == "N":
            box(m1, x - h, y - FACE_IN, x + h, y + 0.05, tag, "M1")
        elif face == "S":
            box(m1, x - h, y - 0.05, x + h, y + FACE_IN, tag, "M1")
        elif face == "E":
            box(m1, x - FACE_IN, y - h, x + 0.05, y + h, tag, "M1")
        elif face == "W":
            box(m1, x - 0.05, y - h, x + FACE_IN, y + h, tag, "M1")
        else:
            box(m1, x - h, y - h, x + h, y + h, tag, "M1")

    def m2_h(x0, y, x1, tag):
        xa, xb = min(x0, x1), max(x0, x1)
        box(m2, xa - HW, y - HW, xb + HW, y + HW, tag, "M2")

    def m3_v(x, y0, y1, tag):
        ya, yb = min(y0, y1), max(y0, y1)
        box(m3, x - HW, ya - HW, x + HW, yb + HW, tag, "M3")

    def m4_h(x0, y, x1, tag):
        xa, xb = min(x0, x1), max(x0, x1)
        box(m4, xa - HW, y - HW, xb + HW, y + HW, tag, "M4")

    def m2_to_m3(x, y, tag):
        vx, vy = via(vs23, x, y, f"{tag}_v23")
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2p", "M2")
        box(m3, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m3p", "M3")
        return vx, vy

    def lift_to_m2(x, y, tag, face=None, clear_m2=False):
        m1_pad(x, y, f"{tag}_m1", face=face)
        gap = 0.70
        clear = 1.20 if clear_m2 else 0.0
        if face == "E":
            x0, y0 = x + gap + clear, y
        elif face == "W":
            x0, y0 = x - gap - clear, y
        elif face == "N":
            x0, y0 = x, y + gap + clear
        elif face == "S":
            x0, y0 = x, y - gap - clear
        else:
            x0, y0 = x, y
        if face in ("E", "W"):
            box(m1, min(x, x0) - 0.5 * M1_PAD, y - 0.5 * M1_PAD,
                max(x, x0) + 0.5 * M1_PAD, y + 0.5 * M1_PAD,
                f"{tag}_m1jog", "M1")
            if not clear_m2:
                box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2pin", "M2")
                m2_h(x, y, x0, f"{tag}_m2face")
        elif face in ("N", "S"):
            box(m1, x - 0.5 * M1_PAD, min(y, y0) - 0.5 * M1_PAD,
                x + 0.5 * M1_PAD, max(y, y0) + 0.5 * M1_PAD,
                f"{tag}_m1jog", "M1")
            if not clear_m2:
                box(m2, x - HW, y - HW, x + HW, y + HW, f"{tag}_m2pin", "M2")
                box(m2, x - HW, min(y, y0) - HW, x + HW, max(y, y0) + HW,
                    f"{tag}_m2face", "M2")
        box(m2, x0 - HW, y0 - HW, x0 + HW, y0 + HW, f"{tag}_m2p", "M2")
        vx, vy = via(vs12, x0, y0, f"{tag}_v12", allow_face=True)
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2v", "M2")
        return vx, vy

    def drop_m2_to_m1(x, y, tag):
        via(vs12, x, y, f"{tag}_v12")
        m1_pad(x, y, f"{tag}_m1")

    def route_nn(pa, pb, y_bus, tag, face_a="N", face_b="N",
                 clear_a=False, clear_b=False):
        """N/N (or any) face pins via overhead M2 bus on M3 risers."""
        sx, sy = lift_to_m2(pa[0], pa[1], f"{tag}_a", face=face_a,
                            clear_m2=clear_a)
        dx, dy = lift_to_m2(pb[0], pb[1], f"{tag}_b", face=face_b,
                            clear_m2=clear_b)
        m2_to_m3(sx, sy, f"{tag}_au")
        m3_v(sx, sy, y_bus, f"{tag}_av")
        m2_to_m3(sx, y_bus, f"{tag}_ad")
        m2_to_m3(dx, dy, f"{tag}_bu")
        m3_v(dx, dy, y_bus, f"{tag}_bv")
        m2_to_m3(dx, y_bus, f"{tag}_bd")
        m2_h(sx, y_bus, dx, f"{tag}_bus")
        print(f"  {tag} y_bus={y_bus:.3f}", flush=True)

    def route_en(pa, pb, y_bus, tag, dx_e=0.0):
        """E-face src → N-face dst via overhead bus.

        dx_e staggers the E-side M3 riser (shared X shorted orn|orp) [P2.7.4c].
        """
        sx0, sy = lift_to_m2(pa[0], pa[1], f"{tag}_a", face="E")
        sx = sx0 + dx_e
        if abs(dx_e) > 1e-9:
            m2_h(sx0, sy, sx, f"{tag}_a_jog")
        dx, dy = lift_to_m2(pb[0], pb[1], f"{tag}_b", face="N")
        m2_to_m3(sx, sy, f"{tag}_au")
        m3_v(sx, sy, y_bus, f"{tag}_av")
        m2_to_m3(sx, y_bus, f"{tag}_ad")
        m2_to_m3(dx, dy, f"{tag}_bu")
        m3_v(dx, dy, y_bus, f"{tag}_bv")
        m2_to_m3(dx, y_bus, f"{tag}_bd")
        m2_h(sx, y_bus, dx, f"{tag}_bus")
        print(f"  {tag} y_bus={y_bus:.3f} x_e={sx:.3f}", flush=True)

    # ---- place NOR | DFF1 | DFF2 ----
    # Align bottoms so S-face clearance is shared.
    ox_n, oy_n = 0.0, 0.0
    bb_n = place_inst(nor_cid, ox_n, oy_n, "nor")
    pn = {k: (ox_n + v[0], oy_n + v[1]) for k, v in pins_nor0.items()}

    ox_d1 = bb_n.right - bb_dff0.left + GAP
    oy_d1 = bb_n.bottom - bb_dff0.bottom  # align bottoms
    bb_d1 = place_inst(dff_cid, ox_d1, oy_d1, "dff1")
    p1 = {k: (ox_d1 + v[0], oy_d1 + v[1]) for k, v in pins_dff0.items()}

    ox_d2 = bb_d1.right - bb_dff0.left + GAP
    oy_d2 = oy_d1
    bb_d2 = place_inst(dff_cid, ox_d2, oy_d2, "dff2")
    p2 = {k: (ox_d2 + v[0], oy_d2 + v[1]) for k, v in pins_dff0.items()}
    print(f"nor={bb_n} dff1={bb_d1} dff2={bb_d2}", flush=True)

    y_top = max(bb_n.top, bb_d1.top, bb_d2.top)
    y_bot = min(bb_n.bottom, bb_d1.bottom, bb_d2.bottom)

    # NOR orn/orp (E) → DFF1 dn/dp (N). orn→dp, orp→dn per SCH (cross).
    # Flat spice: Mmam1 man orn; Mmam2 map orp → dp-side tracks orn, dn-side orp.
    # DFF: dp/dn → qp/qn with master; use dp=orn, dn=orp.
    print("NOR→DFF1 data", flush=True)
    y_b0 = y_top + 2.5
    route_en(pn["orn"], p1["dp"], y_b0, "orn_dp", dx_e=0.0)
    route_en(pn["orp"], p1["dn"], y_b0 + BUS_PITCH, "orp_dn",
             dx_e=BUS_PITCH)

    # DFF1 qp/qn → DFF2 dp/dn (N→N)
    print("DFF1→DFF2 data", flush=True)
    y_b1 = y_b0 + 2 * BUS_PITCH
    route_nn(p1["qp"], p2["dp"], y_b1, "q1p_d2", clear_a=True)
    route_nn(p1["qn"], p2["dn"], y_b1 + BUS_PITCH, "q1n_d2", clear_a=True)

    # Feedback: DFF1.qp → NOR.q1p; DFF2.qp → NOR.q2p (N→N)
    print("feedback to NOR", flush=True)
    y_b2 = y_b1 + 2 * BUS_PITCH
    route_nn(p1["qp"], pn["q1p"], y_b2, "fb_q1p", clear_a=True)
    route_nn(p2["qp"], pn["q2p"], y_b2 + BUS_PITCH, "fb_q2p", clear_a=True)

    # Clock: south bus → east spine; E-face pins at x_e_face (same X) [P2.7.4c].
    print("clock south bus", flush=True)
    y_ck0 = y_bot - 3.0
    x_spine0 = bb_d2.right + 2.15  # clear ckn drop M3 vs ckp spine (M3.b)
    x_e_face = x_spine0 + BUS_PITCH
    for name, dy, p_d1, p_d2, pin_ref in (
            ("ckp", 0.0, p1["ckp"], p2["ckp"], p2["ckn"]),
            ("ckn", BUS_PITCH, p1["ckn"], p2["ckn"], p2["ckp"])):
        y_ck = y_ck0 - dy
        y_pin = pin_ref[1]
        xs = []
        for tag, pin in ((f"{name}_d1", p_d1), (f"{name}_d2", p_d2)):
            lift_to_m2(pin[0], pin[1], tag, face="E")
            x_e = pin[0] + 0.7 + dy  # staggered X per net
            xs.append(x_e)
            m2_h(pin[0], pin[1], x_e, f"{tag}_e")
            m2_to_m3(x_e, pin[1], f"{tag}_u")
            m3_v(x_e, pin[1], y_ck, f"{tag}_sv")
            m2_to_m3(x_e, y_ck, f"{tag}_sd")
        x_sp = x_spine0 + dy
        m2_h(min(xs), y_ck, x_sp, f"{name}_bus")
        m2_to_m3(x_sp, y_ck, f"{name}_sp_u")
        m3_v(x_sp, y_ck, y_pin, f"{name}_sp_v")
        m2_to_m3(x_sp, y_pin, f"{name}_sp_d")
        if abs(x_sp - x_e_face) > 1e-9:
            m2_h(x_sp, y_pin, x_e_face, f"{name}_eface")
        print(f"  {name} y={y_ck:.3f} x_drop={xs} y_pin={y_pin:.3f}",
              flush=True)

    # Supplies
    print("supplies", flush=True)
    y_vdd = y_b2 + 2 * BUS_PITCH + 2.0
    y_gnd = y_ck0 - BUS_PITCH - 3.0
    x_lo = min(bb_n.left, bb_d1.left, bb_d2.left) - 4.0
    m4_h(x_lo, y_vdd, bb_d2.right + 0.5, "vdv_rail")
    m4_h(x_lo, y_gnd, x_e_face, "gnd_rail")

    def tap_rail(pin, y_rail, tag, face):
        # Rise from the lift via (outside child), never at pin XY [P2.7.4c].
        vx, vy = lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_to_m3(vx, vy, f"{tag}_u")
        m3_v(vx, vy, y_rail, f"{tag}_v")
        via(vs34, vx, y_rail, f"{tag}_v34")
        box(m3, vx - HW, y_rail - HW, vx + HW, y_rail + HW, f"{tag}_m3", "M3")
        box(m4, vx - HW, y_rail - HW, vx + HW, y_rail + HW, f"{tag}_m4", "M4")

    tap_rail(pn["vdd"], y_vdd, "n_vdd", "N")
    tap_rail(p1["vdv"], y_vdd, "d1_vdv", "N")
    tap_rail(p2["vdv"], y_vdd, "d2_vdv", "N")
    tap_rail(pn["gnd"], y_gnd, "n_gnd", "W")
    tap_rail(p1["gnd"], y_gnd, "d1_gnd", "S")
    tap_rail(p2["gnd"], y_gnd, "d2_gnd", "S")

    # Top pins
    def pin_m1(name, x, y):
        PF.place_pin(top, m1, m1pin, m1txt, x, y, name)

    y_n_face = y_vdd
    # q2p/q2n from DFF2 N (M3 past buses)
    for name, src in (("q2p", p2["qp"]), ("q2n", p2["qn"])):
        vx, vy = lift_to_m2(src[0], src[1], f"{name}_lift", face="N",
                            clear_m2=True)
        m2_to_m3(vx, vy, f"{name}_u")
        m3_v(vx, vy, y_n_face, f"{name}_nv")
        m2_to_m3(vx, y_n_face, f"{name}_d")
        drop_m2_to_m1(vx, y_n_face, f"{name}_drop")
        pin_m1(name, vx, y_n_face)

    # vref from NOR N
    vx, vy = lift_to_m2(pn["vref"][0], pn["vref"][1], "vref_lift", face="N")
    m2_to_m3(vx, vy, "vref_u")
    m3_v(vx, vy, y_n_face, "vref_nv")
    m2_to_m3(vx, y_n_face, "vref_d")
    drop_m2_to_m1(vx, y_n_face, "vref_drop")
    pin_m1("vref", vx, y_n_face)

    # ckp/ckn E-face (metal routed above; same X as cml_dff_vhf) [P2.7.4c].
    for name, pin_ref in (("ckp", p2["ckn"]), ("ckn", p2["ckp"])):
        drop_m2_to_m1(x_e_face, pin_ref[1], f"{name}_drop")
        pin_m1(name, x_e_face, pin_ref[1])

    # nb_lo W-face at x_lo (westernmost) [P2.7.4c].
    nb = pn["nb_lo"]
    lift_to_m2(nb[0], nb[1], "nb_lift", face="E")
    x_nb_gap = nb[0] + 0.7
    m2_h(nb[0], nb[1], x_nb_gap, "nb_e")
    y_nb = y_bot - 1.5
    m2_to_m3(x_nb_gap, nb[1], "nb_u")
    m3_v(x_nb_gap, nb[1], y_nb, "nb_sv")
    m2_to_m3(x_nb_gap, y_nb, "nb_sd")
    x_nb = x_lo
    m2_h(x_nb, y_nb, x_nb_gap, "nb_w")
    drop_m2_to_m1(x_nb, y_nb, "nb_drop")
    pin_m1("nb_lo", x_nb, y_nb)

    # vdv / gnd pins on rail ends (away from child tap X — M3.b) [P2.7.4c]
    xp = bb_n.left - 2.0
    via(vs34, xp, y_vdd, "vdv_p34")
    via(vs23, xp, y_vdd, "vdv_p23")
    vx, vy = via(vs12, xp, y_vdd, "vdv_p12")
    m1_pad(vx, vy, "vdv_m1")
    pin_m1("vdv", vx, vy)
    via(vs34, xp, y_gnd, "gnd_p34")
    via(vs23, xp, y_gnd, "gnd_p23")
    gx, gy = via(vs12, xp, y_gnd, "gnd_p12")
    m1_pad(gx, gy, "gnd_m1")
    pin_m1("gnd", gx, gy)

    guard.check_top_shapes(top, [(m1, "M1"), (m2, "M2"),
                                 (m3, "M3"), (m4, "M4")])
    msg = f"GUARD PASS: {guard.summary()}"
    print(msg, flush=True)

    bb = top.bbox().to_dtype(ly.dbu)
    area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
    print(f"{CELL} bbox {bb}; area {area:.5f} mm² [GDS]", flush=True)

    os.makedirs(OUT, exist_ok=True)
    gds = os.path.join(OUT, f"{CELL}.gds")
    ly.write(gds)
    with gzip.open(gds + ".gz", "wb") as fh:
        fh.write(open(gds, "rb").read())

    nor_sp = open(os.path.join(OUT, f"{NOR_CELL}.spice")).read()
    dff_sp = open(os.path.join(OUT, f"{DFF_CELL}.spice")).read()
    spice = f"""* P2.7.4c {CELL} = {NOR_CELL} + 2× {DFF_CELL} [SCH]
{nor_sp}
{dff_sp}
.subckt {CELL} ckp ckn q2p q2n vref nb_lo vdv gnd
Xnor q1p q2p vref orp orn nb_lo vdv gnd {NOR_CELL}
Xd1 orn orp ckp ckn q1p q1n vdv gnd {DFF_CELL}
Xd2 q1p q1n ckp ckn q2p q2n vdv gnd {DFF_CELL}
.ends
"""
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(spice)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage=full\narea_mm2={area:.5f}\n{msg}\n")
    print("wrote", gds, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
