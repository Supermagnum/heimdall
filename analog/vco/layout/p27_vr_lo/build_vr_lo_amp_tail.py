#!/usr/bin/env python3
"""vr_lo_amp_tail — bias mb/mt + mpib [decisions 2026-12-10 amp leaves; join rule].

Separated face pins. Gate Cont off Activ. Closed p+ tap ring with gnd M1 on
the ring only; NW body of mpib tied to vin in metal.

nb spine lives in the mt|mpib gap so it never crosses the t drain column.
gnd ties are M1 from source stubs onto the south ring only.

Pins (all M2 at face; Via12 inside clear of ring): vin W, vref E, nb N, t N,
gnd S. SCH: mpib (nb vref vin vin); mb (nb nb gnd gnd); mt (t nb gnd gnd).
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

    def build(self):
        c = self.ly.create_cell("vr_lo_amp_tail")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        gap_n = 8.0
        gap_p = 14.0  # wide mt|mpib gap for nb spine [HAND]

        mb = self.pcell("nmos", {
            "w": "4.0u", "l": "2.0u", "ng": 2, "m": 1, **nog})
        mt = self.pcell("nmos", {
            "w": "8.0u", "l": "2.0u", "ng": 2, "m": 1, **nog})
        mpib = self.pcell("pmos", {
            "w": "40.0u", "l": "1.0u", "ng": 4, "m": 1, **nog})

        y0 = 30.0
        x0 = 30.0
        bloc = self.ly.cell(mb).bbox().to_dtype(self.ly.dbu)
        bb_mb, tmb = self.place(c, mb, x0 - bloc.left, y0 - bloc.bottom)
        bb_mt, tmt = self.place(
            c, mt, bb_mb.right + gap_n - bloc.left, y0 - bloc.bottom)
        ploc = self.ly.cell(mpib).bbox().to_dtype(self.ly.dbu)
        bb_ib, tib = self.place(
            c, mpib, bb_mt.right + gap_p - ploc.left, y0 + 2.0 - ploc.bottom)

        hb = self._nmos_hooks(c, vs12, mb, tmb)
        ht = self._nmos_hooks(c, vs12, mt, tmt)
        hi = self._pmos_hooks(c, vs12, mpib, tib)

        gx_mb, gy_mb = self._gate_off_activ(
            c, hb["gates"], hb["at"], hb["al"], hb["ar"], side="west")
        # mt gate into the mt|mpib gap (east of mt)
        gx_mt, gy_mt = self._gate_off_activ(
            c, ht["gates"], ht["at"], ht["al"], ht["ar"], side="east")
        gx_ib, gy_ib = self._gate_off_activ(
            c, hi["gates"], hi["at"], hi["al"], hi["ar"], side="east")

        # nb spine X in mt|mpib gap — clear of t drain and mpib drain
        x_spine = 0.5 * (bb_mt.right + bb_ib.left)
        assert abs(x_spine - ht["dx"]) > 2.0
        assert abs(x_spine - hi["dx"]) > 2.0

        y_dn = max(hb["dy"], ht["dy"]) + 2.5
        # t drain only — dedicated north stub, never joined east/west at y_dn
        self.box_m2(c, ht["dx"] - 0.35, min(ht["dy"], y_dn) - 0.10,
                    ht["dx"] + 0.35, max(ht["dy"], y_dn) + 0.40)

        # mb drain north (nb pin will sit here)
        self.box_m2(c, hb["dx"] - 0.35, min(hb["dy"], y_dn) - 0.10,
                    hb["dx"] + 0.35, max(hb["dy"], y_dn) + 0.40)

        # mb diode: gate Cont west → M2 along west edge to y_dn → mb drain
        self._via12(c, vs12, gx_mb, gy_mb)
        self.box_m2(c, gx_mb - 0.35, min(gy_mb, y_dn) - 0.10,
                    gx_mb + 0.35, max(gy_mb, y_dn) + 0.40)
        self.box_m2(c, min(gx_mb, hb["dx"]) - 0.35, y_dn,
                    max(gx_mb, hb["dx"]) + 0.35, y_dn + 0.40)

        # mt gate Cont (east into gap) → spine
        self._via12(c, vs12, gx_mt, gy_mt)
        self.box_m2(c, min(gx_mt, x_spine) - 0.35, gy_mt - 0.20,
                    max(gx_mt, x_spine) + 0.35, gy_mt + 0.45)

        # mpib drain → spine
        self.box_m2(c, min(hi["dx"], x_spine) - 0.35, hi["dy"] - 0.20,
                    max(hi["dx"], x_spine) + 0.35, hi["dy"] + 0.45)

        # Spine → mb/nb under the devices, rising on the WEST edge (gx_mb).
        # Do not run M2 at hb["dx"] through the device: on ng=2, dx≈sx so
        # that column overlapped the source Via12 and shorted nb|gnd [TOOL].
        y_under = min(hb["sy"], ht["sy"]) - 2.0
        self.box_m2(c, x_spine - 0.35, min(hi["dy"], gy_mt, y_under) - 0.10,
                    x_spine + 0.35, max(hi["dy"], gy_mt, y_under) + 0.40)
        self.box_m2(c, min(gx_mb, x_spine) - 0.35, y_under,
                    max(gx_mb, x_spine) + 0.35, y_under + 0.40)
        # Rise at gx_mb to y_dn (same west-edge column as the mb diode).
        self.box_m2(c, gx_mb - 0.35, min(y_under, y_dn) - 0.10,
                    gx_mb + 0.35, max(y_under, y_dn) + 0.40)

        # vin local at mpib source only — do NOT span west across nb/t
        # risers (that shorted vin|nb|t) [TOOL]. West pin is routed after
        # the ring, north of the nb/t face vias.
        y_vin_local = hi["sy"] + 1.5
        self.box_m2(c, hi["sx"] - 0.35, min(hi["sy"], y_vin_local) - 0.10,
                    hi["sx"] + 0.35, max(hi["sy"], y_vin_local) + 0.40)

        # NW body → vin local
        nw_x0 = hi["ar"] + 0.8
        nw_x1 = hi["ar"] + 2.0
        nw_y0 = 0.5 * (hi["ab"] + hi["at"]) - 0.5
        nw_y1 = nw_y0 + 1.0
        c.shapes(self.nw).insert(pya.DBox(
            hi["ar"] - 0.5, nw_y0 - 0.3, nw_x1 + 0.3, nw_y1 + 0.3))
        self._nw_vin_tap(c, nw_x0, nw_y0, nw_x1, nw_y1)
        nwx = 0.5 * (nw_x0 + nw_x1)
        nwy = 0.5 * (nw_y0 + nw_y1)
        self._via12(c, vs12, nwx, nwy)
        self.box_m2(c, nwx - 0.30, nwy, nwx + 0.30, y_vin_local + 0.40)
        self.box_m2(c, min(hi["sx"], nwx) - 0.30, y_vin_local,
                    max(hi["sx"], nwx) + 0.30, y_vin_local + 0.40)

        self._via12(c, vs12, gx_ib, gy_ib)

        y_under = min(hb["sy"], ht["sy"]) - 2.0
        core_l = min(bb_mb.left, gx_mb) - 1.0
        core_r = max(bb_ib.right, gx_ib, nw_x1) + 1.0
        core_b = y_under - 1.5
        # Leave headroom above y_dn for nb/t pins; vin over-route sits higher
        core_t = max(y_dn, y_vin_local, gy_ib) + 1.5
        ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1 = self._ptap_ring_m1(
            c, core_l, core_b, core_r, core_t, ring=1.0, gap=3.0)

        # gnd: M1-only from source Via12 pads down to south ring (Via12 already
        # put M1 at sy). No M2 south of sy — keeps y_under nb corridor clear.
        for sx, sy in ((hb["sx"], hb["sy"]), (ht["sx"], ht["sy"])):
            self.box_m1(c, sx - 0.30, min(sy, oy0 + 0.20),
                        sx + 0.30, max(sy, oy0 + 0.20))

        # Face pins [decisions 2026-12-10 amp leaves; join rule]
        # Signal + gnd: M2 at face; Via12 inside, clear of ring.
        gnd_x = ox0 + 3.0
        gnd_y = oy0 - 1.5
        via_y = oy0 - 0.75
        self.box_m1(c, gnd_x - 0.40, gnd_y, gnd_x + 0.40, oy0 + 0.20)
        self._via12(c, vs12, gnd_x, via_y)
        self.box_m2(c, gnd_x - 0.40, gnd_y - 0.10, gnd_x + 0.40, via_y + 0.40)
        self.pin_m2(c, gnd_x, gnd_y, "gnd")
        self.faces["gnd"] = (gnd_x, gnd_y)

        # nb N / t N — Via12 already at drain stubs / spine inside
        nb_x, nb_y = hb["dx"], oy1 + 1.5
        t_x, t_y = ht["dx"], oy1 + 1.5
        assert abs(nb_x - t_x) > 3.0
        self.box_m2(c, nb_x - 0.35, min(y_dn, nb_y) - 0.10,
                    nb_x + 0.35, max(y_dn, nb_y) + 0.40)
        self.pin_m2(c, nb_x, nb_y, "nb")
        self.faces["nb"] = (nb_x, nb_y)

        self.box_m2(c, t_x - 0.35, min(y_dn, t_y) - 0.10,
                    t_x + 0.35, max(y_dn, t_y) + 0.40)
        self.pin_m2(c, t_x, t_y, "t")
        self.faces["t"] = (t_x, t_y)

        # vin W: M2 only at face (Via12 at mpib source / NW inside)
        vin_x = ox0 - 1.5
        y_vin_over = max(nb_y, t_y) + 2.0
        x_vin_rise = max(hi["sx"], t_x + 4.0)
        self.box_m2(c, x_vin_rise - 0.35, min(y_vin_local, y_vin_over) - 0.10,
                    x_vin_rise + 0.35, max(y_vin_local, y_vin_over) + 0.40)
        self.box_m2(c, min(hi["sx"], x_vin_rise) - 0.35, y_vin_local,
                    max(hi["sx"], x_vin_rise) + 0.35, y_vin_local + 0.40)
        self.box_m2(c, vin_x, y_vin_over, x_vin_rise + 0.35, y_vin_over + 0.40)
        vin_y = y_vin_over + 0.20
        self.pin_m2(c, vin_x + 0.30, vin_y, "vin")
        self.faces["vin"] = (vin_x + 0.30, vin_y)

        # vref E — Via12 already at gx_ib inside
        vref_x, vref_y = ox1 + 1.5, gy_ib
        self.box_m2(c, min(gx_ib, vref_x) - 0.35, gy_ib - 0.20,
                    max(gx_ib, vref_x) + 0.35, gy_ib + 0.45)
        self.pin_m2(c, vref_x, vref_y, "vref")
        self.faces["vref"] = (vref_x, vref_y)

        self.say(f"faces={self.faces}")
        self.say(f"nb_t_sep_um={abs(nb_x - t_x):.2f}")
        self.say(f"spine_x={x_spine:.2f}")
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
        text = """* vr_lo_amp_tail [SCH mb/mt/mpib]
.subckt vr_lo_amp_tail gnd nb t vin vref
Mmpib nb vref vin vin sg13_lv_pmos w=40u l=1u m=1
Mmb nb nb gnd gnd sg13_lv_nmos w=4u l=2u m=1
Mmt t nb gnd gnd sg13_lv_nmos w=8u l=2u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_amp_tail.spice"), "w").write(text)


def _finger_check():
    gds = os.path.join(OUT, "vr_lo_amp_tail.gds")
    ly = pya.Layout()
    ly.read(gds)
    poly = ly.layer(5, 0)
    dbu = ly.dbu
    nmos_c, pmos_c = [], []

    def walk(cell):
        for inst in cell.each_inst():
            ch = ly.cell(inst.cell_index)
            name = ch.name.lower()
            xs = set()
            for s in ch.shapes(poly).each():
                if not s.is_box():
                    continue
                b = s.bbox().to_dtype(dbu)
                if b.height() < 0.08:
                    continue
                xs.add(round(0.5 * (b.left + b.right), 3))
            if xs:
                if "nmos" in name:
                    nmos_c.append(len(xs))
                elif "pmos" in name:
                    pmos_c.append(len(xs))
            walk(ch)

    walk(ly.top_cell())
    ok = nmos_c.count(2) >= 2 and pmos_c.count(4) >= 1
    open(os.path.join(OUT, "summary_finger_check_vr_lo_amp_tail.txt"), "w").write(
        f"nmos_gate_counts={nmos_c}\npmos_gate_counts={pmos_c}\n"
        f"expect_nmos=2,2 expect_pmos=4\nPASS={ok}\n")
    print(f"fingers nmos={nmos_c} pmos={pmos_c} PASS={ok}")
    return ok


def main():
    b = B()
    cid = b.build()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_amp_tail", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_amp_tail.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_amp_tail.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_amp_tail"])
    ok_f = _finger_check()
    open(os.path.join(OUT, "summary_vr_lo_amp_tail_layout.txt"), "w").write(
        f"vr_lo_amp_tail [GDS]\narea_mm2={area:.4f}\n"
        f"bbox={bb}\nfaces={b.faces}\n"
        f"see summary_prove_vr_lo_amp_tail.txt\n"
        f"fingers_pass={ok_f}\n")
    return rc if ok_f else 1


if __name__ == "__main__":
    raise SystemExit(main())
