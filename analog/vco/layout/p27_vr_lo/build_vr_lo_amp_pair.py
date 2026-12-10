#!/usr/bin/env python3
"""vr_lo_amp_pair — input pair m1/m2 [decisions 2026-12-10 amp leaves; join rule].

Side-by-side m1|m2. Separated face pins. Gate Cont off Activ. Closed p+ tap
ring with gnd M1 on the ring only; no ring M1 into the device area.

Pins (all M2 at face; Via12 inside clear of ring): mid W, vref E, d1 N, vg N,
t S, gnd S. Ring stays M1 / gnd only.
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
            (ox0, oy0, ox1, iy0),  # south
            (ox0, iy1, ox1, oy1),  # north
            (ox0, iy0, ix0, iy1),  # west
            (ix1, iy0, ox1, iy1),  # east
        )
        for a, b, c_, d in segs:
            cell.shapes(self.activ).insert(pya.DBox(a, b, c_, d))
            cell.shapes(self.psd).insert(
                pya.DBox(a - 0.05, b - 0.05, c_ + 0.05, d + 0.05))
            # M1 covers the ring segment (gnd rail on tap) [decisions]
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

    def _sd_hooks(self, c, vs12, cid, t, even_drain=True):
        """Local S (south) / D (north) M1 stubs + Via12; no M3 [HAND]."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, even_drain)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        # Source south of Activ
        y_sstub = ab - 1.20
        for col in sr:
            self.box_m1(c, col.left, y_sstub, col.right, col.bottom + 0.05)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = 0.5 * (sr[0].left + sr[-1].right)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        # Drain north of Activ
        y_dstub = at + 1.20
        for col in dr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_dstub + 0.40)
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
        c = self.ly.create_cell("vr_lo_amp_pair")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        gap_dev = 10.0  # µm between m1 and m2 [HAND]

        m1 = self.pcell("nmos", {
            "w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        m2 = self.pcell("nmos", {
            "w": "400.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        mloc = self.ly.cell(m1).bbox().to_dtype(self.ly.dbu)
        self.say(f"pair bbox local={mloc}")

        # Side-by-side: m1 west (d1/mid), m2 east (vg/vref)
        y_place = 40.0
        x_place = 40.0
        bb_m1, tm1 = self.place(
            c, m1, x_place - mloc.left, y_place - mloc.bottom)
        bb_m2, tm2 = self.place(
            c, m2, bb_m1.right + gap_dev - mloc.left, y_place - mloc.bottom)

        h1 = self._sd_hooks(c, vs12, m1, tm1)
        h2 = self._sd_hooks(c, vs12, m2, tm2)

        gx_mid, gy_mid = self._gate_off_activ(
            c, h1["gates"], h1["at"], h1["al"], h1["ar"], side="west")
        gx_vref, gy_vref = self._gate_off_activ(
            c, h2["gates"], h2["at"], h2["al"], h2["ar"], side="east")

        # Shared source bus on M2 south of both (still inside core)
        y_t = min(h1["sy"], h2["sy"]) - 2.0
        self.box_m2(c, h1["sx"] - 0.35, min(h1["sy"], y_t) - 0.10,
                    h1["sx"] + 0.35, max(h1["sy"], y_t) + 0.40)
        self.box_m2(c, h2["sx"] - 0.35, min(h2["sy"], y_t) - 0.10,
                    h2["sx"] + 0.35, max(h2["sy"], y_t) + 0.40)
        self.box_m2(c, min(h1["sx"], h2["sx"]) - 0.35, y_t,
                    max(h1["sx"], h2["sx"]) + 0.35, y_t + 0.40)

        # Drain buses stay local above each device (separate X)
        y_d1 = h1["dy"] + 2.0
        y_vg = h2["dy"] + 2.0
        # Keep both drain Y equal for tidy N face but different X
        y_dn = max(y_d1, y_vg)
        self.box_m2(c, h1["dx"] - 0.35, min(h1["dy"], y_dn) - 0.10,
                    h1["dx"] + 0.35, max(h1["dy"], y_dn) + 0.40)
        self.box_m2(c, h2["dx"] - 0.35, min(h2["dy"], y_dn) - 0.10,
                    h2["dx"] + 0.35, max(h2["dy"], y_dn) + 0.40)

        # Core must clear gate Cont and S/D stubs
        core_l = min(bb_m1.left, gx_mid) - 1.0
        core_r = max(bb_m2.right, gx_vref) + 1.0
        core_b = y_t - 1.5
        core_t = y_dn + 1.5
        ox0, oy0, ox1, oy1 = self._ptap_ring_m1(
            c, core_l, core_b, core_r, core_t, ring=1.0, gap=3.0)

        # --- Face pins [decisions 2026-12-10 amp leaves; join rule]
        # Signal + gnd: M2 at face; Via12 inside, clear of ring.
        # Ring itself stays M1 / gnd only.
        # t S — Via12 already at source stubs inside; M2 to face
        t_x = 0.5 * (h1["sx"] + h2["sx"])
        t_y = oy0 - 1.5
        self.box_m2(c, t_x - 0.35, min(y_t, t_y) - 0.10,
                    t_x + 0.35, max(y_t, t_y) + 0.40)
        self.pin_m2(c, t_x, t_y, "t")
        self.faces["t"] = (t_x, t_y)

        # gnd S — M1 stub off ring; Via12 on stub (clear of ring); M2 pin
        gnd_x = ox0 + 3.0
        gnd_y = oy0 - 1.5
        via_y = oy0 - 0.75
        self.box_m1(c, gnd_x - 0.40, gnd_y, gnd_x + 0.40, oy0 + 0.20)
        self._via12(c, vs12, gnd_x, via_y)
        self.box_m2(c, gnd_x - 0.40, gnd_y - 0.10, gnd_x + 0.40, via_y + 0.40)
        self.pin_m2(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        # d1 N / vg N — Via12 already at drain stubs inside
        d1_x, d1_y = h1["dx"], oy1 + 1.5
        vg_x, vg_y = h2["dx"], oy1 + 1.5
        assert abs(d1_x - vg_x) > 5.0, "d1/vg north pins must be separated"
        self.box_m2(c, d1_x - 0.35, min(y_dn, d1_y) - 0.10,
                    d1_x + 0.35, max(y_dn, d1_y) + 0.40)
        self.pin_m2(c, d1_x, d1_y, "d1")
        self.faces["d1"] = (d1_x, d1_y)

        self.box_m2(c, vg_x - 0.35, min(y_dn, vg_y) - 0.10,
                    vg_x + 0.35, max(y_dn, vg_y) + 0.40)
        self.pin_m2(c, vg_x, vg_y, "vg")
        self.faces["vg"] = (vg_x, vg_y)

        # mid W — Via12 at gate Cont inside; M2 across ring to face
        mid_x, mid_y = ox0 - 1.5, gy_mid
        self._via12(c, vs12, gx_mid, gy_mid)
        self.box_m2(c, min(gx_mid, mid_x) - 0.35, gy_mid - 0.20,
                    max(gx_mid, mid_x) + 0.35, gy_mid + 0.45)
        self.pin_m2(c, mid_x, mid_y, "mid")
        self.faces["mid"] = (mid_x, mid_y)

        # vref E
        vref_x, vref_y = ox1 + 1.5, gy_vref
        self._via12(c, vs12, gx_vref, gy_vref)
        self.box_m2(c, min(gx_vref, vref_x) - 0.35, gy_vref - 0.20,
                    max(gx_vref, vref_x) + 0.35, gy_vref + 0.45)
        self.pin_m2(c, vref_x, vref_y, "vref")
        self.faces["vref"] = (vref_x, vref_y)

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
        # Match extract form (M-element, W=400 = ng=80×5u) [TOOL / pass leaf].
        text = """* vr_lo_amp_pair [SCH m1/m2]
.subckt vr_lo_amp_pair d1 gnd mid t vg vref
Mm1 d1 mid t gnd sg13_lv_nmos w=400u l=2u m=1
Mm2 vg vref t gnd sg13_lv_nmos w=400u l=2u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_amp_pair.spice"), "w").write(text)


def _finger_check():
    """ng=80 each for m1/m2 [TOOL]."""
    gds = os.path.join(OUT, "vr_lo_amp_pair.gds")
    ly = pya.Layout()
    ly.read(gds)
    poly = ly.layer(5, 0)
    dbu = ly.dbu
    counts = []

    def walk(cell):
        for inst in cell.each_inst():
            ch = ly.cell(inst.cell_index)
            if "nmos" in ch.name.lower():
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
    ok = counts.count(80) >= 2
    open(os.path.join(OUT, "summary_finger_check_vr_lo_amp_pair.txt"), "w").write(
        f"nmos_gate_counts={counts}\nexpect=80,80\nPASS={ok}\n")
    print(f"fingers={counts} PASS={ok}")
    return ok


def main():
    b = B()
    cid = b.build()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_amp_pair", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_amp_pair.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_amp_pair.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_amp_pair"])
    fing = _finger_check()
    open(os.path.join(OUT, "summary_vr_lo_amp_pair_layout.txt"), "w").write(
        f"vr_lo_amp_pair [GDS]\narea_mm2={area:.4f}\n"
        f"faces={b.faces}\n"
        f"see summary_prove_vr_lo_amp_pair.txt\n"
        f"fingers_pass={fing}\n")
    return 0 if rc == 0 and fing else 1


if __name__ == "__main__":
    raise SystemExit(main())
