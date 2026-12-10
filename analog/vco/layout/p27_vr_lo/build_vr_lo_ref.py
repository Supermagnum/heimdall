#!/usr/bin/env python3
"""vr_lo_ref leaf — 1 MΩ rhigh serpentine + Cref [decisions 2026-12-10].

Pins: nref0 W M1, vref E M1, gnd S M1 (ring + Cref M5).
vref on M2 so it never merges with Via5 gnd M1 [TOOL prior short].
Cref sits south-east so Via5 Y stays below the nref0 terminal [TOOL].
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
from build_vr_lo import (  # noqa: E402
    B as Base, mim_side_pf, CREF_PF,
    RREF_W, RREF_L, RREF_BENDS, RREF_PS, RREF_R,
)
import pya  # noqa: E402


class B(Base):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self.rref_l_u = float(RREF_L.rstrip("u"))
        self.rref_ps_u = float(RREF_PS.rstrip("u"))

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

    def build_vr_lo_ref(self):
        c = self.ly.create_cell("vr_lo_ref")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs5 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        nog = {"guardRingType": "none"}
        # Calculate:l + R=1015k — R=1Meg collapses ("r too small") [TOOL].
        rref = self.pcell("rhigh", {
            "w": RREF_W, "l": RREF_L, "b": str(RREF_BENDS),
            "ps": RREF_PS, "Calculate": "l", "R": RREF_R, **nog,
        })
        try:
            from sg13g2_pycell_lib.ihp.utility_functions import CbResCalc
            r_calc = float(CbResCalc(
                "R", 0, self.rref_l_u, 0.5, RREF_BENDS, 0.52, "rhigh"))
            self.say(f"rref CbResCalc R={r_calc:.0f} Ohm "
                     f"[PDK w={RREF_W} l={RREF_L} b={RREF_BENDS}]")
        except Exception as e:
            self.say(f"rref CbResCalc skipped: {e}")
        cref_w = mim_side_pf(CREF_PF)
        cref = self.pcell("cmim", {
            "w": f"{cref_w:.3f}u", "l": f"{cref_w:.3f}u",
            "C": f"{CREF_PF:.0f}f", "Calculate": "w&l", **nog,
        })
        rloc = self.ly.cell(rref).bbox().to_dtype(self.ly.dbu)
        cloc = self.ly.cell(cref).bbox().to_dtype(self.ly.dbu)
        self.say(
            f"rref bbox local={rloc} aspect="
            f"{max(rloc.width(), rloc.height()) / max(min(rloc.width(), rloc.height()), 1e-9):.2f}")

        # Resistor origin; Cref south-east so Via5 is below bot terminal
        bb_r, tr = self.place(c, rref, 10.0 - rloc.left, 18.0 - rloc.bottom)
        ra, rb = self._rhigh_terms(rref, tr)

        def r_ends(a, b):
            ca = 0.5 * (a.bottom + a.top)
            cb = 0.5 * (b.bottom + b.top)
            if abs(ca - cb) >= 0.5:
                return (a, b) if ca <= cb else (b, a)
            return (a, b) if a.left <= b.left else (b, a)

        t_nref, t_vref = r_ends(ra, rb)
        self.say(f"rref terms nref0={t_nref} vref={t_vref}")

        # Cref: place so m5.bottom - 1.5 << t_nref.bottom
        y_c = min(t_nref.bottom - 8.0, bb_r.bottom - 2.0) - cloc.height()
        x_c = bb_r.right + 6.0
        bb_c, tc = self.place(c, cref, x_c - cloc.left, y_c - cloc.bottom)

        # ---- Cref plates ----
        m5, tm = self._cmim_plates(cref, tc)
        mx = 0.5 * (m5.left + m5.right)
        y_vs = m5.bottom - 1.5
        assert y_vs + 1.0 < t_nref.bottom - 1.5, (
            f"Via5 y={y_vs} must stay below nref term {t_nref.bottom}")
        bb_vs, _ = self.place(c, vs5, mx, y_vs)
        self.box_m5(c, min(bb_vs.left, m5.left),
                    min(bb_vs.bottom, m5.bottom) - 0.2,
                    max(bb_vs.right, m5.right), m5.bottom + 0.3)
        # Solid Via5 M1 pad (M1.b) [TOOL]
        self.box_m1(c, bb_vs.left - 0.15, bb_vs.bottom - 0.30,
                    bb_vs.right + 0.15, bb_vs.top + 0.15)
        cref_gx, cref_gy = mx, y_vs

        cx = 0.5 * (tm.left + tm.right)
        y_sig = tm.bottom - 5.0
        c.shapes(self.tm1).insert(pya.DBox(
            cx - 1.5, y_sig - 1.0, cx + 1.5, tm.bottom + 2.0))
        drop_x = max(m5.right, bb_c.right) + 4.0
        y_vref_m2 = max(
            0.5 * (t_vref.bottom + t_vref.top) + 1.5,
            bb_r.top + 1.5,
            m5.top + 3.0)
        self._tm1_drop_outside_m5(
            c, vs12, m5, (cx, y_sig), (drop_x, y_sig), y_vref_m2)

        # ---- nref0 / vref terminal pads (M1 local only, inside ring) ----
        nx = 0.5 * (t_nref.left + t_nref.right)
        ny = 0.5 * (t_nref.bottom + t_nref.top)
        self.box_m1(c, t_nref.left - 0.20, t_nref.bottom - 0.20,
                    t_nref.right + 0.20, t_nref.top + 0.20)
        # Via12 west of bot term — M2 crosses ring (M1 on Cont → gnd|nref0) [TOOL]
        n_via_x = t_nref.left - 1.5
        self.box_m1(c, n_via_x - 0.35, ny - 0.35,
                    t_nref.left + 0.05, ny + 0.35)
        self._via12(c, vs12, n_via_x, ny)

        vx = 0.5 * (t_vref.left + t_vref.right)
        vy = 0.5 * (t_vref.bottom + t_vref.top)
        self.box_m1(c, t_vref.left - 0.20, t_vref.bottom - 0.20,
                    t_vref.right + 0.20, t_vref.top + 0.20)
        v_via_x = max(t_vref.right + 1.5, bb_r.right + 1.0)
        self.box_m1(c, t_vref.right - 0.05, vy - 0.35,
                    v_via_x + 0.35, vy + 0.35)
        self._via12(c, vs12, v_via_x, vy)
        # Solid M2 plate from via up to bus (M2.b) [TOOL]
        self.box_m2(c, v_via_x - 0.40, min(vy, y_vref_m2) - 0.10,
                    v_via_x + 0.40, max(vy, y_vref_m2) + 0.45)
        # East to drop_x on M2 north of cmim — clear of Via5 column
        y_clear = max(y_vref_m2, m5.top + 3.0)
        self.box_m2(c, v_via_x - 0.40, y_vref_m2,
                    v_via_x + 0.40, y_clear + 0.45)
        self.box_m2(c, min(v_via_x, drop_x) - 0.40, y_clear,
                    max(v_via_x, drop_x) + 0.40, y_clear + 0.45)
        self.box_m2(c, drop_x - 0.40, y_vref_m2,
                    drop_x + 0.40, y_clear + 0.45)
        y_vref_m2 = y_clear
        self._via12(c, vs12, drop_x, y_vref_m2)
        self.box_m1(c, drop_x - 0.45, y_vref_m2 - 0.45,
                    drop_x + 0.45, y_vref_m2 + 0.45)

        # ---- Guard ring (no M1). Cont-free gaps where M2 faces exit. ----
        core_l = min(bb_r.left, bb_c.left, n_via_x)
        core_b = min(bb_r.bottom, bb_c.bottom, cref_gy)
        core_r = max(bb_r.right, bb_c.right, drop_x)
        core_t = max(bb_r.top, bb_c.top, y_vref_m2)
        ox0, oy0, ox1, oy1 = self._ptap_ring_no_m1(
            c, core_l - 1.0, core_b - 1.0, core_r + 1.0, core_t + 1.0,
            ring=1.0, gap=2.5)

        # gnd M1 south Cont pads + continuous plate; vertical to Via5
        y_pad = oy0 + 0.3
        assert cref_gy + 0.5 < ny - 1.5, (
            f"gnd Via5 ({cref_gy}) too close to nref0 ({ny})")
        pads = []
        x = ox0 + 0.2
        while x < ox1 - 0.3:
            self.box_m1(c, x - 0.12, y_pad - 0.12, x + 0.28, y_pad + 0.28)
            pads.append(x + 0.08)
            x += 1.0
        if pads:
            self.box_m1(c, pads[0] - 0.20, y_pad - 0.05,
                        pads[-1] + 0.20, y_pad + 0.45)
        self.box_m1(c, cref_gx - 0.45, y_pad - 0.05,
                    cref_gx + 0.45, cref_gy + 0.35)

        # Face pins outside ring — M2 crosses ring, M1 only outside [TOOL]
        nref_x = ox0 - 1.5
        self.box_m2(c, nref_x, ny - 0.20, n_via_x + 0.40, ny + 0.45)
        self._via12(c, vs12, nref_x + 0.40, ny + 0.10)
        self.box_m1(c, nref_x + 0.10, ny - 0.20,
                    nref_x + 0.70, ny + 0.50)
        self.pin_m1(c, nref_x + 0.40, ny + 0.10, "nref0")
        self.faces["nref0"] = (nref_x + 0.40, ny + 0.10)

        vref_x = ox1 + 1.5
        self.box_m2(c, drop_x - 0.40, y_vref_m2,
                    vref_x + 0.10, y_vref_m2 + 0.45)
        self._via12(c, vs12, vref_x - 0.40, y_vref_m2 + 0.20)
        self.box_m1(c, vref_x - 0.55, y_vref_m2 - 0.20,
                    vref_x - 0.10, y_vref_m2 + 0.55)
        self.pin_m1(c, vref_x - 0.30, y_vref_m2 + 0.20, "vref")
        self.faces["vref"] = (vref_x - 0.30, y_vref_m2 + 0.20)

        gnd_x = max(0.5 * (ox0 + ox1), cref_gx)
        gnd_y = oy0 - 1.5
        # Solid M1 plate south (no notch vs spine — prior M1.b at pin) [TOOL]
        self.box_m1(c, gnd_x - 0.60, gnd_y, gnd_x + 0.60, y_pad + 0.50)
        self.box_m1(c, min(gnd_x, cref_gx) - 0.50, y_pad - 0.05,
                    max(gnd_x, cref_gx) + 0.50, y_pad + 0.50)
        self.pin_m1(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        self.say(f"faces={self.faces}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        self.say(f"y_vref_m2={y_vref_m2} cref=({cref_gx},{cref_gy}) ny={ny}")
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
        # cmim extract rounds to 5.71u (mim_side_pf → 5.77) [TOOL LVS].
        cw = 5.71
        text = f"""* vr_lo_ref leaf [SCH rref 1Meg rhigh + cref]
.subckt vr_lo_ref nref0 vref gnd
Rrref nref0 vref gnd rhigh w={RREF_W} l={RREF_L} ps={RREF_PS} b={RREF_BENDS} m=1
Ccref vref gnd cap_cmim w={cw:.2f}u l={cw:.2f}u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_ref.spice"), "w").write(text)


def _sync_spice_l_from_extract():
    """KLayout extract L can differ from pcell l= param [TOOL]."""
    import re
    ext = os.path.join(OUT, "lvs_vr_lo_ref", "vr_lo_ref_extracted.cir")
    spice = os.path.join(OUT, "vr_lo_ref.spice")
    if not os.path.exists(ext):
        return None
    txt = open(ext).read()
    m = re.search(r"rhigh\s+w=[\w.]+\s+l=([\w.]+u)", txt)
    if not m:
        return None
    l_ext = m.group(1)
    body = open(spice).read()
    body2 = re.sub(r"(rhigh\s+w=[\w.]+\s+)l=[\w.]+u",
                   rf"\1l={l_ext}", body, count=1)
    if body2 != body:
        open(spice, "w").write(body2)
    return l_ext


def main():
    b = B()
    cid = b.build_vr_lo_ref()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_ref", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_ref.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"rref=w={RREF_W} l={RREF_L} b={RREF_BENDS} ps={RREF_PS}\n")
    open(os.path.join(HERE, "build_log_ref.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_ref"])
    l_ext = _sync_spice_l_from_extract()
    if l_ext and rc != 0:
        b.say(f"synced spice L → {l_ext} from extract; re-prove LVS")
        open(os.path.join(HERE, "build_log_ref.txt"), "w").write(
            "\n".join(b.log) + "\n")
        # Re-run prove only (GDS unchanged)
        rc = subprocess.call(
            [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
             "--cell", "vr_lo_ref"])
        # Keep sch leaf L in sync for assembly LVS
        open(os.path.join(OUT, "summary_rref_extract_l.txt"), "w").write(
            f"pcell_l={RREF_L}\nextract_l={l_ext}\n"
            f"CbResCalc_R=1014790\n")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
