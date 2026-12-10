#!/usr/bin/env python3
"""vr_lo_amp_loads — PMOS mirrors m3/m4 [decisions 2026-12-10 amp leaves; join rule].

Side-by-side m3|m4. Separated drain pins. Gate Cont off Activ. Closed p+ tap
ring with gnd M1 on the ring only; NW body tied to vin in metal.

Pins (all M2 at face; Via12 inside clear of ring): vin W, d1 S, vg S, gnd S.
SCH: m3 (d1 d1 vin vin); m4 (vg d1 vin vin).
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

    def _ptap_ring_m1(self, cell, x0, y0, x1, y1, ring=1.0, gap=3.0):
        """Closed p+ ring; Cont+M1 on the ring only (not into core) [decisions]."""
        ox0, oy0 = x0 - gap - ring, y0 - gap - ring
        ox1, oy1 = x1 + gap + ring, y1 + gap + ring
        ix0, iy0 = x0 - gap, y0 - gap
        ix1, iy1 = x1 + gap, y1 + gap
        segs = (
            (ox0, oy0, ox1, iy0),
            (ox0, iy1, ox1, oy1),
            (ox0, iy0, ix0, iy1),
            (ix1, iy0, ox1, iy1),
        )
        for a, b, c_, d in segs:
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
        return ox0, oy0, ox1, oy1

    def _gate_off_activ(self, c, gates, at, al, ar, side="west"):
        """Poly strap + Cont off Activ; returns (gx, gy) Cont centre [DS]."""
        g0, g1 = gates[0], gates[-1]
        y0, y1 = at + 0.08, at + 0.55
        c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            c.shapes(self.poly).insert(
                pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
        if side == "west":
            x_g = al - 3.2
            c.shapes(self.poly).insert(
                pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
        else:
            x_g = ar + 3.2
            c.shapes(self.poly).insert(
                pya.DBox(g1.right - 0.05, y0, x_g + 0.20, y1))
        c.shapes(self.poly).insert(
            pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
        y_ct = y0 + 0.20
        c.shapes(self.cont).insert(
            pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
        self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        return x_g, y0 + 0.40

    def _pmos_hooks(self, c, vs12, cid, t):
        """PMOS: source north → vin; drain south. Same sense as pass [TOOL]."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        # Source north of Activ
        y_sstub = at + 1.20
        for col in sr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_sstub + 0.40)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = 0.5 * (sr[0].left + sr[-1].right)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        # Drain south of Activ
        y_dstub = ab - 1.20
        for col in dr:
            self.box_m1(c, col.left, y_dstub, col.right, col.bottom + 0.05)
        self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
        dx = 0.5 * (dr[0].left + dr[-1].right)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        gates = self.poly_gates(cid, t)
        return {
            "sx": sx, "sy": y_sstub + 0.20,
            "dx": dx, "dy": y_dstub + 0.20,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": gates, "sr": sr, "dr": dr,
        }

    def build(self):
        c = self.ly.create_cell("vr_lo_amp_loads")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        gap_dev = 10.0

        m3 = self.pcell("pmos", {
            "w": "200.0u", "l": "2.0u", "ng": 25, "m": 1, **nog})
        m4 = self.pcell("pmos", {
            "w": "200.0u", "l": "2.0u", "ng": 25, "m": 1, **nog})
        ploc = self.ly.cell(m3).bbox().to_dtype(self.ly.dbu)
        self.say(f"loads bbox local={ploc}")

        y_place = 40.0
        x_place = 40.0
        bb_m3, tm3 = self.place(
            c, m3, x_place - ploc.left, y_place - ploc.bottom)
        bb_m4, tm4 = self.place(
            c, m4, bb_m3.right + gap_dev - ploc.left, y_place - ploc.bottom)

        h3 = self._pmos_hooks(c, vs12, m3, tm3)
        h4 = self._pmos_hooks(c, vs12, m4, tm4)

        # Gates off Activ: m3 west; m4 west into the inter-device gap so the
        # d1 join never reaches the vg drain column [TOOL d1|vg risk].
        gx_d1, gy_d1 = self._gate_off_activ(
            c, h3["gates"], h3["at"], h3["al"], h3["ar"], side="west")
        gx_m4, gy_m4 = self._gate_off_activ(
            c, h4["gates"], h4["at"], h4["al"], h4["ar"], side="west")

        # Shared source (vin) bus on M2 north of both
        y_vin = max(h3["sy"], h4["sy"]) + 2.0
        self.box_m2(c, h3["sx"] - 0.35, min(h3["sy"], y_vin) - 0.10,
                    h3["sx"] + 0.35, max(h3["sy"], y_vin) + 0.40)
        self.box_m2(c, h4["sx"] - 0.35, min(h4["sy"], y_vin) - 0.10,
                    h4["sx"] + 0.35, max(h4["sy"], y_vin) + 0.40)
        self.box_m2(c, min(h3["sx"], h4["sx"]) - 0.35, y_vin,
                    max(h3["sx"], h4["sx"]) + 0.35, y_vin + 0.40)

        # Drain buses south — separate X for d1 (m3) and vg (m4)
        y_ds = min(h3["dy"], h4["dy"]) - 2.0
        self.box_m2(c, h3["dx"] - 0.35, min(h3["dy"], y_ds) - 0.10,
                    h3["dx"] + 0.35, max(h3["dy"], y_ds) + 0.40)
        self.box_m2(c, h4["dx"] - 0.35, min(h4["dy"], y_ds) - 0.10,
                    h4["dx"] + 0.35, max(h4["dy"], y_ds) + 0.40)

        # d1 diode + m4 gate: drop Conts SOUTH (not north — that shorted
        # d1|vin on the source risers). Join only up to the gap / m3 drain;
        # never span onto h4["dx"] (vg) [TOOL].
        self._via12(c, vs12, gx_d1, gy_d1)
        self.box_m2(c, gx_d1 - 0.35, min(gy_d1, y_ds) - 0.10,
                    gx_d1 + 0.35, max(gy_d1, y_ds) + 0.40)
        self._via12(c, vs12, gx_m4, gy_m4)
        self.box_m2(c, gx_m4 - 0.35, min(gy_m4, y_ds) - 0.10,
                    gx_m4 + 0.35, max(gy_m4, y_ds) + 0.40)
        d1_bus_r = max(h3["dx"], gx_m4)
        assert d1_bus_r < h4["dx"] - 2.0, "d1 bus must clear vg drain"
        self.box_m2(c, min(gx_d1, h3["dx"]) - 0.35, y_ds,
                    d1_bus_r + 0.35, y_ds + 0.40)

        # NW body taps → vin (east of each device Activ) [pass pattern]
        for h, bb in ((h3, bb_m3), (h4, bb_m4)):
            nw_x0 = h["ar"] + 0.8
            nw_x1 = h["ar"] + 2.0
            nw_y0 = 0.5 * (h["ab"] + h["at"]) - 0.5
            nw_y1 = nw_y0 + 1.0
            c.shapes(self.nw).insert(pya.DBox(
                h["ar"] - 0.5, nw_y0 - 0.3, nw_x1 + 0.3, nw_y1 + 0.3))
            self._nw_vin_tap(c, nw_x0, nw_y0, nw_x1, nw_y1)
            nwx = 0.5 * (nw_x0 + nw_x1)
            nwy = 0.5 * (nw_y0 + nw_y1)
            self._via12(c, vs12, nwx, nwy)
            self.box_m2(c, nwx - 0.30, nwy, nwx + 0.30, y_vin + 0.40)
            self.box_m2(c, min(h["sx"], nwx) - 0.30, y_vin,
                        max(h["sx"], nwx) + 0.30, y_vin + 0.40)

        core_l = min(bb_m3.left, gx_d1) - 1.0
        core_r = max(bb_m4.right, h3["ar"] + 2.0, h4["ar"] + 2.0) + 1.0
        core_b = y_ds - 1.5
        core_t = max(y_vin, gy_d1, gy_m4) + 1.5
        ox0, oy0, ox1, oy1 = self._ptap_ring_m1(
            c, core_l, core_b, core_r, core_t, ring=1.0, gap=3.0)

        # --- Face pins [decisions 2026-12-10 amp leaves; join rule]
        # Signal: M2 at face; Via12 only inside (S/D/gate/NW already).
        # vin W
        vin_x = ox0 - 1.5
        vin_y = y_vin + 0.20
        self.box_m2(c, vin_x, y_vin, min(h3["sx"], h4["sx"]) + 0.35, y_vin + 0.40)
        self.pin_m2(c, vin_x + 0.30, vin_y, "vin")
        self.faces["vin"] = (vin_x + 0.30, vin_y)

        # d1 S / vg S — Via12 already at drain stubs inside
        d1_x, d1_y = h3["dx"], oy0 - 1.5
        vg_x, vg_y = h4["dx"], oy0 - 1.5
        assert abs(d1_x - vg_x) > 5.0, "d1/vg south pins must be separated"
        self.box_m2(c, d1_x - 0.35, min(y_ds, d1_y) - 0.10,
                    d1_x + 0.35, max(y_ds, d1_y) + 0.40)
        self.pin_m2(c, d1_x, d1_y, "d1")
        self.faces["d1"] = (d1_x, d1_y)

        self.box_m2(c, vg_x - 0.35, min(y_ds, vg_y) - 0.10,
                    vg_x + 0.35, max(y_ds, vg_y) + 0.40)
        self.pin_m2(c, vg_x, vg_y, "vg")
        self.faces["vg"] = (vg_x, vg_y)

        # gnd S — M1 stub off ring; Via12 on stub (clear of ring); M2 pin
        gnd_x = ox0 + 3.0
        gnd_y = oy0 - 1.5
        via_y = oy0 - 0.75
        self.box_m1(c, gnd_x - 0.40, gnd_y, gnd_x + 0.40, oy0 + 0.20)
        self._via12(c, vs12, gnd_x, via_y)
        self.box_m2(c, gnd_x - 0.40, gnd_y - 0.10, gnd_x + 0.40, via_y + 0.40)
        self.pin_m2(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        self.say(f"faces={self.faces}")
        self.say(f"d1_vg_sep_um={abs(d1_x - vg_x):.2f}")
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
        # Match extract form (M-element, W=200 = ng=25×8u) [TOOL / pass leaf].
        text = """* vr_lo_amp_loads [SCH m3/m4]
.subckt vr_lo_amp_loads d1 gnd vg vin
Mm3 d1 d1 vin vin sg13_lv_pmos w=200u l=2u m=1
Mm4 vg d1 vin vin sg13_lv_pmos w=200u l=2u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_amp_loads.spice"), "w").write(text)


def _finger_check():
    """ng=25 each for m3/m4 [TOOL]."""
    gds = os.path.join(OUT, "vr_lo_amp_loads.gds")
    ly = pya.Layout()
    ly.read(gds)
    poly = ly.layer(5, 0)
    dbu = ly.dbu
    counts = []

    def walk(cell):
        for inst in cell.each_inst():
            ch = ly.cell(inst.cell_index)
            if "pmos" in ch.name.lower():
                xs = set()
                for s in ch.shapes(poly).each():
                    if not s.is_box():
                        continue
                    b = s.bbox().to_dtype(dbu)
                    if b.height() < 0.08:
                        continue
                    xs.add(round(0.5 * (b.left + b.right), 3))
                if xs:
                    counts.append(len(xs))
            walk(ch)

    walk(ly.top_cell())
    ok = counts.count(25) >= 2
    open(os.path.join(OUT, "summary_finger_check_vr_lo_amp_loads.txt"), "w").write(
        f"pmos_gate_counts={counts}\nexpect=25,25\nPASS={ok}\n")
    print(f"fingers={counts} PASS={ok}")
    return ok


def main():
    b = B()
    cid = b.build()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_amp_loads", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_amp_loads.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_amp_loads.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_amp_loads"])
    ok_f = _finger_check()
    open(os.path.join(OUT, "summary_vr_lo_amp_loads_layout.txt"), "w").write(
        f"vr_lo_amp_loads [GDS]\narea_mm2={area:.4f}\n"
        f"bbox={bb}\nfaces={b.faces}\n"
        f"see summary_prove_vr_lo_amp_loads.txt\n"
        f"fingers_pass={ok_f}\n")
    return rc if ok_f else 1


if __name__ == "__main__":
    raise SystemExit(main())
