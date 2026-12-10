#!/usr/bin/env python3
"""vr_lo_amp_pair — input pair m1/m2 only [decisions 2026-12-10 amp leaf].

Bottom-up step (a): pair with own p+ ring → gnd face.
Pins: mid E M1, vref E M1, d1 N M1, vg N M1, t S M1, gnd S M1.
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
        self._via23_pts = []

    def _ptap_ring_pads(self, cell, x0, y0, x1, y1, ring=1.0, gap=2.5):
        """p+ ring; M1 only on south Cont pads (no continuous M1) [TOOL]."""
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
        y_pad = oy0 + 0.3
        pads = []
        x = ox0 + 0.2
        while x < ox1 - 0.3:
            self.box_m1(cell, x - 0.12, y_pad - 0.12, x + 0.28, y_pad + 0.28)
            pads.append(x + 0.08)
            x += 1.0
        if pads:
            self.box_m1(cell, pads[0] - 0.20, y_pad - 0.05,
                        pads[-1] + 0.20, y_pad + 0.40)
        return ox0, oy0, ox1, oy1

    def build(self):
        c = self.ly.create_cell("vr_lo_amp_pair")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        gap = 8.0

        m1 = self.pcell("nmos", {
            "w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        m2 = self.pcell("nmos", {
            "w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        mloc = self.ly.cell(m1).bbox().to_dtype(self.ly.dbu)
        self.say(f"pair bbox local={mloc}")

        # Stack m1 (bot) / m2 (top); leave headroom for S below / D above
        y0 = 30.0
        x0 = 20.0
        bb_m1, tm1 = self.place(c, m1, x0 - mloc.left, y0 - mloc.bottom)
        bb_m2, tm2 = self.place(
            c, m2, x0 - mloc.left, bb_m1.top + gap - mloc.bottom)

        # Bus Y clear of Activ: source below both, drains above each device
        y_t = min(bb_m1.bottom, bb_m2.bottom) - 6.0
        y_d1 = bb_m1.top + 4.0
        y_vg = bb_m2.top + 4.0
        # Ensure d1 bus is between the two devices (in the gap), not through Activ
        y_d1 = 0.5 * (bb_m1.top + bb_m2.bottom)
        y_mid_g = y_d1 + 2.0
        y_vref_g = y_vg + 2.0

        self._hook_nmos(c, vs12, vs23, m1, tm1, bb_m1, y_t, y_d1, "mid",
                        y_mid_g)
        self._hook_nmos(c, vs12, vs23, m2, tm2, bb_m2, y_t, y_vg, "vref",
                        y_vref_g, split_drain=True)

        # Join shared source bus already on y_t via hooks
        # p+ taps under each device → later to gnd
        t1 = self._nmos_ptap_strip(c, bb_m1)
        t2 = self._nmos_ptap_strip(c, bb_m2)

        core_l = min(bb_m1.left, bb_m2.left) - 3.0
        core_b = y_t - 2.0
        core_r = max(bb_m1.right, bb_m2.right) + 3.0
        core_t = y_vg + 3.0
        ox0, oy0, ox1, oy1 = self._ptap_ring_pads(
            c, core_l, core_b, core_r, core_t)

        # Tap → south gnd M1 pads (vertical M1 only, short)
        for tx, ty in (t1, t2):
            self.box_m1(c, tx - 0.25, oy0 + 0.2, tx + 0.25, ty + 0.25)

        # Face pins outside ring
        # t S (source bus)
        t_x = 0.5 * (bb_m1.left + bb_m1.right)
        t_y = oy0 - 1.5
        self.box_m2(c, t_x - 0.35, min(y_t, t_y) - 0.10,
                    t_x + 0.35, max(y_t, t_y) + 0.40)
        self._via12(c, vs12, t_x, t_y)
        self.pin_m1(c, t_x, t_y, "t")
        self.faces["t"] = (t_x, t_y)

        # gnd S
        gnd_x = ox0 + 4.0
        gnd_y = oy0 - 1.5
        self.box_m1(c, gnd_x - 0.40, gnd_y, gnd_x + 0.40, oy0 + 0.50)
        self.pin_m1(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        # mid / vref E (gates already labeled; extend M1 east)
        east = ox1 + 2.0
        # Find gate Cont X from hook — use activ left − offset typical
        for name, yb in (("mid", y_mid_g), ("vref", y_vref_g)):
            # Gate west of activ; run M2 east above/below then drop
            gx = bb_m1.left - 5.0
            self.box_m1(c, gx - 0.30, yb - 0.30, east + 0.10, yb + 0.30)
            self.pin_m1(c, east, yb, name)
            self.faces[name] = (east, yb)

        # d1 / vg N
        for name, yb, bb in (("d1", y_d1, bb_m1), ("vg", y_vg, bb_m2)):
            nx = 0.5 * (bb.left + bb.right)
            ny = oy1 + 1.5
            self.box_m2(c, nx - 0.35, min(yb, ny) - 0.10,
                        nx + 0.35, max(yb, ny) + 0.40)
            self._via12(c, vs12, nx, ny)
            self.pin_m1(c, nx, ny, name)
            self.faces[name] = (nx, ny)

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
        # Combined W; ports alphabetical for netgen stability
        text = """* vr_lo_amp_pair [SCH m1/m2]
.subckt vr_lo_amp_pair d1 gnd mid t vg vref
Xm1 d1 mid t gnd sg13_lv_nmos w=400u l=2u ng=80 m=1
Xm2 vg vref t gnd sg13_lv_nmos w=400u l=2u ng=80 m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_amp_pair.spice"), "w").write(text)


def main():
    b = B()
    cid = b.build()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_amp_pair", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_amp_pair.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_amp_pair.txt"), "w").write(
        "\n".join(b.log) + "\n")
    # Register cell in run_drc_lvs SUB_ALIAS if needed
    return subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_amp_pair"])


if __name__ == "__main__":
    raise SystemExit(main())
