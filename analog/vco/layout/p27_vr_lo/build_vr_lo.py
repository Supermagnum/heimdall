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
# Reference filter: real 1 MΩ rhigh serpentine (d9_rc-style)
# [PDK CbResCalc ≈1.015 MΩ; decisions 2026-12-10]. Was w=5u l=10u → 2.72 kΩ.
# Calculate:l + R=1015k (R=1Meg collapses "r too small") [TOOL].
RREF_W = "0.5u"
RREF_L = "20.948u"
RREF_BENDS = 16
RREF_PS = "0.18u"
RREF_R = "1015k"
# Feedback divider: design 200 kΩ each [SCH]. Straight L=73.529 µm (b=0);
# folded b=16 segment L from CbResCalc [PDK/decisions 2026-12-10 VR_LO leaves].
# Was L=8.061u → ~419 kΩ (matched fold of wrong 154 µm straight).
RF_BENDS = 16
RF_L_STRAIGHT = 73.529  # µm, b=0 for 200 kΩ @ w=0.5 [PDK]
RF_L = "3.327u"  # b=16 → R=200.000 kΩ [PDK CbResCalc]
RF_PS = "0.18u"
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
        self.m2pin = self.ly.layer(10, 2)
        self.m2txt = self.ly.layer(10, 25)
        self.m3 = self.ly.layer(30, 0)
        self.m4 = self.ly.layer(50, 0)
        self.m4pin = self.ly.layer(50, 2)
        self.m4txt = self.ly.layer(50, 25)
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
        """gnd / ring face only [decisions 2026-12-10 amp leaves; join rule]."""
        cell.shapes(self.m1).insert(pya.DBox(x - 0.25, y - 0.25, x + 0.25, y + 0.25))
        if label:
            cell.shapes(self.m1pin).insert(pya.DBox(x - 0.2, y - 0.2, x + 0.2, y + 0.2))
            cell.shapes(self.m1txt).insert(pya.DText(name, pya.DTrans(x, y)))

    def pin_m2(self, cell, x, y, name, label=True):
        """Signal face pin on M2; Via12 must be inside the leaf, clear of the
        ring — never at this face [decisions 2026-12-10 amp leaves; join rule]."""
        cell.shapes(self.m2).insert(pya.DBox(x - 0.30, y - 0.30, x + 0.30, y + 0.30))
        if label:
            cell.shapes(self.m2pin).insert(pya.DBox(x - 0.25, y - 0.25, x + 0.25, y + 0.25))
            cell.shapes(self.m2txt).insert(pya.DText(name, pya.DTrans(x, y)))

    def pin_tm1(self, cell, x, y, name):
        cell.shapes(self.tm1).insert(pya.DBox(x - 0.8, y - 0.8, x + 0.8, y + 0.8))
        cell.shapes(self.tm1pin).insert(pya.DBox(x - 0.4, y - 0.4, x + 0.4, y + 0.4))
        cell.shapes(self.tm1txt).insert(pya.DText(name, pya.DTrans(x, y)))

    def box_m1(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m1).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m2(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m2).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m3(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m3).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def box_m4(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m4).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def pin_m4(self, cell, x, y, name, label=True):
        cell.shapes(self.m4).insert(pya.DBox(x - 0.40, y - 0.40, x + 0.40, y + 0.40))
        if label:
            cell.shapes(self.m4pin).insert(pya.DBox(x - 0.30, y - 0.30, x + 0.30, y + 0.30))
            cell.shapes(self.m4txt).insert(pya.DText(name, pya.DTrans(x, y)))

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

    def _nmos_ptap_strip(self, cell, bb, gap=2.5, w=0.8):
        """p+ strip south of an NMOS region, Cont+M1 for gnd tie [decisions].

        Gap ≥ 2.5 µm so tap M1 does not merge with S/D M1 (mn_bp S=vref
        → vref|gnd when gap was 0.6) [TOOL LVS]. Island M1 pads only on
        Cont — no continuous M1 bar under the device.

        Returns (cx, cy) of the tap metal for the gnd join.
        """
        y1 = bb.bottom - gap
        y0 = y1 - w
        x0, x1 = bb.left, bb.right
        cell.shapes(self.activ).insert(pya.DBox(x0, y0, x1, y1))
        cell.shapes(self.psd).insert(
            pya.DBox(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05))
        x = x0 + 0.2
        pads = []
        while x < x1 - 0.3:
            cell.shapes(self.cont).insert(
                pya.DBox(x, y0 + 0.2, x + 0.16, y0 + 0.36))
            # Isolated M1 pad per Cont (no bar → no S/D merge) [TOOL].
            self.box_m1(cell, x - 0.12, y0 + 0.08, x + 0.28, y0 + 0.48)
            pads.append(x + 0.08)
            x += 1.0
        if not pads:
            cx = 0.5 * (x0 + x1)
            cell.shapes(self.cont).insert(
                pya.DBox(cx - 0.08, y0 + 0.2, cx + 0.08, y0 + 0.36))
            self.box_m1(cell, cx - 0.20, y0 + 0.08, cx + 0.20, y0 + 0.48)
            pads = [cx]
        # Short M1 spine only between pads (still clear of device bb).
        self.box_m1(cell, pads[0] - 0.20, y0 + 0.18, pads[-1] + 0.20, y0 + 0.38)
        return 0.5 * (pads[0] + pads[-1]), 0.5 * (y0 + y1)

    def _nw_vin_tap(self, c, x0, y0, x1, y1):
        """n+ Cont in NW → metal shorts NW (PMOS body) to vin [PDK].

        Must use nsd (n+), not psd — p+ in NW is a junction, not a well
        short (leaf extract left body floating) [TOOL].
        """
        c.shapes(self.activ).insert(pya.DBox(x0, y0, x1, y1))
        c.shapes(self.nsd).insert(pya.DBox(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05))
        c.shapes(self.nbulay).insert(pya.DBox(x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1))
        c.shapes(self.nw).insert(pya.DBox(x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3))
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        c.shapes(self.cont).insert(pya.DBox(cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08))
        self.box_m1(c, cx - 0.20, cy - 0.20, cx + 0.20, cy + 0.20)

    def _via23_place(self, c, vs23, x, y, e=0.45, min_space=0.50):
        """Place Via2 stack once; skip if another Via2 is within min_space [V2.b].

        Do not auto-bridge near pads — that shorted en_bp|vref / gnd|vin [TOOL].
        """
        if not hasattr(self, "_via23_pts"):
            self._via23_pts = []
        for px, py in self._via23_pts:
            if abs(px - x) < min_space and abs(py - y) < min_space:
                self.box_m2(c, x - e, y - e, x + e, y + e)
                self.box_m3(c, x - e, y - e, x + e, y + e)
                return False
        self._via23_pts.append((x, y))
        self.box_m2(c, x - e, y - e, x + e, y + e)
        self.box_m3(c, x - e, y - e, x + e, y + e)
        self.place(c, vs23, x, y)
        return True

    def _via24_place(self, c, vs24, x, y, e=0.50, min_space=0.60):
        """M2→M4 via stack for parent gnd [decisions 2026-12-10 M4 gnd]."""
        if not hasattr(self, "_via24_pts"):
            self._via24_pts = []
        for px, py in self._via24_pts:
            if abs(px - x) < min_space and abs(py - y) < min_space:
                self.box_m2(c, x - e, y - e, x + e, y + e)
                self.box_m4(c, x - e, y - e, x + e, y + e)
                return False
        self._via24_pts.append((x, y))
        self.box_m2(c, x - e, y - e, x + e, y + e)
        self.box_m4(c, x - e, y - e, x + e, y + e)
        self.place(c, vs24, x, y)
        return True

    def _hook_nmos(self, c, vs12, vs23, cid, t, bb, y_src, y_drain, gate_pin,
                   gate_y, split_drain=False, gate_label=True):
        """S/D hooks. Long verticals on M3 — M1/M2 drops through rref Y
        shorted nref0|vref [TOOL]."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        ab = self.activ_bottom(cid, t)
        at = self.activ_top(cid, t)

        def via23(x, y):
            self._via23_place(c, vs23, x, y)

        def rise_m3(cx, y_dev, y_bus):
            self._via12(c, vs12, cx, y_dev)
            via23(cx, y_dev)
            self.box_m3(c, cx - 0.25, min(y_dev, y_bus) - 0.10,
                        cx + 0.25, max(y_dev, y_bus) + 0.40)
            via23(cx, y_bus)
            self.box_m2(c, cx - 0.30, y_bus - 0.30, cx + 0.30, y_bus + 0.30)

        y_sstub = ab - 0.80
        for col in sr:
            self.box_m1(c, col.left, y_sstub, col.right, col.bottom + 0.05)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        n_via = max(1, len(sr) // 8)
        for i in range(n_via):
            col = sr[i * len(sr) // n_via]
            cx = 0.5 * (col.left + col.right)
            rise_m3(cx, y_sstub + 0.20, y_src + 0.20)
        self.box_m2(c, sr[0].left, y_src, sr[-1].right, y_src + 0.40)
        if split_drain:
            n_via_d = max(1, len(dr) // 8)
            for i in range(n_via_d):
                col = dr[i * len(dr) // n_via_d]
                cx = 0.5 * (col.left + col.right)
                yv = col.top - 0.15
                self.box_m1(c, cx - 0.28, yv - 0.20, cx + 0.28, yv + 0.20)
                rise_m3(cx, yv, y_drain + 0.20)
            self.box_m2(c, dr[0].left, y_drain, dr[-1].right, y_drain + 0.40)
        else:
            y_dstub = at + 0.80
            for col in dr:
                self.box_m1(c, col.left, col.top - 0.05, col.right, y_dstub + 0.40)
            self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
            n_via_d = max(1, len(dr) // 8)
            for i in range(n_via_d):
                col = dr[i * len(dr) // n_via_d]
                cx = 0.5 * (col.left + col.right)
                rise_m3(cx, y_dstub + 0.20, y_drain + 0.20)
            self.box_m2(c, dr[0].left, y_drain, dr[-1].right, y_drain + 0.40)
        gates = self.poly_gates(cid, t)
        al = self.activ_left(cid, t)
        gxy = self._gate_west(c, gates, at, ab, al, gate_pin, gate_y,
                              label=gate_label)
        return dr, sr, gxy

    def _hook_pmos(self, c, vs12, vs23, cid, t, bb, y_vin, y_drain, gate_pin,
                   gate_y, gate_label=True):
        """PMOS S/D; vias off-Activ on remote buses (dense 0.13 µm fingers
        short S↔D via Via12 pads → vin|vout on pass) [TOOL]."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)

        def via23(x, y):
            self._via23_place(c, vs23, x, y)

        # Source: M1 north to stub, bus west of device, Via12+M3 to y_vin
        y_sstub = at + 1.20
        for col in sr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_sstub + 0.40)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = al - 2.0
        self.box_m1(c, sx - 0.30, y_sstub, sr[0].left + 0.05, y_sstub + 0.40)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        via23(sx, y_sstub + 0.20)
        # No M3 drop at sx through y_vout — vout m3h across the device
        # shorted vin|vout [TOOL]. Join routes west at y_sstub then down.
        self.box_m3(c, sx - 0.25, y_sstub, sx + 0.25, y_sstub + 0.40)
        # Drain: M1 to east stub, Via12 only east of Activ
        y_dstub = ab - 1.20 if y_drain < ab else at + 1.20
        d_col = dr[-1]
        if y_drain < ab:
            self.box_m1(c, d_col.left, y_dstub, d_col.right, d_col.bottom + 0.05)
        else:
            self.box_m1(c, d_col.left, d_col.top - 0.05, d_col.right, y_dstub + 0.40)
        dx = ar + 2.0
        self.box_m1(c, d_col.right - 0.05, y_dstub, dx + 0.30, y_dstub + 0.40)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        self.box_m2(c, dx - 0.28, min(y_dstub, y_drain) - 0.10,
                    dx + 0.28, max(y_dstub, y_drain) + 0.40)
        self.box_m2(c, dx - 0.30, y_drain, dx + 0.30, y_drain + 0.40)
        gates = self.poly_gates(cid, t)
        gxy = self._gate_west(c, gates, at, ab, al, gate_pin, gate_y,
                              label=gate_label)
        return dr, sr, gxy

    def _cmim_plates(self, cid, t):
        def lyr_boxes(layer):
            out = []
            for s in self.ly.cell(cid).shapes(layer).each():
                if s.is_box():
                    out.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
            return out

        m5 = max(lyr_boxes(self.m5),
                 key=lambda b: (b.right - b.left) * (b.top - b.bottom))
        tm = max(lyr_boxes(self.tm1),
                 key=lambda b: (b.right - b.left) * (b.top - b.bottom))
        return m5, tm

    def _place_cmim_gnd(self, c, vs5, cid, t, sig_pin, y_gnd):
        """Bottom M5→M1 gnd; signal on TM1 only (cbf/hold: no via over M5)."""
        m5, tm = self._cmim_plates(cid, t)
        mx = 0.5 * (m5.left + m5.right)
        y_vs = m5.bottom - 1.5
        bb_vs, _ = self.place(c, vs5, mx, y_vs)
        self.box_m5(c, min(bb_vs.left, m5.left),
                    min(bb_vs.bottom, m5.bottom) - 0.2,
                    max(bb_vs.right, m5.right), m5.bottom + 0.3)
        self.box_m1(c, bb_vs.left - 0.1, bb_vs.bottom - 0.3,
                    bb_vs.right + 0.1, bb_vs.top + 0.1)
        cx = 0.5 * (tm.left + tm.right)
        y_sig = tm.bottom - 5.0
        c.shapes(self.tm1).insert(pya.DBox(
            cx - 1.5, y_sig - 1.0, cx + 1.5, tm.bottom + 2.0))
        self.pin_tm1(c, cx, y_sig, sig_pin)
        return mx, y_vs, (cx, y_sig), m5

    def _place_cmim_series(self, c, vs5, cid, t, pin_bot, pin_top):
        """Series cmim: M5=pin_bot, TM1=pin_top. Top stays TM1 [cbf/hold]."""
        m5, tm = self._cmim_plates(cid, t)
        mx = 0.5 * (m5.left + m5.right)
        y_bot = m5.bottom - 1.5
        bb_vs, _ = self.place(c, vs5, mx, y_bot)
        self.box_m5(c, min(bb_vs.left, m5.left),
                    min(bb_vs.bottom, m5.bottom) - 0.2,
                    max(bb_vs.right, m5.right), m5.bottom + 0.3)
        self.box_m1(c, bb_vs.left - 0.1, bb_vs.bottom - 0.3,
                    bb_vs.right + 0.1, bb_vs.top + 0.1)
        self.pin_m1(c, mx, y_bot - 0.8, pin_bot)
        self.box_m1(c, mx - 0.30, y_bot - 1.0, mx + 0.30, y_bot + 0.2)
        cx = 0.5 * (tm.left + tm.right)
        y_top = tm.bottom - 5.0
        c.shapes(self.tm1).insert(pya.DBox(
            cx - 1.5, y_top - 1.0, cx + 1.5, tm.bottom + 2.0))
        self.pin_tm1(c, cx, y_top, pin_top)
        return (mx, y_bot), (cx, y_top), m5

    def _tm1_drop_outside_m5(self, c, vs12, m5, tm1_xy, drop_xy, y_m1_bus):
        """TM1 escape outside M5, then M2↔TM1 + Via12 to M1 [cbf/hold]."""
        vs_tm1_m2 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 1, "vn_rows": 1,
        })
        csx, csy = tm1_xy
        dx, dy = drop_xy
        # Clearance ≥ 3 µm from M5 bbox [hold / cbf].
        assert dx >= m5.right + 3.0 or dx <= m5.left - 3.0 or \
            dy >= m5.top + 3.0 or dy <= m5.bottom - 3.0, \
            f"TM1 drop ({dx},{dy}) not clear of M5 {m5}"
        c.shapes(self.tm1).insert(pya.DBox(
            min(csx, dx) - 0.90, csy - 0.90,
            max(csx, dx) + 0.90, csy + 0.90))
        c.shapes(self.tm1).insert(pya.DBox(
            dx - 0.90, min(csy, dy) - 0.50,
            dx + 0.90, max(csy, dy) + 0.50))
        self.place(c, vs_tm1_m2, dx, dy)
        self.box_m2(c, dx - 0.40, min(dy, y_m1_bus) - 0.40,
                    dx + 0.40, max(dy, y_m1_bus) + 0.40)
        self._via12(c, vs12, dx, y_m1_bus)
        self.box_m1(c, dx - 0.40, y_m1_bus - 0.40, dx + 0.40, y_m1_bus + 0.40)
        return dx, y_m1_bus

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
        self._via23_pts = []
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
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
        # Ref/TG/bias west of the input pair — pair M1/M2/M3 verticals at
        # x≈0…40 crossed rref and shorted nref0|vref [TOOL].
        x = -90.0
        # Net-group filter for join bisect [POWER_DROPS-style]: all|none|comma list
        join = os.environ.get("JOIN_GROUPS", "all").strip().lower()
        groups = set() if join in ("all", "") else (
            set() if join == "none" else {g.strip() for g in join.split(",")})

        def do_join(name):
            return join in ("all", "") or name in groups

        # Reference R + C — 1 MΩ serpentine [decisions 2026-12-10]
        rref = self.pcell("rhigh", {
            "w": RREF_W, "l": RREF_L, "b": str(RREF_BENDS),
            "ps": RREF_PS, "Calculate": "l", "R": RREF_R, **nog,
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
        cref_gx, cref_gy, cref_sig, cref_m5 = self._place_cmim_gnd(
            c, vs5, cref, tc, "vref", y_gnd)

        # TG switches — place low so Activ top stays below y_nref drain bus.
        # Gap nmos↔pmos ≥ 8 µm: pmos Cont at al−3.2 was landing on nmos
        # Activ/M1 when gap was 2 µm → en_bp|en_bpb [TOOL geometry].
        x = bb_c.right + gap + 4.0
        sw = self.pcell("nmos", {"w": "10.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})
        swp = self.pcell("pmos", {"w": "10.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})
        sloc = self.ly.cell(sw).bbox().to_dtype(self.ly.dbu)
        y_tg = 28.0  # Activ clear of y_nref=50 [TOOL]
        bb_n, tn = self.place(c, sw, x - sloc.left, y_tg - sloc.bottom)
        x = bb_n.right + 8.0
        bb_p, tp = self.place(c, swp, x - sloc.left, y_tg - sloc.bottom)
        # TG S/D: single-finger taps only (no full-width strap). Via12 off
        # Activ. Gate Cont on outer side (west of nmos / east of pmos).
        def hook_tg(cid, trans, gate_name, y_gate_pin, cont_east=False):
            cols = self.m1_cols(cid, trans)
            dr, sr = self._route_mos_sd(c, cols, True)
            at = self.activ_top(cid, trans)
            ab = self.activ_bottom(cid, trans)
            al = self.activ_left(cid, trans)
            ar = max(col.right for col in cols)
            y_sbus = ab - 1.50
            y_dbus = at + 1.50
            # Source: west-most source finger → south bus stub → via west
            s_col = sr[0]
            self.box_m1(c, s_col.left, y_sbus, s_col.right, s_col.bottom + 0.05)
            sx = al - 2.0
            self.box_m1(c, sx - 0.25, y_sbus, s_col.left + 0.05, y_sbus + 0.40)
            self._via12(c, vs12, sx, y_sbus + 0.20)
            # Drain: east-most drain finger → north stub → via east
            d_col = dr[-1]
            self.box_m1(c, d_col.left, d_col.top - 0.05, d_col.right, y_dbus + 0.40)
            dx = ar + 2.0
            self.box_m1(c, d_col.right - 0.05, y_dbus, dx + 0.25, y_dbus + 0.40)
            self._via12(c, vs12, dx, y_dbus + 0.20)
            # Gate Cont on outer face, well clear of S/D vias
            gates = self.poly_gates(cid, trans)
            g0, g1 = gates[0], gates[-1]
            y0, y1 = at + 0.08, at + 0.55
            c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
            for g in gates:
                gx = 0.5 * (g.left + g.right)
                half = 0.5 * (g.right - g.left)
                c.shapes(self.poly).insert(
                    pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
            if cont_east:
                x_g = ar + 5.0
                c.shapes(self.poly).insert(
                    pya.DBox(g1.right - 0.05, y0, x_g + 0.20, y1))
            else:
                # Further west of source via at al−2.0 — Cont M2 vs source
                # M2 to y_vref shorted en_bp|vref when all joins [TOOL].
                x_g = al - 5.0
                c.shapes(self.poly).insert(
                    pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
            c.shapes(self.poly).insert(
                pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
            y_ct = y0 + 0.20
            c.shapes(self.cont).insert(
                pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
            self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
            gxy = (x_g, y0 + 0.40)
            return dr, sr, gxy, (sx, y_sbus + 0.20), (dx, y_dbus + 0.20)
        ndr, nsr, (gx_en_n, gy_en_n), src_n, drn_n = hook_tg(
            sw, tn, "en_bp", y_en_bp, cont_east=False)
        _, _, (gx_en_p, gy_en_p), src_p, drn_p = hook_tg(
            swp, tp, "en_bpb", y_en_bpb, cont_east=True)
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
        self._hook_nmos(c, vs12, vs23, mb, tmb, bb_mb, y_nb, y_nb, "nb",
                        y_nb + 2.0)
        self._hook_nmos(c, vs12, vs23, mt, tmt, bb_mt, y_nb, y_t, "t",
                        y_t + 2.0, split_drain=True)
        _, _, (gx_vr_g, gy_vr_g) = self._hook_pmos(
            c, vs12, vs23, mpib, tib, bb_ib, y_vin, y_nb, "vref", y_vref + 4.0)

        # Input pair m1/m2
        x = 0.0
        y_row = 68.0
        m1 = self.pcell("nmos", {"w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        m2 = self.pcell("nmos", {"w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        mloc = self.ly.cell(m1).bbox().to_dtype(self.ly.dbu)
        bb_m1, tm1 = self.place(c, m1, x, y_row)
        bb_m2, tm2 = self.place(c, m2, x, bb_m1.top + gap)
        self._hook_nmos(c, vs12, vs23, m1, tm1, bb_m1, y_t, y_d1, "mid",
                        y_mid + 2.0)
        _, _, (gx_m2g, gy_m2g) = self._hook_nmos(
            c, vs12, vs23, m2, tm2, bb_m2, y_t, y_vg, "vref", y_vref + 6.0,
            split_drain=True)

        # p+ substrate taps at every NMOS region → gnd metal [decisions
        # 2026-12-10 substrate alias]. List: mn_bp, mb, mt, m1, m2.
        self._nmos_taps = [
            ("mn_bp", *self._nmos_ptap_strip(c, bb_n)),
            ("mb", *self._nmos_ptap_strip(c, bb_mb)),
            ("mt", *self._nmos_ptap_strip(c, bb_mt)),
            ("m1", *self._nmos_ptap_strip(c, bb_m1)),
            ("m2", *self._nmos_ptap_strip(c, bb_m2)),
        ]
        self.say("nmos p+ taps: " + ", ".join(
            f"{n}=({x:.1f},{y:.1f})" for n, x, y in self._nmos_taps))

        # Mirrors m3/m4
        x = bb_m1.right + gap
        m3 = self.pcell("pmos", {"w": "200.0u", "l": "2.0u", "ng": 25, "m": 1, **nog})
        m4 = self.pcell("pmos", {"w": "200.0u", "l": "2.0u", "ng": 25, "m": 1, **nog})
        ploc = self.ly.cell(m3).bbox().to_dtype(self.ly.dbu)
        bb_m3, tm3 = self.place(c, m3, x, y_row)
        bb_m4, tm4 = self.place(c, m4, x, bb_m3.top + gap)
        # m3 diode: D=G=d1, S=vin. m4: D=vg, G=d1, S=vin [SCH]
        # Prior m4 hook used y_d1 as source → S shorted to d1; extract lost m3/m4 [TOOL].
        self._hook_pmos(c, vs12, vs23, m3, tm3, bb_m3, y_vin, y_d1, "d1",
                        y_d1 + 2.0)
        self._hook_pmos(c, vs12, vs23, m4, tm4, bb_m4, y_vin, y_vg, "d1",
                        y_d1 + 4.0)

        # Pass device mp
        x = bb_m3.right + gap
        mp = self.pcell("pmos", {"w": "200.0u", "l": "0.13u", "ng": 40, "m": 1, **nog})
        pls = self.ly.cell(mp).bbox().to_dtype(self.ly.dbu)
        bb_mp, tmp = self.place(c, mp, x, y_row + 4.0)
        self._hook_pmos(c, vs12, vs23, mp, tmp, bb_mp, y_vin, y_vout, "vg",
                        y_vg + 6.0)

        # Feedback R + Cfb — folded serpentine (d9_rc); mid/vout ends local
        # so no route crosses mid/vout/gnd columns [decisions 2026-12-10].
        x = bb_mp.right + gap
        # Explicit segment L for b=16 ≈ same R as straight 154 µm [PDK probe].
        self.rf_l_u = float(RF_L.rstrip("u"))
        self.rf_ps_u = float(RF_PS.rstrip("u"))
        rf1 = self.pcell("rhigh", {
            "w": "0.5u", "l": RF_L, "b": str(RF_BENDS),
            "ps": RF_PS, "Calculate": "l", "R": "200k", **nog,
        })
        rf2 = self.pcell("rhigh", {
            "w": "0.5u", "l": RF_L, "b": str(RF_BENDS),
            "ps": RF_PS, "Calculate": "l", "R": "200k", **nog,
        })
        rfloc = self.ly.cell(rf1).bbox().to_dtype(self.ly.dbu)
        ar_rf = max(rfloc.width(), rfloc.height()) / max(
            min(rfloc.width(), rfloc.height()), 1e-9)
        try:
            from sg13g2_pycell_lib.ihp.utility_functions import CbResCalc
            r_before = float(CbResCalc(
                "R", 0, RF_L_STRAIGHT, 0.5, 0, 0.52, "rhigh"))
            r_after = float(CbResCalc(
                "R", 0, self.rf_l_u, 0.5, RF_BENDS, 0.52, "rhigh"))
            self.say(
                f"rf1/rf2 R before (b=0 L={RF_L_STRAIGHT})={r_before:.0f} Ohm "
                f"[PDK]; after (b={RF_BENDS} L={self.rf_l_u}u)={r_after:.0f} Ohm "
                f"[PDK]; dR%={(r_after - r_before) / r_before * 100:.2f}")
            self.rf_r_before = r_before
            self.rf_r_after = r_after
        except Exception as e:
            self.say(f"rf R calc skipped: {e}")
            self.rf_r_before = self.rf_r_after = None
        cfb_w = mim_side_pf(CFB_PF)
        cfb = self.pcell("cmim", {
            "w": f"{cfb_w:.3f}u", "l": f"{cfb_w:.3f}u",
            "C": f"{CFB_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        self.say(
            f"rf folded b={RF_BENDS} L={self.rf_l_u}u ps={self.rf_ps_u}u "
            f"bbox {rfloc} aspect={ar_rf:.2f}")
        # rf1: bot=mid at y_mid; top rises locally to y_vout (compact cell).
        bb_rf1, trf1 = self.place(c, rf1, x - rfloc.left, y_mid - rfloc.bottom)
        x = bb_rf1.right + 2.0
        bb_cfb, tcfb = self.place(c, cfb, x - cloc.left, y_mid - cloc.bottom)
        x = bb_cfb.right + 2.0
        # rf2: bot=gnd at y_gnd; top=mid (folded height reaches mid bus).
        bb_rf2, trf2 = self.place(c, rf2, x - rfloc.left, y_gnd - rfloc.bottom)
        rb1a, rb1b = self._rhigh_terms(rf1, trf1)
        rb2a, rb2b = self._rhigh_terms(rf2, trf2)

        def r_ends(a, b):
            ca = 0.5 * (a.bottom + a.top)
            cb = 0.5 * (b.bottom + b.top)
            return (a, b) if ca <= cb else (b, a)

        rb1_bot, rb1_top = r_ends(rb1a, rb1b)
        rb2_bot, rb2_top = r_ends(rb2a, rb2b)
        self.say(f"rf1 terms bot={rb1_bot} top={rb1_top}")
        self.say(f"rf2 terms bot={rb2_bot} top={rb2_top}")

        def rterm_via(term, y_bus, x_side=0.0):
            """Short resistor ends only (near-bus)."""
            tx = 0.5 * (term.left + term.right) + x_side
            ty = 0.5 * (term.bottom + term.top)
            self.box_m1(c, min(term.left, tx) - 0.10, ty - 0.20,
                        max(term.right, tx) + 0.10, ty + 0.20)
            self._via12(c, vs12, tx, ty)
            self.box_m2(c, tx - 0.28, min(ty, y_bus) - 0.10,
                        tx + 0.28, max(ty, y_bus) + 0.40)
            self.box_m2(c, tx - 0.30, y_bus, tx + 0.30, y_bus + 0.40)
            return tx, y_bus

        # Local ends only — no long M3 columns through foreign buses [TOOL].
        mid_rx, _ = rterm_via(rb1_bot, y_mid, x_side=-1.0)
        rf1_vout_x, _ = rterm_via(rb1_top, y_vout, x_side=+1.0)
        self._rf1_vout_x = rf1_vout_x
        mid_r2, _ = rterm_via(rb2_top, y_mid, x_side=-1.0)
        rterm_via(rb2_bot, y_gnd, x_side=+1.0)
        # Cfb series vout↔mid: M5=vout, TM1=mid [SCH]; top TM1-only [cbf].
        cfb_bot, cfb_top, cfb_m5 = self._place_cmim_series(
            c, vs5, cfb, tcfb, "vout", "mid")
        cfb_gx, cfb_gy = cfb_bot
        drop_mid_x = max(cfb_m5.right, bb_cfb.right) + 4.0
        drop_mid_y = min(cfb_top[1], cfb_m5.bottom - 4.0)
        self._tm1_drop_outside_m5(
            c, vs12, cfb_m5, cfb_top, (drop_mid_x, drop_mid_y), y_mid)
        y_mid_jog = min(y_mid, cfb_gy - 2.5)
        xs_mid = min(mid_rx, mid_r2, drop_mid_x)
        xe_mid = max(mid_rx, mid_r2, drop_mid_x)
        self.box_m2(c, mid_rx - 0.30, y_mid_jog, mid_rx + 0.30, y_mid + 0.40)
        self.box_m2(c, mid_r2 - 0.30, y_mid_jog, mid_r2 + 0.30, y_mid + 0.40)
        self.box_m2(c, drop_mid_x - 0.30, y_mid_jog,
                    drop_mid_x + 0.30, y_mid + 0.40)
        self.box_m2(c, xs_mid - 0.30, y_mid_jog, xe_mid + 0.30, y_mid_jog + 0.40)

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
        rzloc = self.ly.cell(rz).bbox().to_dtype(self.ly.dbu)
        bb_rz, trz = self.place(c, rz, x - rzloc.left, y_vg - rzloc.bottom)
        x = bb_rz.right + 2.0
        bb_cg, tcg = self.place(c, cg, x - cloc.left, y_ncg - cloc.bottom)
        rza, rzb = self._rhigh_terms(rz, trz)
        rterm_via(rza, y_vg, x_side=-1.50)
        ncg_rx, _ = rterm_via(rzb, y_ncg, x_side=+1.50)
        cg_gx, cg_gy, cg_sig, cg_m5 = self._place_cmim_gnd(
            c, vs5, cg, tcg, "ncg", y_gnd)
        drop_cg_x = max(cg_m5.right, bb_cg.right) + 4.0
        drop_cg_y = min(cg_sig[1], cg_m5.bottom - 4.0)
        self._tm1_drop_outside_m5(
            c, vs12, cg_m5, cg_sig, (drop_cg_x, drop_cg_y), y_ncg)
        y_ncg_jog = min(y_ncg, cg_gy - 2.5)
        self.box_m2(c, ncg_rx - 0.30, y_ncg_jog, ncg_rx + 0.30, y_ncg + 0.40)
        self.box_m2(c, drop_cg_x - 0.30, y_ncg_jog,
                    drop_cg_x + 0.30, y_ncg + 0.40)
        self.box_m2(c, min(ncg_rx, drop_cg_x) - 0.30, y_ncg_jog,
                    max(ncg_rx, drop_cg_x) + 0.30, y_ncg_jog + 0.40)

        # Cout leaf east of Cg: vout face ↔ vout spine, gnd face ↔ gnd rail
        # by gap stubs only [decisions 2026-12-10].
        from build_vr_lo_cout import B as CoutB
        cb = CoutB()
        # Build leaf into a throwaway layout, then copy_tree into ours.
        cout_cid_tmp = cb.build_vr_lo_cout()
        cout_src = cb.ly.cell(cout_cid_tmp)
        cout_cell = self.ly.create_cell("vr_lo_cout")
        cout_cell.copy_tree(cout_src)
        cloc = cout_cell.bbox().to_dtype(self.ly.dbu)
        fv = cb.faces["vout"]
        fg = cb.faces["gnd"]
        # Place so gnd face sits just above y_gnd; leaf east of Cg.
        x0 = bb_cg.right + 8.0
        # Map leaf local (fg) → (x0 - cloc.left + fg[0] offset via place origin)
        # place(x,y) puts cell origin at (x,y); local p → (x,y)+p.
        # Want fg_y + y_place ≈ y_gnd + 1.5 (stub gap).
        y_place = (y_gnd + 1.5) - fg[1]
        x_place = x0 - cloc.left
        bb_cout, _tc = self.place(c, cout_cell.cell_index(), x_place, y_place)
        self._cout_bb = bb_cout
        self._cout_vout = (x_place + fv[0], y_place + fv[1])
        self._cout_gnd = (x_place + fg[0], y_place + fg[1])
        caps_bb = [bb_cout]
        caps_term = []
        self._caps_term = caps_term
        self._caps_bb = caps_bb
        self.say(
            f"cout leaf at bbox={bb_cout} "
            f"vout_face={self._cout_vout} gnd_face={self._cout_gnd}")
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
            # Shared min-space dedup with hooks [TOOL V2.b].
            self._via23_place(c, vs23, x, y)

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
            # Half-width 0.45 merges pin Via12 pads into via23 e=0.45
            # (0.25 left 0.01 µm M2.b notches) [TOOL DRC].
            self.box_m2(c, min(xa, xb) - 0.45, min(ya, yb) - 0.45,
                        max(xa, xb) + 0.45, max(ya, yb) + 0.45)

        def west_face_pin(x_col, y_pin, name, tap_x, tap_y, y_north):
            """Enable face pin: Cont rise jogs M3 across y_vref only.

            M1/M3 horizontal at Cont Y from pmos Cont crossed nmos Cont →
            en_bp|en_bpb [TOOL bisect]. Full Cont M2 through y_vref →
            en_bp|vref [TOOL]; full Cont M3 through y_vin → en|vin [TOOL].
            """
            px = x_col - 0.80
            self.pin_m1(c, px, y_pin, name)
            via12_at(px, y_pin)
            m2_seg(px, y_pin, x_col, y_pin)
            via23_at(x_col, y_pin)
            self.box_m1(c, tap_x - 0.30, tap_y - 0.30, tap_x + 0.30, tap_y + 0.30)
            via12_at(tap_x, tap_y)
            y_lo = y_vref - 2.0
            y_hi = y_vref + 2.0
            m2_seg(tap_x, tap_y, tap_x, y_lo)
            via23_at(tap_x, y_lo)
            m3v(tap_x, y_lo, y_hi)
            via23_at(tap_x, y_hi)
            m2_seg(tap_x, y_hi, tap_x, y_pin)
            via23_at(tap_x, y_pin)
            m3h(tap_x, y_pin, x_col)
            via23_at(x_col, y_pin)

        def pmos_src_x(cid, trans):
            # Match _hook_pmos west source via (al − 2.0)
            cols = self.m1_cols(cid, trans)
            al = self.activ_left(cid, trans)
            return al - 2.0

        def pmos_drn_x(cid, trans):
            cols = self.m1_cols(cid, trans)
            ar = max(col.right for col in cols)
            return ar + 2.0

        def nmos_drn_x(cid, trans):
            cols = self.m1_cols(cid, trans)
            ar = max(col.right for col in cols)
            return ar + 2.0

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
        # Vin/vout columns ≥ 4 µm apart — 1.5 µm let via23/M3 merge
        # → vin|vout when both joins run [TOOL].
        x_vout = west - 1.5
        x_vin = west - 6.0
        x_gnd = west - 8.0
        x_nref_col = west - 10.0
        x_en_bpb = west - 12.0
        x_en_bp = west - 14.0
        x_d1 = bb_m3.right + 2.0
        x_vg = bb_m4.right + 2.0
        x_t = max(bb_m1.right, bb_m2.right) + 2.5

        # --- net groups: supplies → bias/ref → amp → pass → enables → Cout ---
        if do_join("gnd"):
            # Cfb is series (no gnd plate) — only cref + Cg bottoms [SCH].
            # GND_BISECT=cref|cg|caps|pin|ptap|all — gnd|mid hunt [TOOL].
            gb = os.environ.get("GND_BISECT", "all").strip().lower()
            gparts = ({"cref", "cg", "cout", "nmos_taps", "pin", "ptap"}
                      if gb in ("all", "")
                      else {p.strip() for p in gb.split(",")})
            # gnd taps: M3 only between columns — long M2h at y_gnd crossed
            # rf2 mid/gnd vias → gnd|mid [TOOL GND_BISECT=cg,caps].
            if "cref" in gparts:
                # vs5 at (cref_gx, cref_gy) already has Via2; do not stack
                # another via23 on the same point (V2.b) [TOOL DRC].
                self.box_m3(c, cref_gx - 0.45, cref_gy - 0.45,
                            cref_gx + 0.45, cref_gy + 0.45)
                m3v(cref_gx, cref_gy, y_gnd)
                via23_at(cref_gx, y_gnd)
                m3h(x_gnd, y_gnd, cref_gx)
                via23_at(x_gnd, y_gnd)
            if "cg" in gparts:
                # vs5 already owns Via2 at (cg_gx, cg_gy) [TOOL DRC].
                self.box_m3(c, cg_gx - 0.45, cg_gy - 0.45,
                            cg_gx + 0.45, cg_gy + 0.45)
                m3v(cg_gx, cg_gy, y_gnd)
                via23_at(cg_gx, y_gnd)
                m3h(x_gnd, y_gnd, cg_gx)
                via23_at(x_gnd, y_gnd)
            if "cout" in gparts or "caps" in gparts:
                # Gap stub only: M1 off the leaf gnd face, Via12/23 outside
                # the leaf bbox; fat M2/M3 covers via23 e=0.45 pads [DRC].
                # Stub ≥ 2.5 µm from column so 2×0.45 pads leave ≥0.21 M2.b
                # (1.0 µm left a 0.10 µm notch) [TOOL].
                gx, gy = self._cout_gnd
                x_stub = min(self._cout_bb.left - 2.5, x_gnd - 1.2)
                self.box_m1(c, x_stub - 0.30, gy - 0.30, gx + 0.30, gy + 0.30)
                via12_at(x_stub, gy)
                via23_at(x_stub, gy)
                # Bridge M2 between stub pad and gnd-column pad [M2.b].
                self.box_m2(c, min(x_stub, x_gnd) - 0.50, gy - 0.50,
                            max(x_stub, x_gnd) + 0.50, gy + 0.50)
                self.box_m2(c, x_stub - 0.50, min(gy, y_gnd) - 0.50,
                            x_stub + 0.50, max(gy, y_gnd) + 0.50)
                self.box_m3(c, x_stub - 0.50, min(gy, y_gnd) - 0.50,
                            x_stub + 0.50, max(gy, y_gnd) + 0.50)
                via23_at(x_stub, y_gnd)
                self.box_m2(c, min(x_gnd, x_stub) - 0.50, y_gnd - 0.50,
                            max(x_gnd, x_stub) + 0.50, y_gnd + 0.50)
                self.box_m3(c, min(x_gnd, x_stub) - 0.50, y_gnd - 0.50,
                            max(x_gnd, x_stub) + 0.50, y_gnd + 0.50)
                via23_at(x_gnd, y_gnd)
            if "nmos_taps" in gparts:
                # Metal joins for mt/m1/m2 shorted gnd|vin [TOOL LVS bisect].
                # Keep Cont+M1 islands on every strip (audit); only mn_bp
                # (S=vref) gets an M1 west jog to the gnd column. mb/mt/m1/m2
                # rely on p+ → outer ring soft-connect + local Cont+M1.
                for _name, tx, ty in getattr(self, "_nmos_taps", []):
                    if _name != "mn_bp":
                        continue
                    via12_at(tx, ty)
                    self.box_m1(c, min(tx, x_gnd) - 0.25, ty - 0.25,
                                max(tx, x_gnd) + 0.25, ty + 0.25)
                    via12_at(x_gnd, ty)
                    via23_at(x_gnd, ty)
                    m3v(x_gnd, ty, y_gnd)
                    via23_at(x_gnd, y_gnd)
            if "pin" in gparts:
                self.pin_m1(c, x_gnd - 0.80, y_gnd + 0.20, "gnd")
                via12_at(x_gnd - 0.80, y_gnd + 0.20)
                m2_seg(x_gnd - 0.80, y_gnd + 0.20, x_gnd, y_gnd)
            self._do_ptap = "ptap" in gparts

        if do_join("vin"):
            # Sources sit on M3 at Activ-top stub; run west at stub Y then
            # down the vin column (avoids crossing vout m3h) [TOOL].
            # VIN_BISECT=devs|nw|pin|all — gnd|en|vin hunt [TOOL].
            vb = os.environ.get("VIN_BISECT", "all").strip().lower()
            vparts = ({"devs", "nw", "pin"} if vb in ("all", "")
                      else {p.strip() for p in vb.split(",")})
            if "devs" in vparts:
                # Drop at each source to y_vin, then west on y_vin only.
                # Prior: m3h at Activ-top stub Y (~91) crossed en_bp/en_bpb
                # face routes at y=86/90 → en_bp|en_bpb|gnd|vin [TOOL VIN_BISECT=devs].
                for cid, trans in ((mpib, tib), (m3, tm3), (m4, tm4), (mp, tmp)):
                    at_ = self.activ_top(cid, trans)
                    y_stub = at_ + 1.40
                    sx = pmos_src_x(cid, trans)
                    via23_at(sx, y_stub)
                    m3v(sx, y_stub, y_vin)
                    via23_at(sx, y_vin)
                    m3h(sx, y_vin, x_vin)
                via23_at(x_vin, y_vin)
            if "nw" in vparts:
                nw_cx = 0.5 * (bb_m3.left + bb_m4.right)
                self._nw_vin_tap(c, bb_m3.left - 1.0, y_vin - 0.5,
                                 bb_m4.right + 1.0, y_vin + 1.2)
                rail_drop(nw_cx, y_vin, x_vin, y_vin, need12=True)
            if "pin" in vparts:
                self.pin_m1(c, x_vin - 0.80, y_vin + 0.20, "vin")
                via12_at(x_vin - 0.80, y_vin + 0.20)
                m2_seg(x_vin - 0.80, y_vin + 0.20, x_vin, y_vin)
                via23_at(x_vin, y_vin)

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
            # Drain rises on M3 from the bus via — M2 up to y_nref crossed
            # the y_vref source M2h → nref0|vref [TOOL].
            for dx, dy in (drn_n, drn_p):
                via23_at(dx, dy)
                m3v(dx, dy, y_nref)
                m3h(x_nref_col, y_nref, dx)
                via23_at(x_nref_col, y_nref)
            # rref bottom: rise on west X — same-X rise with vref end
            # shorted both rhigh terminals → nref0|vref [TOOL].
            rx = 0.5 * (rleft.left + rleft.right)
            ry = 0.5 * (rleft.bottom + rleft.top)
            rx_n = rleft.left - 1.20
            via12_at(rx, ry)
            m2_seg(rx, ry, rx_n, ry)
            m2_seg(rx_n, ry, rx_n, y_nref)
            via23_at(rx_n, y_nref)
            m3h(x_nref_col, y_nref, rx_n)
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
            # TG sources (remote bus via) + rref top → vref M2
            for sx, sy in (src_n, src_p):
                m2_seg(sx, sy, sx, y_vref)
            rx = 0.5 * (rright.left + rright.right)
            ry = 0.5 * (rright.bottom + rright.top)
            rx_v = rright.right + 1.20
            via12_at(rx, ry)
            m2_seg(rx, ry, rx_v, ry)
            m2_seg(rx_v, ry, rx_v, y_vref)
            # cref TM1 → drop outside M5 (never M1↔TM1 through plate) [cbf].
            # Do not M2h through cref_gx — vs5 M2 is gnd → vref|gnd [TOOL].
            drop_x = max(cref_m5.right, bb_c.right) + 4.0
            drop_y = min(cref_sig[1], cref_m5.bottom - 4.0)
            self._tm1_drop_outside_m5(
                c, vs12, cref_m5, cref_sig, (drop_x, drop_y), y_vref)
            via12_at(drop_x, y_vref)
            xs = min(src_n[0], src_p[0], rx_v)
            xe = max(src_n[0], src_p[0], rx_v)
            m2h(xs, y_vref, xe)
            # South jog under gnd vs5, then east to TM1 drop.
            y_vref_jog = min(y_vref, cref_gy - 2.5)
            x_west = min(xe, cref_m5.left - 3.0)
            m2_seg(x_west, y_vref, x_west, y_vref_jog)
            m2h(x_west, y_vref_jog, drop_x)
            m2_seg(drop_x, y_vref_jog, drop_x, y_vref)
            # M2.b west notches (~-67.2): do not paint a fill that crosses
            # en_bp↔vref (bisect B → en_bp|vref) [TOOL LVS]. Widen the
            # existing m2_seg paths instead via half-width already 0.45.

        if do_join("vout"):
            # East-side vout spine — west m3h crossed vin M3 risers → vin|vout
            # [TOOL]. Keep all vout taps east of the pass device.
            # VOUT_BISECT=pass|rf1|cfb|caps|pin|all for mid|vout hunt.
            vb = os.environ.get("VOUT_BISECT", "all").strip().lower()
            vparts = ({"pass", "rf1", "cfb", "cout", "pin"} if vb in ("all", "")
                      else {p.strip() for p in vb.split(",")})
            x_vout_e = max(bb_mp.right, bb_cg.right, caps_bb[-1].right) + 3.0
            if "pass" in vparts:
                dx = pmos_drn_x(mp, tmp)
                via23_at(dx, y_vout + 0.20)
                m3h(dx, y_vout, x_vout_e)
                via23_at(x_vout_e, y_vout)
            if "rf1" in vparts:
                # Folded rf1 top already on y_vout M2 locally — join spine.
                via23_at(self._rf1_vout_x, y_vout)
                m3h(self._rf1_vout_x, y_vout, x_vout_e)
                via23_at(x_vout_e, y_vout)
            if "cfb" in vparts:
                # Cfb M5=vout: M1 east under plate, M3 rise east of mid drop.
                cfb_tap_y = cfb_gy - 0.8
                cfb_east = max(cfb_m5.right, bb_cfb.right) + 8.0
                self.box_m1(c, min(cfb_gx, cfb_east) - 0.20, cfb_tap_y - 0.20,
                            max(cfb_gx, cfb_east) + 0.20, cfb_tap_y + 0.20)
                via12_at(cfb_east, cfb_tap_y)
                via23_at(cfb_east, cfb_tap_y)
                m3v(cfb_east, cfb_tap_y, y_vout)
                via23_at(cfb_east, y_vout)
                m3h(cfb_east, y_vout, x_vout_e)
            if "cout" in vparts or "caps" in vparts:
                # Gap stub only: M1 off the leaf vout face, Via12/23 outside
                # the leaf bbox; fat M2/M3 covers via23 e=0.45 pads [DRC].
                # Stub ≥ 2.5 µm from x_vout_e so pads merge or clear M2.b
                # (prior +2.0 left 0.10 µm notch at 547.2) [TOOL].
                vx, vy = self._cout_vout
                x_stub = max(self._cout_bb.right + 2.5, x_vout_e + 1.2)
                self.box_m1(c, vx - 0.30, vy - 0.30, x_stub + 0.30, vy + 0.30)
                via12_at(x_stub, vy)
                via23_at(x_stub, vy)
                # Continuous M2+M3 between stub and spine [M2.b].
                self.box_m2(c, min(x_stub, x_vout_e) - 0.50, vy - 0.50,
                            max(x_stub, x_vout_e) + 0.50, vy + 0.50)
                self.box_m3(c, min(x_stub, x_vout_e) - 0.50, vy - 0.50,
                            max(x_stub, x_vout_e) + 0.50, vy + 0.50)
                via23_at(x_vout_e, vy)
                self.box_m2(c, x_vout_e - 0.50, min(vy, y_vout) - 0.50,
                            x_vout_e + 0.50, max(vy, y_vout) + 0.50)
                self.box_m3(c, x_vout_e - 0.50, min(vy, y_vout) - 0.50,
                            x_vout_e + 0.50, max(vy, y_vout) + 0.50)
                via23_at(x_vout_e, y_vout)
            if "pin" in vparts:
                self.pin_m1(c, x_vout_e + 0.80, y_vout + 0.20, "vout")
                via12_at(x_vout_e + 0.80, y_vout + 0.20)
                m2_seg(x_vout_e + 0.80, y_vout + 0.20, x_vout_e, y_vout)
                via23_at(x_vout_e, y_vout)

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
        # C-element for KLayout moscap reader; netgen rewrites C→X [PDK].
        caps = "".join(
            f"Cxout{i} vout gnd sg13_moscap_n w={MOS_CAP_WL} l={MOS_CAP_WL} m=1\n"
            for i in range(N_COUT))
        cref_w = 5.71
        cfb_w = 8.10
        cg_w = 14.08
        text = f"""* P2.7.4 vr_lo fab netlist [SCH cout100_mos_cg300; ib->mpib]
.subckt vr_lo vin vout nref0 en_bp en_bpb gnd
Rrref nref0 vref gnd rhigh w={RREF_W} l={RREF_L} ps={RREF_PS} b={RREF_BENDS} m=1
Ccref vref gnd cap_cmim w={cref_w:.2f}u l={cref_w:.2f}u m=1
Xmn_bp nref0 en_bp vref vref sg13_lv_nmos w=10.0u l=0.13u ng=4 m=1
Xmp_bp nref0 en_bpb vref vref sg13_lv_pmos w=10.0u l=0.13u ng=4 m=1
Xmpib nb vref vin vin sg13_lv_pmos w=40.0u l=1.0u ng=4 m=1
Xmp vout vg vin vin sg13_lv_pmos w=200u l=0.13u ng=40 m=1
Rrf1 vout mid gnd rhigh w=0.5u l={getattr(self, "rf_l_u", 8.061)}u ps={getattr(self, "rf_ps_u", 0.18)}u b={RF_BENDS} m=1
Rrf2 mid gnd gnd rhigh w=0.5u l={getattr(self, "rf_l_u", 8.061)}u ps={getattr(self, "rf_ps_u", 0.18)}u b={RF_BENDS} m=1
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