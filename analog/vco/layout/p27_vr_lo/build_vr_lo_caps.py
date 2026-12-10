#!/usr/bin/env python3
"""vr_lo_caps leaf — Cfb + Cg cmim [decisions 2026-12-10].

Pins: vout N, mid N, ncg N, gnd S. Cfb series TM1=vout M5=mid; Cg M5=gnd TM1=ncg.
"""
from __future__ import annotations

import gzip
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, HERE)
from build_vr_lo import B as Base, mim_side_pf, CFB_PF, CG_PF  # noqa: E402
import pya  # noqa: E402


class B(Base):
    def __init__(self):
        super().__init__()
        self.faces = {}

    def _ptap_ring_no_m1(self, cell, x0, y0, x1, y1, ring=1.0, gap=2.5):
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
        return ox0, oy0, ox1, oy1

    def build_vr_lo_caps(self):
        c = self.ly.create_cell("vr_lo_caps")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs5 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        nog = {"guardRingType": "none"}
        cfb_w = mim_side_pf(CFB_PF)
        cg_w = mim_side_pf(CG_PF)
        cfb = self.pcell("cmim", {
            "w": f"{cfb_w:.3f}u", "l": f"{cfb_w:.3f}u",
            "C": f"{CFB_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        cg = self.pcell("cmim", {
            "w": f"{cg_w:.3f}u", "l": f"{cg_w:.3f}u",
            "C": f"{CG_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        cloc = self.ly.cell(cfb).bbox().to_dtype(self.ly.dbu)
        gloc = self.ly.cell(cg).bbox().to_dtype(self.ly.dbu)

        # Cfb west, Cg east; gap ≥ 6 µm
        bb_f, tf = self.place(c, cfb, 10.0 - cloc.left, 14.0 - cloc.bottom)
        bb_g, tg = self.place(
            c, cg, bb_f.right + 8.0 - gloc.left, 14.0 - gloc.bottom)

        # ---- Cfb: M5=mid, TM1=vout (series) ----
        m5f, tmf = self._cmim_plates(cfb, tf)
        mx_f = 0.5 * (m5f.left + m5f.right)
        y_vs_f = m5f.bottom - 1.5
        bb_vs_f, _ = self.place(c, vs5, mx_f, y_vs_f)
        self.box_m5(c, min(bb_vs_f.left, m5f.left),
                    min(bb_vs_f.bottom, m5f.bottom) - 0.2,
                    max(bb_vs_f.right, m5f.right), m5f.bottom + 0.3)
        self.box_m1(c, bb_vs_f.left - 0.15, bb_vs_f.bottom - 0.30,
                    bb_vs_f.right + 0.15, bb_vs_f.top + 0.15)
        cx_f = 0.5 * (tmf.left + tmf.right)
        y_sig_f = tmf.bottom - 5.0
        c.shapes(self.tm1).insert(pya.DBox(
            cx_f - 1.5, y_sig_f - 1.0, cx_f + 1.5, tmf.bottom + 2.0))
        drop_vout = m5f.left - 4.0
        y_bus_n = max(bb_f.top, bb_g.top) + 3.0
        self._tm1_drop_outside_m5(
            c, vs12, m5f, (cx_f, y_sig_f), (drop_vout, y_sig_f), y_bus_n)

        # mid = Cfb M5/Via5 M1. Jog M1 east of Via5, Via12 → M2 north.
        # Do not stack Via12 on Via5 (M2 of Via5 is mid already) [TOOL].
        mid_x_via = m5f.right + 2.0
        self.box_m1(c, bb_vs_f.right - 0.10, y_vs_f - 0.30,
                    mid_x_via + 0.30, y_vs_f + 0.30)
        self._via12(c, vs12, mid_x_via, y_vs_f)
        y_mid_bus = y_bus_n - 2.0
        self.box_m2(c, mid_x_via - 0.35, min(y_vs_f, y_mid_bus) - 0.10,
                    mid_x_via + 0.35, max(y_vs_f, y_mid_bus) + 0.40)

        # ---- Cg: M5=gnd, TM1=ncg ----
        m5g, tmg = self._cmim_plates(cg, tg)
        mx_g = 0.5 * (m5g.left + m5g.right)
        y_vs_g = m5g.bottom - 1.5
        bb_vs_g, _ = self.place(c, vs5, mx_g, y_vs_g)
        self.box_m5(c, min(bb_vs_g.left, m5g.left),
                    min(bb_vs_g.bottom, m5g.bottom) - 0.2,
                    max(bb_vs_g.right, m5g.right), m5g.bottom + 0.3)
        # Oversized solid M1 over Via5 (clears M1.b vs spine) [TOOL]
        self.box_m1(c, bb_vs_g.left - 0.40, bb_vs_g.bottom - 0.40,
                    bb_vs_g.right + 0.40, bb_vs_g.top + 0.40)
        cx_g = 0.5 * (tmg.left + tmg.right)
        y_sig_g = tmg.bottom - 5.0
        c.shapes(self.tm1).insert(pya.DBox(
            cx_g - 1.5, y_sig_g - 1.0, cx_g + 1.5, tmg.bottom + 2.0))
        drop_ncg = m5g.right + 4.0
        self._tm1_drop_outside_m5(
            c, vs12, m5g, (cx_g, y_sig_g), (drop_ncg, y_sig_g), y_bus_n)

        # Ring
        core_l = min(bb_f.left, drop_vout)
        core_b = min(bb_f.bottom, bb_g.bottom, y_vs_f, y_vs_g)
        core_r = max(bb_g.right, drop_ncg)
        core_t = max(bb_f.top, bb_g.top, y_bus_n)
        ox0, oy0, ox1, oy1 = self._ptap_ring_no_m1(
            c, core_l - 1.0, core_b - 1.0, core_r + 1.0, core_t + 1.0,
            ring=1.0, gap=2.5)

        # gnd: one solid M1 over south Cont + tall plate at Cg Via5
        # (no pad islands — those notched into Via5 M1 → M1.b) [TOOL]
        y_pad = oy0 + 0.3
        assert y_vs_g > y_pad + 2.0
        self.box_m1(c, ox0 + 0.1, y_pad - 0.15, ox1 - 0.1, y_pad + 0.60)
        self.box_m1(c, mx_g - 1.00, y_pad - 0.15, mx_g + 1.00, y_vs_g + 0.50)

        # Face pins N outside ring
        pin_y = oy1 + 1.5
        # vout
        self.box_m2(c, drop_vout - 0.35, y_bus_n,
                    drop_vout + 0.35, pin_y + 0.40)
        self._via12(c, vs12, drop_vout, pin_y + 0.10)
        self.box_m1(c, drop_vout - 0.40, pin_y - 0.20,
                    drop_vout + 0.40, pin_y + 0.50)
        self.pin_m1(c, drop_vout, pin_y + 0.10, "vout")
        self.faces["vout"] = (drop_vout, pin_y + 0.10)

        # mid
        self.box_m2(c, mid_x_via - 0.35, y_mid_bus,
                    mid_x_via + 0.35, pin_y + 0.40)
        self._via12(c, vs12, mid_x_via, pin_y + 0.10)
        self.box_m1(c, mid_x_via - 0.40, pin_y - 0.20,
                    mid_x_via + 0.40, pin_y + 0.50)
        self.pin_m1(c, mid_x_via, pin_y + 0.10, "mid")
        self.faces["mid"] = (mid_x_via, pin_y + 0.10)

        # ncg
        self.box_m2(c, drop_ncg - 0.35, y_bus_n,
                    drop_ncg + 0.35, pin_y + 0.40)
        self._via12(c, vs12, drop_ncg, pin_y + 0.10)
        self.box_m1(c, drop_ncg - 0.40, pin_y - 0.20,
                    drop_ncg + 0.40, pin_y + 0.50)
        self.pin_m1(c, drop_ncg, pin_y + 0.10, "ncg")
        self.faces["ncg"] = (drop_ncg, pin_y + 0.10)

        # gnd S
        gnd_x = mx_g
        gnd_y = oy0 - 1.5
        self.box_m1(c, gnd_x - 0.50, gnd_y, gnd_x + 0.50, y_pad + 0.40)
        self.pin_m1(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        self.say(f"faces={self.faces}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def write_cell(self, name, cid):
        gds = os.path.join(OUT, f"{name}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def write_spice(self):
        # Sides from KLayout extract of Calculate:w&l [TOOL]
        text = """* vr_lo_caps leaf [SCH cfb+cg as cmim]
.subckt vr_lo_caps vout mid ncg gnd
Ccfb vout mid cap_cmim w=8.10u l=8.10u m=1
Ccg ncg gnd cap_cmim w=14.08u l=14.08u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_caps.spice"), "w").write(text)


def main():
    b = B()
    cid = b.build_vr_lo_caps()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_caps", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_caps.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_caps.txt"), "w").write(
        "\n".join(b.log) + "\n")
    return subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_caps"])


if __name__ == "__main__":
    raise SystemExit(main())
