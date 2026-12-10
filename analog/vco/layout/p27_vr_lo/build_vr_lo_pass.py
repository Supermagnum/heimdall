#!/usr/bin/env python3
"""vr_lo_pass leaf — mp PMOS with M2 face pins + p+ ring [join rule].

Pins: vin W / vout E / vg S / gnd S all M2 (Via12 inside, clear of ring).
Ring Activ/psd/Cont continuous; M1 only on the south gnd segment so S/D/gate
M1 never merges into gnd [TOOL prior gnd|vg|vin|vout short].
"""
from __future__ import annotations

import gzip
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, HERE)
from build_vr_lo import B as Base  # noqa: E402
import pya  # noqa: E402


class B(Base):
    def __init__(self):
        super().__init__()
        self.faces = {}

    def _ptap_ring_no_m1(self, cell, x0, y0, x1, y1, ring=1.0, gap=2.0):
        """p+ guard ring without M1 (Cont only). Returns outer bbox."""
        ox0, oy0 = x0 - gap - ring, y0 - gap - ring
        ox1, oy1 = x1 + gap + ring, y1 + gap + ring
        ix0, iy0 = x0 - gap, y0 - gap
        ix1, iy1 = x1 + gap, y1 + gap
        segs = (
            (ox0, oy0, ox1, iy0),  # south
            (ox0, iy1, ox1, oy1),  # north
            (ox0, iy0, ix0, iy1),  # west
            (ix1, iy0, ox1, iy1),  # east
        )
        for a, b, c_, d in segs:
            cell.shapes(self.activ).insert(pya.DBox(a, b, c_, d))
            cell.shapes(self.psd).insert(
                pya.DBox(a - 0.05, b - 0.05, c_ + 0.05, d + 0.05))
            # Cont every 1 µm along south/north (horizontal) and west/east
            if abs(c_ - a) >= abs(d - b):
                x = a + 0.2
                y = 0.5 * (b + d) - 0.08
                while x < c_ - 0.3:
                    cell.shapes(self.cont).insert(
                        pya.DBox(x, y, x + 0.16, y + 0.16))
                    x += 1.0
            else:
                y = b + 0.2
                x = 0.5 * (a + c_) - 0.08
                while y < d - 0.3:
                    cell.shapes(self.cont).insert(
                        pya.DBox(x, y, x + 0.16, y + 0.16))
                    y += 1.0
        return ox0, oy0, ox1, oy1

    def build_vr_lo_pass(self):
        c = self.ly.create_cell("vr_lo_pass")
        self._via23_pts = []
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        mp = self.pcell("pmos", {
            "w": "200.0u", "l": "0.13u", "ng": 40, "m": 1, **nog,
        })

        bb, t = self.place(c, mp, 6.0, 12.0)
        cols = self.m1_cols(mp, t)
        # Same S/D sense as flat _hook_pmos [TOOL].
        dr, sr = self._route_mos_sd(c, cols, True)
        al = self.activ_left(mp, t)
        ar = max(col.right for col in cols)
        at = self.activ_top(mp, t)
        ab = self.activ_bottom(mp, t)
        gates = self.poly_gates(mp, t)

        # Source → vin (M2 west). Solid M1 plate above Activ covering only
        # source finger tops (merged same-net → clears M1.b space) [TOOL].
        y_sstub = at + 1.20
        sx = al - 2.5
        for col in sr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_sstub + 0.40)
        # Continuous plate over source X-range only (not spanning drain gaps
        # as separate islands).
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        self.box_m1(c, sx - 0.30, y_sstub, sr[0].left + 0.05, y_sstub + 0.40)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        y_vin = y_sstub + 0.20

        # Drain → vout (M2 east). Solid M1 plate below Activ on drain fingers.
        y_dstub = ab - 1.20
        dx = ar + 2.5
        for col in dr:
            self.box_m1(c, col.left, y_dstub, col.right, col.bottom + 0.05)
        self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
        self.box_m1(c, dr[-1].right - 0.05, y_dstub, dx + 0.30, y_dstub + 0.40)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        y_vout = y_dstub + 0.20

        # Gate Cont west → Via12 → M2 south (never M1 across ring)
        g0, g1 = gates[0], gates[-1]
        y0, y1 = at + 0.08, at + 0.55
        c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            c.shapes(self.poly).insert(
                pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
        x_g = al - 5.0
        c.shapes(self.poly).insert(pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
        c.shapes(self.poly).insert(
            pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
        y_ct = y0 + 0.20
        c.shapes(self.cont).insert(
            pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
        self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        self._via12(c, vs12, x_g, y0 + 0.40)

        # Ring without M1; keep clear of S/D stubs (gap ≥ 2.5)
        ox0, oy0, ox1, oy1 = self._ptap_ring_no_m1(
            c, bb.left - 4.0, bb.bottom - 4.0, bb.right + 4.0, bb.top + 4.0,
            ring=1.0, gap=2.5)

        # NW tap east of Activ inside PMOS NW (clear of N source stub and
        # S drain stub). Prior north-of-Activ tap merged with y_sstub M1;
        # above-NW tap left body floating [TOOL].
        nw_x0 = ar + 0.8
        nw_x1 = ar + 2.0
        nw_y0 = 0.5 * (ab + at) - 0.5
        nw_y1 = nw_y0 + 1.0
        # Ensure NW covers the tap (extend from device NW)
        c.shapes(self.nw).insert(pya.DBox(
            ar - 0.5, nw_y0 - 0.3, nw_x1 + 0.3, nw_y1 + 0.3))
        self._nw_vin_tap(c, nw_x0, nw_y0, nw_x1, nw_y1)
        nwx, nwy = 0.5 * (nw_x0 + nw_x1), 0.5 * (nw_y0 + nw_y1)
        self._via12(c, vs12, nwx, nwy)
        # M2 jog north then west to vin bus (avoid drain y_vout M2)
        self.box_m2(c, nwx - 0.30, nwy, nwx + 0.30, y_vin + 0.40)
        self.box_m2(c, min(sx, nwx) - 0.30, y_vin,
                    max(sx, nwx) + 0.30, y_vin + 0.40)

        # gnd: M1 only on south ring Cont pads + south face pin
        # Isolated pads on Cont, then short spine [TOOL mn_bp pattern]
        pads = []
        x = ox0 + 0.2
        y_pad = oy0 + 0.3
        while x < ox1 - 0.3:
            self.box_m1(c, x - 0.12, y_pad - 0.12, x + 0.28, y_pad + 0.28)
            pads.append(x + 0.08)
            x += 1.0
        if pads:
            self.box_m1(c, pads[0] - 0.20, y_pad - 0.05,
                        pads[-1] + 0.20, y_pad + 0.15)

        bb_all = c.bbox().to_dtype(self.ly.dbu)

        # Face pins M2 [join rule]: Via12 clear of ring; pin_m2 at face.
        # vin W: Via12 already at sx inside; M2 to face west of ring
        vin_x = ox0 - 1.5
        self.box_m2(c, vin_x, y_vin, sx + 0.30, y_vin + 0.40)
        self.pin_m2(c, vin_x + 0.30, y_vin + 0.20, "vin")
        self.faces["vin"] = (vin_x + 0.30, y_vin + 0.20)

        # vout E: Via12 already at dx inside; M2 to face east of ring
        vout_x = ox1 + 1.5
        self.box_m2(c, dx - 0.30, y_vout, vout_x + 0.10, y_vout + 0.40)
        self.pin_m2(c, vout_x - 0.30, y_vout + 0.20, "vout")
        self.faces["vout"] = (vout_x - 0.30, y_vout + 0.20)

        # vg S: Via12 already at gate Cont inside; M2 south past ring
        vg_y = oy0 - 1.5
        self.box_m2(c, x_g - 0.30, min(y0 + 0.40, vg_y) - 0.10,
                    x_g + 0.30, max(y0 + 0.40, vg_y) + 0.40)
        self.pin_m2(c, x_g, vg_y, "vg")
        self.faces["vg"] = (x_g, vg_y)

        # gnd S: M1 stub off ring; Via12 on stub; M2 pin [amp_pair pattern]
        gnd_x = max(0.5 * (ox0 + ox1), x_g + 5.0)
        gnd_y = oy0 - 1.5
        via_y = oy0 - 0.75
        self.box_m1(c, gnd_x - 0.40, gnd_y, gnd_x + 0.40, y_pad + 0.20)
        self._via12(c, vs12, gnd_x, via_y)
        self.box_m2(c, gnd_x - 0.40, gnd_y - 0.10, gnd_x + 0.40, via_y + 0.40)
        self.pin_m2(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        self.say(f"faces={self.faces}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def write_cell(self, name, cid):
        gds = os.path.join(OUT, f"{name}.gds")
        self.ly.write(gds)
        gz = gds + ".gz"
        with open(gds, "rb") as fh, gzip.open(gz, "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def write_spice(self):
        # LVS ports match extract (gnd ring pin is layout-only for assembly;
        # unused in devices — omit from .subckt so netgen/KLayout align)
        # [TOOL disconnected pin]. W=200 combines ng=40×5u [PDK].
        # Match extract form (M-element, port order, W=200 combined) [TOOL].
        text = """* vr_lo_pass leaf [SCH mp 200/0.13 ng=40]
.subckt vr_lo_pass vg vin vout
Mmp vout vg vin vin sg13_lv_pmos w=200u l=0.13u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_pass.spice"), "w").write(text)


def main():
    b = B()
    cid = b.build_vr_lo_pass()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_pass", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_pass.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
    )
    open(os.path.join(HERE, "build_log_pass.txt"), "w").write(
        "\n".join(b.log) + "\n")
    return subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_pass"])


if __name__ == "__main__":
    raise SystemExit(main())
