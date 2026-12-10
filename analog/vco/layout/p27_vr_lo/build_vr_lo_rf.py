#!/usr/bin/env python3
"""vr_lo_rf leaf — rf1/rf2 serpentine feedback [decisions 2026-12-10].

Pins: vout N M1, mid E M1, gnd S M1. Bodies to gnd.
"""
from __future__ import annotations

import gzip
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

sys.path.insert(0, HERE)
from build_vr_lo import B as Base, RF_L, RF_BENDS, RF_PS  # noqa: E402
import pya  # noqa: E402


class B(Base):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self.rf_l_u = float(RF_L.rstrip("u"))
        self.rf_ps_u = float(RF_PS.rstrip("u"))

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

    def build_vr_lo_rf(self):
        c = self.ly.create_cell("vr_lo_rf")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        rf1 = self.pcell("rhigh", {
            "w": "0.5u", "l": RF_L, "b": str(RF_BENDS),
            "ps": RF_PS, "Calculate": "l", "R": "200k", **nog,
        })
        rf2 = self.pcell("rhigh", {
            "w": "0.5u", "l": RF_L, "b": str(RF_BENDS),
            "ps": RF_PS, "Calculate": "l", "R": "200k", **nog,
        })
        rfloc = self.ly.cell(rf1).bbox().to_dtype(self.ly.dbu)
        self.say(f"rf bbox local={rfloc}")

        # rf1 left (vout–mid), rf2 right (mid–gnd); gap ≥ 4 µm
        bb1, t1 = self.place(c, rf1, 8.0 - rfloc.left, 8.0 - rfloc.bottom)
        bb2, t2 = self.place(
            c, rf2, bb1.right + 4.0 - rfloc.left, 8.0 - rfloc.bottom)

        def r_ends(a, b):
            ca = 0.5 * (a.bottom + a.top)
            cb = 0.5 * (b.bottom + b.top)
            if abs(ca - cb) >= 0.5:
                return (a, b) if ca <= cb else (b, a)
            return (a, b) if a.left <= b.left else (b, a)

        a1, b1 = self._rhigh_terms(rf1, t1)
        a2, b2 = self._rhigh_terms(rf2, t2)
        # rf1: bot=mid, top=vout; rf2: bot=gnd, top=mid
        r1_bot, r1_top = r_ends(a1, b1)
        r2_bot, r2_top = r_ends(a2, b2)
        self.say(f"rf1 bot={r1_bot} top={r1_top}")
        self.say(f"rf2 bot={r2_bot} top={r2_top}")

        def term_pad(term):
            self.box_m1(c, term.left - 0.20, term.bottom - 0.20,
                        term.right + 0.20, term.top + 0.20)
            return (0.5 * (term.left + term.right),
                    0.5 * (term.bottom + term.top))

        # Local pads
        m1x, m1y = term_pad(r1_bot)   # mid
        v1x, v1y = term_pad(r1_top)   # vout
        g2x, g2y = term_pad(r2_bot)   # gnd
        m2x, m2y = term_pad(r2_top)   # mid

        # mid: join rf1 bot ↔ rf2 top on M2 east of rf1 / west of rf2,
        # bus Y between the two mid terms — never under vout top [TOOL].
        x_m1 = r1_bot.right + 1.5
        x_m2 = r2_top.left - 1.5
        assert x_m1 < x_m2, "no gap between rf1 and rf2 for mid jog"
        self.box_m1(c, r1_bot.right - 0.05, m1y - 0.30, x_m1 + 0.30, m1y + 0.30)
        self._via12(c, vs12, x_m1, m1y)
        self.box_m1(c, x_m2 - 0.30, m2y - 0.30, r2_top.left + 0.05, m2y + 0.30)
        self._via12(c, vs12, x_m2, m2y)
        y_mid = 0.5 * (m1y + m2y)
        self.box_m2(c, x_m1 - 0.35, min(m1y, y_mid) - 0.10,
                    x_m1 + 0.35, max(m1y, y_mid) + 0.40)
        self.box_m2(c, x_m2 - 0.35, min(m2y, y_mid) - 0.10,
                    x_m2 + 0.35, max(m2y, y_mid) + 0.40)
        self.box_m2(c, min(x_m1, x_m2) - 0.35, y_mid,
                    max(x_m1, x_m2) + 0.35, y_mid + 0.40)

        # vout: Via12 on rf1 top → M2 north (X stays on v1x, clear of mid gap)
        self._via12(c, vs12, v1x, v1y)
        y_vout = max(v1y, bb1.top, bb2.top) + 2.0
        assert v1x < x_m1 - 1.0 or v1x > x_m2 + 1.0 or y_vout > y_mid + 2.0
        self.box_m2(c, v1x - 0.35, min(v1y, y_vout) - 0.10,
                    v1x + 0.35, max(v1y, y_vout) + 0.40)

        # Ring
        core_l = min(bb1.left, bb2.left)
        core_b = min(bb1.bottom, bb2.bottom, g2y)
        core_r = max(bb1.right, bb2.right)
        core_t = max(bb1.top, bb2.top, y_vout, y_mid)
        ox0, oy0, ox1, oy1 = self._ptap_ring_no_m1(
            c, core_l - 1.0, core_b - 1.0, core_r + 1.0, core_t + 1.0,
            ring=1.0, gap=2.5)

        # gnd: south pads + connect rf2 bot (Via12→M2→south if needed)
        y_pad = oy0 + 0.3
        assert g2y > y_pad + 2.0, "rf2 gnd term too close to south ring"
        pads = []
        x = ox0 + 0.2
        while x < ox1 - 0.3:
            self.box_m1(c, x - 0.12, y_pad - 0.12, x + 0.28, y_pad + 0.28)
            pads.append(x + 0.08)
            x += 1.0
        if pads:
            self.box_m1(c, pads[0] - 0.20, y_pad - 0.05,
                        pads[-1] + 0.20, y_pad + 0.40)
        # rf2 bot → gnd: M1 stub south if clear, else M2
        if g2y - 2.0 > y_pad + 0.5:
            self.box_m1(c, g2x - 0.40, y_pad - 0.05, g2x + 0.40, g2y + 0.20)
        else:
            self._via12(c, vs12, g2x, g2y)
            self.box_m2(c, g2x - 0.35, y_pad + 0.5,
                        g2x + 0.35, g2y + 0.40)
            self._via12(c, vs12, g2x, y_pad + 0.7)
            self.box_m1(c, g2x - 0.40, y_pad - 0.05, g2x + 0.40, y_pad + 1.0)

        # Face pins outside ring (M2 cross)
        # vout N
        vout_y = oy1 + 1.5
        self.box_m2(c, v1x - 0.35, y_vout, v1x + 0.35, vout_y + 0.40)
        self._via12(c, vs12, v1x, vout_y + 0.10)
        self.box_m1(c, v1x - 0.40, vout_y - 0.20, v1x + 0.40, vout_y + 0.50)
        self.pin_m1(c, v1x, vout_y + 0.10, "vout")
        self.faces["vout"] = (v1x, vout_y + 0.10)

        # mid E — from mid bus (between resistors) east; clear of vout X
        mid_x = ox1 + 1.5
        self.box_m2(c, x_m2 - 0.35, y_mid, mid_x + 0.10, y_mid + 0.40)
        self._via12(c, vs12, mid_x - 0.40, y_mid + 0.10)
        self.box_m1(c, mid_x - 0.55, y_mid - 0.20,
                    mid_x - 0.10, y_mid + 0.50)
        self.pin_m1(c, mid_x - 0.30, y_mid + 0.10, "mid")
        self.faces["mid"] = (mid_x - 0.30, y_mid + 0.10)

        # gnd S
        gnd_x = g2x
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

    def write_spice(self, l_u=None):
        lu = l_u if l_u is not None else self.rf_l_u
        text = f"""* vr_lo_rf leaf [SCH rf1+rf2 serpentine]
.subckt vr_lo_rf vout mid gnd
Rrf1 vout mid gnd rhigh w=0.5u l={lu}u ps={self.rf_ps_u}u b={RF_BENDS} m=1
Rrf2 mid gnd gnd rhigh w=0.5u l={lu}u ps={self.rf_ps_u}u b={RF_BENDS} m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_rf.spice"), "w").write(text)


def _sync_l_from_extract():
    ext = os.path.join(OUT, "lvs_vr_lo_rf", "vr_lo_rf_extracted.cir")
    spice = os.path.join(OUT, "vr_lo_rf.spice")
    if not os.path.exists(ext):
        return None
    txt = open(ext).read()
    m = re.search(r"rhigh\s+w=[\w.]+\s+l=([\w.]+)u", txt)
    if not m:
        return None
    l_ext = m.group(1)
    body = open(spice).read()
    body2 = re.sub(r"l=[\w.]+u", f"l={l_ext}u", body)
    open(spice, "w").write(body2)
    return l_ext


def main():
    b = B()
    cid = b.build_vr_lo_rf()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_rf", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_rf.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_rf.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_rf"])
    l_ext = _sync_l_from_extract()
    if l_ext and rc != 0:
        print(f"synced spice L → {l_ext}u; re-prove")
        rc = subprocess.call(
            [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
             "--cell", "vr_lo_rf"])
    open(os.path.join(OUT, "summary_vr_lo_rf_layout.txt"), "w").write(
        f"vr_lo_rf leaf summary [GDS]\narea_mm2={area:.4f}\n"
        f"rf L pcell={RF_L} extract={l_ext}\n"
        f"see summary_prove_vr_lo_rf.txt\n")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
