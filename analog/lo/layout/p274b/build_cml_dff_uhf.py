#!/usr/bin/env python3
"""P2.7.4c — assemble cml_dff_uhf from 2× cml_latch_uhf [SCH].

Master tracks while ckp high; slave while ckn high (clocks swapped on slave).
Ports: dp dn ckp ckn qp qn nb_lo vdv gnd  (vdv = latch vdd).
"""
from __future__ import annotations

import gzip
import os
import re
import shutil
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

CELL = "cml_dff_uhf"
DBU = 0.001
GAP = 8.0
HW = 0.20
M1_PAD = 0.40
FACE_IN = 0.20
VIA_PITCH = 0.46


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

    latch_cid = load_cell(ly, "cml_latch_uhf.gds", "cml_latch_uhf",
                          as_name="_latch_uhf_master")
    bb0 = ly.cell(latch_cid).bbox().to_dtype(ly.dbu)
    pins0 = parse_pins(ly, latch_cid, m1txt)
    PF.strip_pin_texts(ly.cell(latch_cid), m1txt)
    print(f"latch bb0={bb0} pins={sorted(pins0)}", flush=True)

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

    def map_pins(ox, oy):
        return {n: (ox + px, oy + py) for n, (px, py) in pins0.items()}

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
        """Lift face pin to M2. clear_m2: M1-jog off the face first so a
        via12 M2 pad cannot land on another net's M2 that crosses this X
        at the pin Y (latch qn eastbound crosses qp pin X) [P2.7.4c]."""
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
        # M1 stub length check: clear_m2 N jog is gap+clear=1.9 ≤ 2.5
        box(m2, x0 - HW, y0 - HW, x0 + HW, y0 + HW, f"{tag}_m2p", "M2")
        vx, vy = via(vs12, x0, y0, f"{tag}_v12", allow_face=True)
        box(m2, vx - HW, vy - HW, vx + HW, vy + HW, f"{tag}_m2v", "M2")
        return vx, vy

    def drop_m2_to_m1(x, y, tag):
        via(vs12, x, y, f"{tag}_v12")
        m1_pad(x, y, f"{tag}_m1")

    def signal_ew(pa, pb, tag, face_a="E", face_b="W", x_via=None):
        ya, yb = pa[1], pb[1]
        lift_to_m2(pa[0], ya, f"{tag}_a", face=face_a)
        lift_to_m2(pb[0], yb, f"{tag}_b", face=face_b)
        if abs(ya - yb) < 0.05:
            m2_h(pa[0], ya, pb[0], f"{tag}_h")
        else:
            x_mid = x_via if x_via is not None else 0.5 * (pa[0] + pb[0])
            m2_h(pa[0], ya, x_mid, f"{tag}_h1")
            vx_u, vy_u = m2_to_m3(x_mid, ya, f"{tag}_up")
            vx_d, vy_d = m2_to_m3(vx_u, yb, f"{tag}_dn")
            m3_v(vx_u, vy_u, vy_d, f"{tag}_v")
            m2_h(vx_d, vy_d, pb[0], f"{tag}_h2")
        print(f"  {tag}", flush=True)

    # ---- place master (W) and slave (E) ----
    ox_m, oy_m = 0.0, 0.0
    bb_m = place_inst(latch_cid, ox_m, oy_m, "master")
    pm = map_pins(ox_m, oy_m)

    ox_s = bb_m.right - bb0.left + GAP
    oy_s = 0.0
    bb_s = place_inst(latch_cid, ox_s, oy_s, "slave")
    ps = map_pins(ox_s, oy_s)
    print(f"master bb={bb_m} slave bb={bb_s}", flush=True)

    # Intermediate: master qp/qn (N-face) → slave dp/dn (N). Stagger bus Y so
    # the two M2 H runs never share a track (same-Y shorted qp|qn) [P2.7.4c].
    y_data0 = max(bb_m.top, bb_s.top) + 2.5
    BUS_PITCH = 1.0  # center-center; HW=0.20 → edge-gap 0.60 ≥ 0.21
    print("master→slave data (N→N overhead)", flush=True)
    for (src, dst, tag), y_data in (
            ((pm["qp"], ps["dp"], "qp_dp"), y_data0),
            ((pm["qn"], ps["dn"], "qn_dn"), y_data0 + BUS_PITCH)):
        # master qp/qn: clear_m2 (qn M2 H crosses qp X at pin Y)
        sx, sy = lift_to_m2(src[0], src[1], f"{tag}_a", face="N",
                            clear_m2=True)
        dx, dy = lift_to_m2(dst[0], dst[1], f"{tag}_b", face="N")
        m2_to_m3(sx, sy, f"{tag}_au")
        m3_v(sx, sy, y_data, f"{tag}_av")
        m2_to_m3(sx, y_data, f"{tag}_ad")
        m2_to_m3(dx, dy, f"{tag}_bu")
        m3_v(dx, dy, y_data, f"{tag}_bv")
        m2_to_m3(dx, y_data, f"{tag}_bd")
        m2_h(sx, y_data, dx, f"{tag}_bus")
        print(f"  {tag} y_bus={y_data:.3f}", flush=True)

    # Clock: east spine. Master routes S-around (never H through slave).
    # Separate gap-X and south-Y per net (shared track shorted ckp|ckn) [P2.7.4c].
    print("clock swap bus (east spine)", flush=True)
    x_gap0 = bb_m.right + 1.0
    x_spine0 = bb_s.right + 2.0
    y_south0 = min(bb_m.bottom, bb_s.bottom) - 3.0
    for pin_m, pin_s, tag, dx in (
            (pm["ckp"], ps["ckn"], "ckp", 0.0),
            (pm["ckn"], ps["ckp"], "ckn", BUS_PITCH)):
        x_g = x_gap0 + dx
        x_sp = x_spine0 + dx
        y_s = y_south0 - dx
        lift_to_m2(pin_m[0], pin_m[1], f"{tag}_m", face="E")
        lift_to_m2(pin_s[0], pin_s[1], f"{tag}_s", face="E")
        m2_h(pin_m[0], pin_m[1], x_g, f"{tag}_m_e")
        m2_to_m3(x_g, pin_m[1], f"{tag}_m_u")
        m3_v(x_g, pin_m[1], y_s, f"{tag}_m_sv")
        m2_to_m3(x_g, y_s, f"{tag}_m_sd")
        m2_h(x_g, y_s, x_sp, f"{tag}_m_se")
        m2_to_m3(x_sp, y_s, f"{tag}_m_su")
        m3_v(x_sp, y_s, pin_s[1], f"{tag}_m_nv")
        m2_to_m3(x_sp, pin_s[1], f"{tag}_m_nd")
        m2_h(pin_s[0], pin_s[1], x_sp, f"{tag}_s_e")
        print(f"  {tag} spine x={x_sp:.3f} y_s={y_s:.3f}", flush=True)

    # Supplies: M4 rails. Keep N/E extents at signal pins (no rail inset) [P2.7.4c].
    # Y stack south of cells: nb (-1.5) > ck south (-3/-4) > gnd (-8) [P2.7.4c].
    print("supplies", flush=True)
    y_nb = min(bb_m.bottom, bb_s.bottom) - 1.5
    y_gnd = y_south0 - BUS_PITCH - 4.0  # below ck south tracks
    x_lo = min(bb_m.left, bb_s.left) - 4.0
    x_e_face = x_spine0 + BUS_PITCH
    y_vdd = y_data0 + BUS_PITCH + 2.0
    m4_h(x_lo, y_vdd, bb_s.right + 0.5, "vdv_rail")
    m4_h(x_lo, y_gnd, x_e_face, "gnd_rail")

    def tap_rail(pin, y_rail, tag, face):
        lift_to_m2(pin[0], pin[1], f"{tag}_p", face=face)
        m2_to_m3(pin[0] + (0.7 if face == "E" else 0), pin[1], f"{tag}_u")
        # vertical to near rail then via34
        x = pin[0] if face != "E" else pin[0] + 0.7
        if face == "W":
            x = pin[0] - 0.7
        m2_to_m3(x, pin[1], f"{tag}_u2")
        m3_v(x, pin[1], y_rail, f"{tag}_v")
        via(vs34, x, y_rail, f"{tag}_v34")
        box(m3, x - HW, y_rail - HW, x + HW, y_rail + HW, f"{tag}_m3", "M3")
        box(m4, x - HW, y_rail - HW, x + HW, y_rail + HW, f"{tag}_m4", "M4")

    tap_rail(pm["vdd"], y_vdd, "m_vdd", "N")
    tap_rail(ps["vdd"], y_vdd, "s_vdd", "N")
    tap_rail(pm["gnd"], y_gnd, "m_gnd", "W")
    tap_rail(ps["gnd"], y_gnd, "s_gnd", "W")

    # nb_lo bus above ck south-tracks (not on gnd Y) [P2.7.4c]
    lift_to_m2(pm["nb_lo"][0], pm["nb_lo"][1], "m_nb", face="S")
    lift_to_m2(ps["nb_lo"][0], ps["nb_lo"][1], "s_nb", face="S")
    m2_to_m3(pm["nb_lo"][0], pm["nb_lo"][1] - 0.7, "m_nb_u")
    m3_v(pm["nb_lo"][0], pm["nb_lo"][1] - 0.7, y_nb, "m_nb_v")
    m2_to_m3(pm["nb_lo"][0], y_nb, "m_nb_d")
    m2_to_m3(ps["nb_lo"][0], ps["nb_lo"][1] - 0.7, "s_nb_u")
    m3_v(ps["nb_lo"][0], ps["nb_lo"][1] - 0.7, y_nb, "s_nb_v")
    m2_to_m3(ps["nb_lo"][0], y_nb, "s_nb_d")
    m2_h(pm["nb_lo"][0], y_nb, ps["nb_lo"][0], "nb_bus")

    # Top pins
    def pin_m1(name, x, y):
        PF.place_pin(top, m1, m1pin, m1txt, x, y, name)

    # Data on **S face** (toward converter); ck/vdv on **N face** (toward
    # buffer) for N-stack abut (decisions 2026-11-28) [HAND]. Data escapes
    # N→overhead→east corridor→S. N-face Y is set **after** overhead so ck/vdv
    # pins sit on the final north rim (ParentChildGuard) [GUARD].
    y_s_face = y_gnd
    y_over0 = y_vdd + 2.5
    x_data0 = x_spine0 + 2.0 * BUS_PITCH  # east of ck spines

    def s_face_pin(pin_xy, name, dx, y_over, clear_m2=False):
        x_col = x_data0 + dx
        vx, vy = lift_to_m2(pin_xy[0], pin_xy[1], f"{name}_lift",
                            face="N", clear_m2=clear_m2)
        m2_to_m3(vx, vy, f"{name}_u")
        m3_v(vx, vy, y_over, f"{name}_ov")
        m2_to_m3(vx, y_over, f"{name}_od")
        m2_h(vx, y_over, x_col, f"{name}_oh")
        m2_to_m3(x_col, y_over, f"{name}_ou")
        m3_v(x_col, y_over, y_s_face, f"{name}_sv")
        m2_to_m3(x_col, y_s_face, f"{name}_sd")
        drop_m2_to_m1(x_col, y_s_face, f"{name}_drop")
        pin_m1(name, x_col, y_s_face)

    for i, name in enumerate(("dp", "dn")):
        s_face_pin(pm[name], name, i * BUS_PITCH,
                   y_over0 + i * BUS_PITCH)
    for i, name in enumerate(("qp", "qn")):
        s_face_pin(ps[name], name, (2 + i) * BUS_PITCH,
                   y_over0 + (2 + i) * BUS_PITCH, clear_m2=True)

    y_n_face = y_over0 + 4.0 * BUS_PITCH + 2.0  # north of all data overhead

    # ck pins on N face — private X from east spine [2026-11-28].
    for name, dx, pin_s in (
            ("ckp", 0.0, ps["ckn"]),
            ("ckn", BUS_PITCH, ps["ckp"])):
        x_sp = x_spine0 + dx
        y_pin = pin_s[1]
        m2_to_m3(x_sp, y_pin, f"{name}_u")
        m3_v(x_sp, y_pin, y_n_face, f"{name}_nv")
        m2_to_m3(x_sp, y_n_face, f"{name}_d")
        drop_m2_to_m1(x_sp, y_n_face, f"{name}_drop")
        pin_m1(name, x_sp, y_n_face)

    # nb_lo west pin; keep as westernmost signal (x_lo ≤ x_nb) [P2.7.4c]
    x_nb = x_lo
    m2_h(x_nb, y_nb, pm["nb_lo"][0], "nb_out")
    drop_m2_to_m1(x_nb, y_nb, "nb_drop")
    pin_m1("nb_lo", x_nb, y_nb)

    # vdv pin on N face (same Y as ck) [GUARD].
    xp = 0.5 * (bb_m.left + bb_s.right)
    via(vs34, xp, y_vdd, "vdv_p34")
    via(vs23, xp, y_vdd, "vdv_p23")
    via(vs12, xp, y_vdd, "vdv_rail12")
    m2_to_m3(xp, y_vdd, "vdv_u")
    m3_v(xp, y_vdd, y_n_face, "vdv_nv")
    m2_to_m3(xp, y_n_face, "vdv_d")
    drop_m2_to_m1(xp, y_n_face, "vdv_drop")
    pin_m1("vdv", xp, y_n_face)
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

    # Hierarchical LVS spice: 2× latch with clock swap
    latch_sp = open(os.path.join(OUT, "cml_latch_uhf.spice")).read()
    spice = f"""* P2.7.4c {CELL} = 2× cml_latch_uhf [SCH]
{latch_sp}
.subckt {CELL} dp dn ckp ckn qp qn nb_lo vdv gnd
Xm dp dn ckp ckn mid_p mid_n nb_lo vdv gnd cml_latch_uhf
Xs mid_p mid_n ckn ckp qp qn nb_lo vdv gnd cml_latch_uhf
.ends
"""
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(spice)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"stage=full\narea_mm2={area:.5f}\n{msg}\n")
    print("wrote", gds, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
