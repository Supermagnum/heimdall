#!/usr/bin/env python3
"""Shared leaf helpers for P2.7.5a pll_cp leaves [join rule].

Pins on M2 faces; Via12 inside clear of ring; closed p+ tap ring with gnd M1.
Imports Base from VR_LO builders (same PDK pcell / layer setup).
"""
from __future__ import annotations

import gzip
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

VR = os.path.abspath(os.path.join(HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
sys.path.insert(0, VR)
from build_vr_lo import B as VrBase  # noqa: E402
import pya  # noqa: E402


class LeafBase(VrBase):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self.log = []

    def say(self, s=""):
        print(s, flush=True)
        self.log.append(s)

    def _ptap_ring_m1(self, cell, x0, y0, x1, y1, ring=1.0, gap=3.0):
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
            if abs(c_ - a) >= abs(d - b):
                x, y = a + 0.2, 0.5 * (b + d) - 0.08
                while x < c_ - 0.3:
                    cell.shapes(self.cont).insert(
                        pya.DBox(x, y, x + 0.16, y + 0.16))
                    x += 1.0
            else:
                y, x = b + 0.2, 0.5 * (a + c_) - 0.08
                while y < d - 0.3:
                    cell.shapes(self.cont).insert(
                        pya.DBox(x, y, x + 0.16, y + 0.16))
                    y += 1.0
        return ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1

    def _gate_off_activ(self, c, gates, at, al, ar, side="west"):
        g0, g1 = gates[0], gates[-1]
        y0, y1 = at + 0.08, at + 0.55
        c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            c.shapes(self.poly).insert(
                pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
        if side == "west":
            x_g = al - 2.5
            c.shapes(self.poly).insert(
                pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
        else:
            x_g = ar + 2.5
            c.shapes(self.poly).insert(
                pya.DBox(g1.right - 0.05, y0, x_g + 0.20, y1))
        c.shapes(self.poly).insert(
            pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
        y_ct = y0 + 0.20
        c.shapes(self.cont).insert(
            pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
        self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        return x_g, y0 + 0.40

    def _nmos_hooks(self, c, vs12, cid, t):
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sstub = ab - 1.20
        for col in sr:
            self.box_m1(c, col.left, y_sstub, col.right, col.bottom + 0.05)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = 0.5 * (sr[0].left + sr[-1].right)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        y_dstub = at + 1.20
        for col in dr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_dstub + 0.40)
        self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
        dx = 0.5 * (dr[0].left + dr[-1].right)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        return {
            "sx": sx, "sy": y_sstub + 0.20,
            "dx": dx, "dy": y_dstub + 0.20,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": self.poly_gates(cid, t),
        }

    def _pmos_hooks(self, c, vs12, cid, t):
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sstub = at + 1.20
        for col in sr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_sstub + 0.40)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = 0.5 * (sr[0].left + sr[-1].right)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        y_dstub = ab - 1.20
        for col in dr:
            self.box_m1(c, col.left, y_dstub, col.right, col.bottom + 0.05)
        self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
        dx = 0.5 * (dr[0].left + dr[-1].right)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        return {
            "sx": sx, "sy": y_sstub + 0.20,
            "dx": dx, "dy": y_dstub + 0.20,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": self.poly_gates(cid, t),
        }

    def face_pin_m2(self, c, vs12, name, x, y, via_x=None, via_y=None):
        """M2 face pin; optional Via12 inside (clear of ring)."""
        if via_x is not None and via_y is not None:
            self._via12(c, vs12, via_x, via_y)
            self.box_m2(c, min(via_x, x) - 0.35, min(via_y, y) - 0.10,
                        max(via_x, x) + 0.35, max(via_y, y) + 0.40)
        self.pin_m2(c, x, y, name)
        self.faces[name] = (x, y)

    def write_cell(self, name, cid):
        gds = os.path.join(OUT, f"{name}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def write_spice_file(self, name, ports, mos_lines):
        ports_sp = " ".join(ports)
        text = (
            f"* {name} P2.7.5a leaf [SCH]\n"
            f".subckt {name} {ports_sp}\n"
            + "".join(mos_lines)
            + ".ends\n"
        )
        open(os.path.join(OUT, f"{name}.spice"), "w").write(text)
