#!/usr/bin/env python3
"""P2.7.4 VR_LO divider LDO layout [SCH vr_lo_cout100_mos_cg300].

Cout 10x moscap_n 30/30; Cg/Cfb/Cref cmim; ideals to rhigh/cmim/MOS.
Ports: vin vout nref0 en_bp en_bpb gnd. isource ib -> pmos mpib [fab].
"""
from __future__ import annotations

import gzip
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

sys.path[:0] = [
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402

DBU = 0.001
MIM_FF = 1.5  # fF/um2 [PDK]
CG_PF = 300.0
CFB_PF = 100.0
CREF_PF = 50.0
N_COUT = 10
MOS_CAP_WL = "30.0u"
RREF_W = "5u"
RREF_L = "10u"
RF_L = "154u"
RZ_L = "10u"


def um(x: float) -> int:
    return int(round(float(x) / DBU))


def mim_side_pf(c_pf: float) -> float:
    return math.sqrt(c_pf / MIM_FF)


class B:
    def __init__(self):
        self.ly = pya.Layout()
        self.ly.dbu = DBU
        self.ly.technology_name = "sg13g2"
        self.lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
        self.lib_ly = self.lib.layout()
        self.m1 = self.ly.layer(8, 0)
        self.m1pin = self.ly.layer(8, 2)
        self.m1txt = self.ly.layer(8, 25)
        self.m2 = self.ly.layer(10, 0)
        self.m3 = self.ly.layer(30, 0)
        self.m5 = self.ly.layer(67, 0)
        self.tm1 = self.ly.layer(126, 0)
        self.tm1pin = self.ly.layer(126, 2)
        self.tm1txt = self.ly.layer(126, 25)
        self.cont = self.ly.layer(6, 0)
        self.poly = self.ly.layer(5, 0)
        self.activ = self.ly.layer(1, 0)
        self.nsd = self.ly.layer(7, 0)
        self.psd = self.ly.layer(14, 0)
        self.nw = self.ly.layer(31, 0)
        self.nbulay = self.ly.layer(32, 0)
        self.log = []
        self.area = None

    def say(self, s=""):
        print(s, flush=True)
        self.log.append(s)

    def pcell(self, name, params):
        return self.ly.add_pcell_variant(
            self.lib, self.lib_ly.pcell_declaration(name).id(), params)

    def place(self, parent, cid, x, y):
        t = pya.Trans(pya.Trans.R0, um(x), um(y))
        parent.insert(pya.CellInstArray(cid, t))
        return self.ly.cell(cid).bbox().transformed(t).to_dtype(self.ly.dbu), t

    def pin_m1(self, cell, x, y, name, label=True):
        cell.shapes(self.m1).insert(pya.DBox(x - 0.25, y - 0.25, x + 0.25, y + 0.25))
        if label:
            cell.shapes(self.m1pin).insert(pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))
            cell.shapes(self.m1txt).insert(pya.DText(name, pya.DTrans(x, y)))

    def box_m1(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m1).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m2(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m2).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m3(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m3).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m5(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m5).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def m1_cols(self, cid, trans):
        uniq = {}
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                uniq[round((b.left + b.right) / 2, 3)] = b
        return [uniq[k] for k in sorted(uniq)]

    def poly_gates(self, cid, trans):
        boxes = []
        for s in self.ly.cell(cid).shapes(self.poly).each():
            if s.is_box():
                boxes.append(s.bbox().transformed(trans).to_dtype(self.ly.dbu))
        boxes.sort(key=lambda b: b.left)
        return boxes

    def activ_top(self, cid, trans):
        top = None
        for s in self.ly.cell(cid).shapes(self.activ).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                top = b.top if top is None else max(top, b.top)
        return top

    def activ_bottom(self, cid, trans):
        bot = None
        for s in self.ly.cell(cid).shapes(self.activ).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                bot = b.bottom if bot is None else min(bot, b.bottom)
        return bot

    def activ_left(self, cid, trans):
        left = None
        for s in self.ly.cell(cid).shapes(self.activ).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                left = b.left if left is None else min(left, b.left)
        return left

    def _route_mos_sd(self, c, cols, even_is_drain=True):
        drains, sources = [], []
        for i, col in enumerate(cols):
            if (i % 2 == 0) == even_is_drain:
                drains.append(col)
            else:
                sources.append(col)
        return drains, sources

    def _via12(self, c, vs12, x, y):
        e = 0.34
        self.box_m1(c, x - e, y - e, x + e, y + e)
        self.box_m2(c, x - e, y - e, x + e, y + e)
        self.place(c, vs12, x, y)

    def _gate_west(self, c, gates, at, ab, al, name, y_pin, label=True):
        """Gate strap Cont west of Activ (p272b_det: Cont on Activ → D=G short)."""
        g0, g1 = gates[0], gates[-1]
        y0, y1 = at + 0.08, at + 0.55
        c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            c.shapes(self.poly).insert(
                pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
        # Cont pad ≥ 0.5 µm west of Activ edge [DS Cont.a / HAND]
        x_g = al - 3.2
        c.shapes(self.poly).insert(pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
        c.shapes(self.poly).insert(pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
        y_ct = y0 + 0.20
        c.shapes(self.cont).insert(
            pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
        # M1 ≥ 0.16 µm wide (M1.b)
        self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        y_tap = y0 + 0.40
        if label:
            self.pin_m1(c, x_g, y_pin, name)
        return x_g, y_tap

    def _outer_ptap_gr(self, cell, x0, y0, x1, y1, ring=1.0, gap=1.2):
        ox0, oy0 = x0 - gap - ring, y0 - gap - ring
        ox1, oy1 = x1 + gap + ring, y1 + gap + ring
        ix0, iy0 = x0 - gap, y0 - gap
        ix1, iy1 = x1 + gap, y1 + gap
        for a, b, c_, d in (
            (ox0, oy0, ox1, iy0), (ox0, iy1, ox1, oy1),
            (ox0, iy0, ix0, iy1), (ix1, iy0, ox1, iy1),
        ):
            cell.shapes(self.activ).insert(pya.DBox(a, b, c_, d))
            cell.shapes(self.psd).insert(
                pya.DBox(a - 0.05, b - 0.05, c_ + 0.05, d + 0.05))
            self.box_m1(cell, a, b, c_, d)
        x = ox0 + 0.2
        while x < ox1 - 0.3:
            cell.shapes(self.cont).insert(
                pya.DBox(x, iy1 + 0.2, x + 0.16, iy1 + 0.36))
            x += 1.0
        return ox0, oy0, ox1, oy1

    def _nw_vin_tap(self, c, x0, y0, x1, y1):
        c.shapes(self.activ).insert(pya.DBox(x0, y0, x1, y1))
        c.shapes(self.psd).insert(pya.DBox(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05))
        c.shapes(self.nbulay).insert(pya.DBox(x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1))
        c.shapes(self.nw).insert(pya.DBox(x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3))
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        c.shapes(self.cont).insert(pya.DBox(cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08))
        self.box_m1(c, cx - 0.20, cy - 0.20, cx + 0.20, cy + 0.20)

    def _hook_nmos(self, c, vs12, cid, t, bb, y_src, y_drain, gate_pin, gate_y,
                   split_drain=False, gate_label=True):
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        for col in sr:
            self.box_m1(c, col.left, y_src, col.right, col.bottom)
        self.box_m1(c, sr[0].left, y_src, sr[-1].right, y_src + 0.40)
        if split_drain:
            for col in dr:
                cx = 0.5 * (col.left + col.right)
                yv = col.top - 0.15
                self.box_m1(c, cx - 0.28, yv - 0.20, cx + 0.28, yv + 0.20)
                self._via12(c, vs12, cx, yv)
                self.box_m2(c, cx - 0.28, yv - 0.15, cx + 0.28, y_drain + 0.35)
        else:
            for col in dr:
                self.box_m1(c, col.left, y_drain, col.right, col.top)
            self.box_m1(c, dr[0].left, y_drain, dr[-1].right, y_drain + 0.40)
        gates = self.poly_gates(cid, t)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        gxy = self._gate_west(c, gates, at, ab, al, gate_pin, gate_y,
                              label=gate_label)
        return dr, sr, gxy

    def _hook_pmos(self, c, vs12, cid, t, bb, y_vin, y_drain, gate_pin, gate_y,
                   gate_label=True):
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        for col in sr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_vin + 0.40)
        self.box_m1(c, sr[0].left, y_vin, sr[-1].right, y_vin + 0.40)
        for col in dr:
            self.box_m1(c, col.left, y_drain, col.right, col.top)
        self.box_m1(c, dr[0].left, y_drain, dr[-1].right, y_drain + 0.40)
        px = 0.5 * (dr[0].left + dr[-1].right)
        self._via12(c, vs12, px, y_drain + 0.20)
        gates = self.poly_gates(cid, t)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        gxy = self._gate_west(c, gates, at, ab, al, gate_pin, gate_y,
                              label=gate_label)
        return dr, sr, gxy

    def _place_cmim_gnd(self, c, vs5, cid, t, sig_pin, y_gnd):
        def lyr_boxes(layer):
            out = []
            for s in self.ly.cell(cid).shapes(layer).each():
                if s.is_box():
                    out.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
            return out

        m5 = max(lyr_boxes(self.m5), key=lambda b: (b.right - b.left) * (b.top - b.bottom))
        tm = max(lyr_boxes(self.tm1), key=lambda b: (b.right - b.left) * (b.top - b.bottom))
        mx = 0.5 * (m5.left + m5.right)
        y_vs = m5.bottom - 1.5
        bb_vs, _ = self.place(c, vs5, mx, y_vs)
        self.box_m5(c, min(bb_vs.left, m5.left),
                    min(bb_vs.bottom, m5.bottom) - 0.2,
                    max(bb_vs.right, m5.right), m5.bottom + 0.3)
        self.box_m1(c, bb_vs.left - 0.1, bb_vs.bottom - 0.3,
                    bb_vs.right + 0.1, bb_vs.top + 0.1)
        cx = 0.5 * (tm.left + tm.right)
        y_sig = tm.bottom - 1.5
        c.shapes(self.tm1).insert(pya.DBox(
            cx - 0.9, y_sig - 0.5, cx + 0.9, tm.bottom + 0.5))
        self.pin_m1(c, cx, y_sig, sig_pin)
        return mx, y_vs

    def _place_cmim_diff(self, c, vs5, cid, t, pin_a, pin_b, y_gnd):
        def lyr_boxes(layer):
            out = []
            for s in self.ly.cell(cid).shapes(layer).each():
                if s.is_box():
                    out.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
            return out

        tms = lyr_boxes(self.tm1)
        m5 = max(lyr_boxes(self.m5), key=lambda b: (b.right - b.left) * (b.top - b.bottom))
        tm_l = min(tms, key=lambda b: b.left)
        tm_r = max(tms, key=lambda b: b.right)
        mx = 0.5 * (m5.left + m5.right)
        y_vs = m5.bottom - 1.5
        bb_vs, _ = self.place(c, vs5, mx, y_vs)
        self.box_m5(c, min(bb_vs.left, m5.left),
                    min(bb_vs.bottom, m5.bottom) - 0.2,
                    max(bb_vs.right, m5.right), m5.bottom + 0.3)
        self.box_m1(c, bb_vs.left - 0.1, bb_vs.bottom - 0.3,
                    bb_vs.right + 0.1, bb_vs.top + 0.1)
        pa_x = 0.5 * (tm_l.left + tm_l.right)
        pb_x = 0.5 * (tm_r.left + tm_r.right)
        py = min(tm_l.bottom, tm_r.bottom) - 1.0
        top = max(tm_l.top, tm_r.top)
        c.shapes(self.tm1).insert(pya.DBox(
            pa_x - 0.9, py - 0.5, pb_x + 0.9, top + 0.5))
        self.pin_m1(c, pa_x, py, pin_a)
        self.pin_m1(c, pb_x, py, pin_b)
        return mx, y_vs

    def _rhigh_terms(self, cid, t):
        boxes = []
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                boxes.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
        if not boxes:
            raise RuntimeError("rhigh: no M1 terminals")
        boxes.sort(key=lambda b: b.left)
        return boxes[0], boxes[-1]

    def build_vr_lo(self):
        c = self.ly.create_cell("vr_lo")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs5 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        nog = {"guardRingType": "none"}

        # ---- y plan (M2 buses) ----
        y_gnd = 0.0
        y_t = 8.0
        y_mid = 14.0
        y_nb = 20.0
        y_d1 = 26.0
        y_vg = 32.0
        y_ncg = 38.0
        y_vref = 44.0
        y_nref = 50.0
        y_vin = 56.0
        y_vout = 62.0
        # Enable face-pin / north-bus Y kept well above nref0 drain bus (y=50)
        # — prior y_en≈48 merged Cont/M1 into nref0 [TOOL LVS].
        y_en_bp = 86.0
        y_en_bpb = 90.0
        gap = 6.0
        x = 8.0
        # Net-group filter for join bisect [POWER_DROPS-style]: all|none|comma list
        join = os.environ.get("JOIN_GROUPS", "all").strip().lower()
        groups = set() if join in ("all", "") else (
            set() if join == "none" else {g.strip() for g in join.split(",")})

        def do_join(name):
            return join in ("all", "") or name in groups

        # Reference R + C
        rref = self.pcell("rhigh", {
            "w": RREF_W, "l": RREF_L, "b": 0, "Calculate": "R", "R": "1Meg", **nog,
        })
        cref_w = mim_side_pf(CREF_PF)
        cref = self.pcell("cmim", {
            "w": f"{cref_w:.3f}u", "l": f"{cref_w:.3f}u",
            "C": f"{CREF_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        rloc = self.ly.cell(rref).bbox().to_dtype(self.ly.dbu)
        cloc = self.ly.cell(cref).bbox().to_dtype(self.ly.dbu)
        bb_r, tr = self.place(c, rref, x - rloc.left, y_vref - rloc.bottom)
        x = bb_r.right + gap
        bb_c, tc = self.place(c, cref, x - cloc.left, y_vref - cloc.bottom)
        rleft, rright = self._rhigh_terms(rref, tr)
        # No tall M1 on rref ends — Via1 + M2 in nref0/bias joins (tall M1
        # bridged into TG → nref0|vref) [TOOL].
        cref_gnd = self._place_cmim_gnd(c, vs5, cref, tc, "vref", y_gnd)

        # TG switches — place low so Activ top stays below y_nref drain bus
        x = bb_c.right + gap
        sw = self.pcell("nmos", {"w": "10.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})
        swp = self.pcell("pmos", {"w": "10.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})
        sloc = self.ly.cell(sw).bbox().to_dtype(self.ly.dbu)
        y_tg = 28.0  # Activ clear of y_nref=50 [TOOL]
        bb_n, tn = self.place(c, sw, x - sloc.left, y_tg - sloc.bottom)
        x = bb_n.right + 2.0
        bb_p, tp = self.place(c, swp, x - sloc.left, y_tg - sloc.bottom)
        # TG: Via1 only on outermost S and D fingers — adjacent finger Via2
        # pads were merging S↔D → nref0|vref and en|vref [TOOL bisect].
        def hook_tg(cid, trans, gate_name, y_gate_pin):
            cols = self.m1_cols(cid, trans)
            dr, sr = self._route_mos_sd(c, cols, True)
            at = self.activ_top(cid, trans)
            ab = self.activ_bottom(cid, trans)
            al = self.activ_left(cid, trans)
            for col in sr:
                self.box_m1(c, col.left + 0.08, col.bottom - 0.05,
                            col.right - 0.08, col.bottom + 0.35)
            for col in dr:
                self.box_m1(c, col.left + 0.08, col.top - 0.35,
                            col.right - 0.08, col.top + 0.05)
            # One source via (west-most), one drain via (east-most)
            s_col, d_col = sr[0], dr[-1]
            sx = 0.5 * (s_col.left + s_col.right)
            dx = 0.5 * (d_col.left + d_col.right)
            self._via12(c, vs12, sx, s_col.bottom + 0.15)
            self._via12(c, vs12, dx, d_col.top - 0.15)
            gxy = self._gate_west(c, self.poly_gates(cid, trans), at, ab, al,
                                  gate_name, y_gate_pin, label=False)
            return dr, sr, gxy, (sx, s_col.bottom + 0.15), (dx, d_col.top - 0.15)

        ndr, nsr, (gx_en_n, gy_en_n), src_n, drn_n = hook_tg(
            sw, tn, "en_bp", y_en_bp)
        _, _, (gx_en_p, gy_en_p), src_p, drn_p = hook_tg(
            swp, tp, "en_bpb", y_en_bpb)

        # Bias mb, mt, mpib (fab ib)
        x = bb_p.right + gap
        mb = self.pcell("nmos", {"w": "4.0u", "l": "2.0u", "ng": 2, "m": 1, **nog})
        mt = self.pcell("nmos", {"w": "8.0u", "l": "2.0u", "ng": 2, "m": 1, **nog})
        mpib = self.pcell("pmos", {"w": "40.0u", "l": "1.0u", "ng": 4, "m": 1, **nog})
        bloc = self.ly.cell(mb).bbox().to_dtype(self.ly.dbu)
        bb_mb, tmb = self.place(c, mb, x - bloc.left, 20.0)
        x = bb_mb.right + gap
        bb_mt, tmt = self.place(c, mt, x - bloc.left, 20.0)
        x = bb_mt.right + gap
        blocp = self.ly.cell(mpib).bbox().to_dtype(self.ly.dbu)
        bb_ib, tib = self.place(c, mpib, x - blocp.left, 22.0)
        self._hook_nmos(c, vs12, mb, tmb, bb_mb, y_nb, y_nb, "nb", y_nb + 2.0)
        self._hook_nmos(c, vs12, mt, tmt, bb_mt, y_nb, y_t, "t", y_t + 2.0,
                        split_drain=True)
        _, _, (gx_vr_g, gy_vr_g) = self._hook_pmos(
            c, vs12, mpib, tib, bb_ib, y_vin, y_nb, "vref", y_vref + 4.0)

        # Input pair m1/m2
        x = 0.0
        y_row = 68.0
        m1 = self.pcell("nmos", {"w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        m2 = self.pcell("nmos", {"w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        mloc = self.ly.cell(m1).bbox().to_dtype(self.ly.dbu)
        bb_m1, tm1 = self.place(c, m1, x, y_row)
        bb_m2, tm2 = self.place(c, m2, x, bb_m1.top + gap)
        self._hook_nmos(c, vs12, m1, tm1, bb_m1, y_t, y_d1, "mid", y_mid + 2.0)
        _, _, (gx_m2g, gy_m2g) = self._hook_nmos(
            c, vs12, m2, tm2, bb_m2, y_t, y_vg, "vref", y_vref + 6.0,
            split_drain=True)

        # Mirrors m3/m4
        x = bb_m1.right + gap
        m3 = self.pcell("pmos", {"w": "200.0u", "l": "2.0u", "ng": 25, "m": 1, **nog})
        m4 = self.pcell("pmos", {"w": "200.0u", "l": "2.0u", "ng": 25, "m": 1, **nog})
        ploc = self.ly.cell(m3).bbox().to_dtype(self.ly.dbu)
        bb_m3, tm3 = self.place(c, m3, x, y_row)
        bb_m4, tm4 = self.place(c, m4, x, bb_m3.top + gap)
        # m3 diode: D=G=d1, S=vin. m4: D=vg, G=d1, S=vin [SCH]
        # Prior m4 hook used y_d1 as source → S shorted to d1; extract lost m3/m4 [TOOL].
        self._hook_pmos(c, vs12, m3, tm3, bb_m3, y_vin, y_d1, "d1", y_d1 + 2.0)
        self._hook_pmos(c, vs12, m4, tm4, bb_m4, y_vin, y_vg, "d1", y_d1 + 4.0)

        # Pass device mp
        x = bb_m3.right + gap
        mp = self.pcell("pmos", {"w": "200.0u", "l": "0.13u", "ng": 40, "m": 1, **nog})
        pls = self.ly.cell(mp).bbox().to_dtype(self.ly.dbu)
        bb_mp, tmp = self.place(c, mp, x, y_row + 4.0)
        self._hook_pmos(c, vs12, mp, tmp, bb_mp, y_vin, y_vout, "vg", y_vg + 6.0)

        # Feedback R + Cfb
        x = bb_mp.right + gap
        rf1 = self.pcell("rhigh", {
            "w": "0.5u", "l": RF_L, "b": 0, "Calculate": "R", "R": "200k", **nog,
        })
        rf2 = self.pcell("rhigh", {
            "w": "0.5u", "l": RF_L, "b": 0, "Calculate": "R", "R": "200k", **nog,
        })
        cfb_w = mim_side_pf(CFB_PF)
        cfb = self.pcell("cmim", {
            "w": f"{cfb_w:.3f}u", "l": f"{cfb_w:.3f}u",
            "C": f"{CFB_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        rfloc = self.ly.cell(rf1).bbox().to_dtype(self.ly.dbu)
        bb_rf1, trf1 = self.place(c, rf1, x, y_vout - rfloc.bottom)
        x = bb_rf1.right + 2.0
        bb_cfb, tcfb = self.place(c, cfb, x, y_mid - cloc.bottom)
        x = bb_cfb.right + 2.0
        bb_rf2, trf2 = self.place(c, rf2, x, y_gnd - rfloc.bottom)
        rb1a, rb1b = self._rhigh_terms(rf1, trf1)
        rb2a, rb2b = self._rhigh_terms(rf2, trf2)
        self.box_m1(c, rb1a.left, rb1a.bottom, rb1a.right, y_vout + 0.40)
        self.box_m1(c, rb1b.left, rb1b.bottom, rb1b.right, y_mid + 0.40)
        self.box_m1(c, rb2a.left, rb2a.bottom, rb2a.right, y_mid + 0.40)
        self.box_m1(c, rb2b.left, rb2b.bottom, rb2b.right, y_gnd + 0.40)
        cfb_gnd = self._place_cmim_diff(c, vs5, cfb, tcfb, "vout", "mid", y_gnd)

        # Rz + Cg
        x = bb_rf2.right + gap
        rz = self.pcell("rhigh", {
            "w": "0.5u", "l": RZ_L, "b": 0, "Calculate": "R", "R": "250", **nog,
        })
        cg_w = mim_side_pf(CG_PF)
        cg = self.pcell("cmim", {
            "w": f"{cg_w:.3f}u", "l": f"{cg_w:.3f}u",
            "C": f"{CG_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        bb_rz, trz = self.place(c, rz, x, y_vg - rfloc.bottom)
        x = bb_rz.right + 2.0
        bb_cg, tcg = self.place(c, cg, x, y_ncg - cloc.bottom)
        rza, rzb = self._rhigh_terms(rz, trz)
        self.box_m1(c, rza.left, rza.bottom, rza.right, y_vg + 0.40)
        self.box_m1(c, rzb.left, rzb.bottom, rzb.right, y_ncg + 0.40)
        cg_gnd = self._place_cmim_gnd(c, vs5, cg, tcg, "ncg", y_gnd)

        # Cout moscap array 2x5 east of amp
        x0 = bb_cg.right + 8.0
        y0 = y_row
        mos = self.pcell("moscap_n", {"w": MOS_CAP_WL, "l": MOS_CAP_WL, "m": 1, **nog})
        mcaploc = self.ly.cell(mos).bbox().to_dtype(self.ly.dbu)
        caps_bb = []
        for i in range(N_COUT):
            row, col = divmod(i, 5)
            cx = x0 + col * (mcaploc.width() + 2.0)
            cy = y0 + row * (mcaploc.height() + 2.0)
            bb, tm = self.place(c, mos, cx, cy)
            caps_bb.append(bb)
            cols = self.m1_cols(mos, tm)
            gcol = max(cols, key=lambda b: b.top)
            scol = min(cols, key=lambda b: b.bottom)
            self.box_m1(c, gcol.left, y_vout, gcol.right, gcol.top)
            self.box_m1(c, scol.left, y_gnd, scol.right, scol.bottom)
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })

        # ---- join routing: M2 horizontal, M3 vertical, per-net columns ----
        via_done = set()

        def via12_at(x, y):
            key = ("12", round(x, 3), round(y, 3))
            if key in via_done:
                return
            via_done.add(key)
            self._via12(c, vs12, x, y)

        def via23_at(x, y):
            key = ("23", round(x, 3), round(y, 3))
            if key in via_done:
                return
            via_done.add(key)
            # Via2 enclosure / M2.b: ≥0.42 µm pad half [DS HAND]
            e = 0.45
            self.box_m2(c, x - e, y - e, x + e, y + e)
            self.box_m3(c, x - e, y - e, x + e, y + e)
            self.place(c, vs23, x, y)

        def m2h(x0, y, x1, w=0.60):
            h = 0.5 * w
            self.box_m2(c, min(x0, x1) - h, y - h, max(x0, x1) + h, y + h)

        def m3v(x, y0, y1, w=0.50):
            h = 0.5 * w
            self.box_m3(c, x - h, min(y0, y1) - h, x + h, max(y0, y1) + h)

        def m3h(x0, y, x1, w=0.50):
            h = 0.5 * w
            self.box_m3(c, min(x0, x1) - h, y - h, max(x0, x1) + h, y + h)

        def m2_seg(xa, ya, xb, yb):
            self.box_m2(c, min(xa, xb) - 0.25, min(ya, yb) - 0.25,
                        max(xa, xb) + 0.25, max(ya, yb) + 0.25)

        def west_face_pin(x_col, y_pin, name, tap_x, tap_y, y_north):
            """Enable face pin: M1 west at Cont Y, M3 riser only on x_col.

            Tall M2/M3 at tap_x crossed nref0/vin/vref m3h spines [TOOL LVS].
            """
            px = x_col - 0.80
            self.pin_m1(c, px, y_pin, name)
            via12_at(px, y_pin)
            m2_seg(px, y_pin, x_col, y_pin)
            via23_at(x_col, y_pin)
            # Gate Cont → M1 only (stays below y_nref) → column → Via12/23 → M3
            self.box_m1(c, min(tap_x, x_col) - 0.30, tap_y - 0.30,
                        max(tap_x, x_col) + 0.30, tap_y + 0.30)
            via12_at(x_col, tap_y)
            via23_at(x_col, tap_y)
            m3v(x_col, min(tap_y, y_pin), max(tap_y, y_pin))

        def pmos_src_x(cid, trans):
            cols = self.m1_cols(cid, trans)
            _, sr = self._route_mos_sd(c, cols, True)
            return 0.5 * (sr[0].left + sr[-1].right)

        def pmos_drn_x(cid, trans):
            cols = self.m1_cols(cid, trans)
            dr, _ = self._route_mos_sd(c, cols, True)
            return 0.5 * (dr[0].left + dr[-1].right)

        def nmos_drn_x(cid, trans):
            cols = self.m1_cols(cid, trans)
            dr, _ = self._route_mos_sd(c, cols, True)
            return 0.5 * (dr[0].left + dr[-1].right)

        def rail_drop(tap_x, tap_y, x_col, y_rail, need12=False, east_only=True):
            """Tap → west column on M3; no long M2 hops [LVS vs split-drain straps]."""
            if need12:
                via12_at(tap_x, tap_y)
            if abs(tap_y - y_rail) > 0.05:
                m2_seg(tap_x, tap_y, tap_x, y_rail)
            self.box_m2(c, tap_x - 0.5, y_rail - 0.5, tap_x + 0.5, y_rail + 0.5)
            via23_at(tap_x, y_rail)
            if east_only:
                m3h(x_col, y_rail, tap_x)
            else:
                m3h(tap_x, y_rail, x_col)
            via23_at(x_col, y_rail)

        west = min(bb_r.left, bb_m1.left)
        x_vout = west - 1.5
        x_vin = west - 3.0
        x_gnd = west - 4.5
        x_nref_col = west - 6.0
        x_en_bpb = west - 7.5
        x_en_bp = west - 9.0
        x_d1 = bb_m3.right + 2.0
        x_vg = bb_m4.right + 2.0
        x_t = max(bb_m1.right, bb_m2.right) + 2.5

        # --- net groups: supplies → bias/ref → amp → pass → enables → Cout ---
        if do_join("gnd"):
            for gx, gy in (cref_gnd, cfb_gnd, cg_gnd):
                via23_at(gx, gy)
                m3v(gx, gy, y_gnd)
                via23_at(gx, y_gnd)
                m2h(x_gnd, y_gnd, gx)
            for row_start in (0, 5):
                row = caps_bb[row_start:row_start + 5]
                xl, xr = row[0].left, row[-1].right
                m2h(xl, y_gnd, xr)
                cx = 0.5 * (xl + xr)
                via23_at(cx, y_gnd)
                m2h(x_gnd, y_gnd, cx)
            self.pin_m1(c, x_gnd - 0.80, y_gnd + 0.20, "gnd")
            via12_at(x_gnd - 0.80, y_gnd + 0.20)
            m2_seg(x_gnd - 0.80, y_gnd + 0.20, x_gnd, y_gnd)

        if do_join("vin"):
            for cid, trans in ((mpib, tib), (m3, tm3), (m4, tm4), (mp, tmp)):
                rail_drop(pmos_src_x(cid, trans), y_vin + 0.20, x_vin, y_vin)
            nw_cx = 0.5 * (bb_m3.left + bb_mp.right)
            self._nw_vin_tap(c, bb_m3.left - 1.0, y_vin - 0.5,
                             bb_mp.right + 1.0, y_vin + 1.2)
            rail_drop(nw_cx, y_vin, x_vin, y_vin, need12=True)
            self.pin_m1(c, x_vin - 0.80, y_vin + 0.20, "vin")
            via12_at(x_vin - 0.80, y_vin + 0.20)
            m2_seg(x_vin - 0.80, y_vin + 0.20, x_vin, y_vin)

        if do_join("d1"):
            # m3 drain + m1 drain; m3/m4 gates already labeled d1
            rail_drop(pmos_drn_x(m3, tm3), y_d1 + 0.20, x_d1, y_d1)
            rail_drop(nmos_drn_x(m1, tm1), y_d1 + 0.20, x_d1, y_d1)

        if do_join("vg"):
            rail_drop(pmos_drn_x(m4, tm4), y_vg + 0.20, x_vg, y_vg)
            rail_drop(0.5 * (rza.left + rza.right), y_vg + 0.20, x_vg, y_vg)

        if do_join("t"):
            rail_drop(0.5 * (bb_m1.left + bb_m1.right), y_t + 0.20, x_t, y_t)
            rail_drop(0.5 * (bb_m2.left + bb_m2.right), y_t + 0.20, x_t, y_t)
            rail_drop(0.5 * (bb_mt.left + bb_mt.right), y_t + 0.20, x_t, y_t)

        if do_join("nref0"):
            for dx, dy in (drn_n, drn_p):
                m2_seg(dx, dy, dx, y_nref)
                via23_at(dx, y_nref)
                m3h(x_nref_col, y_nref, dx)
                via23_at(x_nref_col, y_nref)
            rx = 0.5 * (rleft.left + rleft.right)
            ry = 0.5 * (rleft.bottom + rleft.top)
            via12_at(rx, ry)
            m2_seg(rx, ry, rx, y_nref)
            via23_at(rx, y_nref)
            m3h(x_nref_col, y_nref, rx)
            via23_at(x_nref_col, y_nref)
            self.pin_m1(c, x_nref_col - 0.80, y_nref + 0.20, "nref0")
            via12_at(x_nref_col - 0.80, y_nref + 0.20)
            m2_seg(x_nref_col - 0.80, y_nref + 0.20, x_nref_col, y_nref)

        if do_join("en"):
            west_face_pin(x_en_bp, y_en_bp, "en_bp", gx_en_n, gy_en_n,
                          y_north=94.0)
            west_face_pin(x_en_bpb, y_en_bpb, "en_bpb", gx_en_p, gy_en_p,
                          y_north=98.0)

        if do_join("bias"):
            def nmos_src_x(cid, trans):
                cols = self.m1_cols(cid, trans)
                _, sr = self._route_mos_sd(c, cols, True)
                return 0.5 * (sr[0].left + sr[-1].right)

            mxs = nmos_src_x(mt, tmt)
            m2h(nmos_drn_x(mb, tmb), y_nb + 0.20, mxs)
            m2h(mxs, y_nb + 0.20, pmos_drn_x(mpib, tib))
            # TG sources (outer via only) + rref → vref M2
            for sx, sy in (src_n, src_p):
                m2_seg(sx, sy, sx, y_vref)
            rx = 0.5 * (rright.left + rright.right)
            ry = 0.5 * (rright.bottom + rright.top)
            via12_at(rx, ry)
            m2_seg(rx, ry, rx, y_vref)
            xs = min(src_n[0], src_p[0], rx)
            xe = max(src_n[0], src_p[0], rx)
            m2h(xs, y_vref, xe)

        if do_join("vout"):
            rail_drop(pmos_drn_x(mp, tmp), y_vout + 0.20, x_vout, y_vout)
            rail_drop(0.5 * (rb1a.left + rb1a.right), y_vout + 0.20, x_vout, y_vout)
            cap_cx = 0.5 * (caps_bb[0].left + caps_bb[-1].right)
            m2h(caps_bb[0].left, y_vout, caps_bb[-1].right)
            via23_at(cap_cx, y_vout)
            m3h(x_vout, y_vout, cap_cx)
            self.pin_m1(c, x_vout - 0.80, y_vout + 0.20, "vout")
            via12_at(x_vout - 0.80, y_vout + 0.20)
            m2_seg(x_vout - 0.80, y_vout + 0.20, x_vout, y_vout)

        if getattr(self, "_do_ptap", True):
            abb = c.bbox().to_dtype(self.ly.dbu)
            ox0, oy0, ox1, oy1 = self._outer_ptap_gr(
                c, abb.left, abb.bottom, abb.right, abb.top, ring=1.0, gap=1.5)
            gr_cx = ox0 + 0.50
            self.box_m1(c, ox0, y_gnd, ox0 + 1.0, y_gnd + 0.50)
            via12_at(gr_cx, y_gnd + 0.25)
            m2_seg(gr_cx, y_gnd + 0.25, gr_cx, y_gnd)
            m2h(x_gnd, y_gnd, gr_cx)
            via23_at(x_gnd, y_gnd)

        bb = c.bbox().to_dtype(self.ly.dbu)
        self.area = bb.width() * bb.height() * 1e-6
        self.say(f"vr_lo bbox {bb} area={self.area:.4f} mm2")
        return c.cell_index()

    def write_cell(self, name, cid):
        tmp = pya.Layout()
        tmp.dbu = self.ly.dbu
        tc = tmp.create_cell(name)
        tc.copy_tree(self.ly.cell(cid))
        gds = os.path.join(OUT, f"{name}.gds")
        tmp.write(gds)
        with open(gds, "rb") as fi, gzip.open(gds + ".gz", "wb") as fo:
            shutil.copyfileobj(fi, fo)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def write_spice(self):
        caps = "".join(
            f"Xxout{i} vout gnd sg13_moscap_n w={MOS_CAP_WL} l={MOS_CAP_WL} m=1\n"
            for i in range(N_COUT))
        cref_w = 5.71
        cfb_w = 8.10
        cg_w = 14.08
        text = f"""* P2.7.4 vr_lo fab netlist [SCH cout100_mos_cg300; ib->mpib]
.subckt vr_lo vin vout nref0 en_bp en_bpb gnd
Rrref nref0 vref gnd rhigh w={RREF_W} l={RREF_L} ps=0u b=0 m=1
Ccref vref gnd cap_cmim w={cref_w:.2f}u l={cref_w:.2f}u m=1
Xmn_bp nref0 en_bp vref vref sg13_lv_nmos w=10.0u l=0.13u ng=4 m=1
Xmp_bp nref0 en_bpb vref vref sg13_lv_pmos w=10.0u l=0.13u ng=4 m=1
Xmpib nb vref vin vin sg13_lv_pmos w=40.0u l=1.0u ng=4 m=1
Xmp vout vg vin vin sg13_lv_pmos w=200u l=0.13u ng=40 m=1
Rrf1 vout mid gnd rhigh w=0.5u l={RF_L} ps=0u b=0 m=1
Rrf2 mid gnd gnd rhigh w=0.5u l={RF_L} ps=0u b=0 m=1
Ccfb vout mid cap_cmim w={cfb_w:.2f}u l={cfb_w:.2f}u m=1
Xmb nb nb gnd gnd sg13_lv_nmos w=4u l=2u ng=2 m=1
Xmt t nb gnd gnd sg13_lv_nmos w=8u l=2u ng=2 m=1
Xm1 d1 mid t gnd sg13_lv_nmos w=400.0u l=2u ng=80 m=1
Xm2 vg vref t gnd sg13_lv_nmos w=400.0u l=2u ng=80 m=1
Xm3 d1 d1 vin vin sg13_lv_pmos w=200.0u l=2u ng=25 m=1
Xm4 vg d1 vin vin sg13_lv_pmos w=200.0u l=2u ng=25 m=1
Rrz vg ncg gnd rhigh w=0.5u l={RZ_L} ps=0u b=0 m=1
Ccg ncg gnd cap_cmim w={cg_w:.2f}u l={cg_w:.2f}u m=1
{caps}.ends
"""
        open(os.path.join(OUT, "vr_lo.spice"), "w").write(text)
        self.say("wrote vr_lo.spice")


def extract_rhigh_l(spice_path, which="Rrref"):
    txt = open(spice_path).read()
    for ln in txt.splitlines():
        if ln.startswith(which):
            m = re.search(r"l=([\w.]+)u", ln)
            if m:
                return m.group(1) + "u"
    return None


def main():
    b = B()
    cid = b.build_vr_lo()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo", cid)
    open(os.path.join(OUT, "summary_build.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\n")
    prove = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"), "--cell", "vr_lo"])
    fingers = subprocess.call(
        [sys.executable, os.path.join(HERE, "check_fingers.py")])
    prov = open(os.path.join(OUT, "summary_prove_vr_lo.txt"), errors="ignore").read() \
        if os.path.exists(os.path.join(OUT, "summary_prove_vr_lo.txt")) else ""
    drc_ok = "drc_clean=True" in prov
    kl_ok = "klayout=True" in prov
    ng_ok = "netgen=True" in prov
    fin_ok = open(os.path.join(OUT, "summary_finger_check.txt"), errors="ignore").read()
    f_ok = "All match: yes" in fin_ok
    render_ok = os.path.exists(os.path.join(OUT, "vr_lo.png"))

    def subckt_ports(path):
        if not path or not os.path.exists(path):
            return []
        for ln in open(path, errors="ignore"):
            s = ln.strip()
            if s.upper().startswith(".SUBCKT VR_LO"):
                toks = s.split()[2:]
                out = []
                for t in toks:
                    out.extend(t.split("|"))
                return out
        return []

    spice_ports = subckt_ports(os.path.join(OUT, "vr_lo.spice"))
    ext_path = os.path.join(OUT, "lvs_vr_lo", "vr_lo_extracted.cir")
    ext_ports = subckt_ports(ext_path)
    nd = re.search(r"non_density=\[(.*?)\]", prov)
    drc_nd = nd.group(1) if nd else "?"

    open(os.path.join(OUT, "summary_vr_lo_layout.txt"), "w").write(
        f"VR_LO layout summary [GDS]\n"
        f"gds={gds}\narea_mm2={area:.4f}\n"
        f"spice_ports={' '.join(spice_ports)}\n"
        f"extracted_ports={' '.join(ext_ports) if ext_ports else 'n/a'}\n"
        f"drc_non_density={drc_nd}\n"
        f"DRC={'PASS' if drc_ok else 'FAIL'}\n"
        f"KLayout_LVS={'PASS' if kl_ok else 'FAIL'}\n"
        f"netgen={'PASS' if ng_ok else 'FAIL'}\n"
        f"fingers={'PASS' if f_ok else 'FAIL'}\n"
        f"render={'PASS' if render_ok else 'FAIL'}\n"
        f"die_margin_check=HAND (~15.9% margin; 0.1144 mm2 vs 0.10 HAND LDO)\n"
        f"fixes=west en_bp/en_bpb; mb/mt nb; vref bus; DRC via23/M2\n"
    )
    return 0 if prove == 0 and fingers == 0 else 1


if __name__ == "__main__":
    sys.exit(main())