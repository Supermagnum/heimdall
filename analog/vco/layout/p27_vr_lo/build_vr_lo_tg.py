#!/usr/bin/env python3
"""vr_lo_tg leaf — mn_bp + mp_bp bypass of Rref [decisions 2026-12-10].

Pins: nref0 N M1, vref N M1, en_bp E M1, en_bpb E M1, gnd S M1.
Bodies = vref. Ring Cont without M1; signals cross ring on M2 [TOOL].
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

    def _hook_tg_device(self, c, vs12, cid, t, gate_east=False):
        """S→vref south, D→nref0 north; gate Cont outer face. Returns pts."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sbus = ab - 1.50
        y_dbus = at + 1.50
        # All source fingers → solid south plate (clears M1.b + LVS) [TOOL]
        for col in sr:
            self.box_m1(c, col.left, y_sbus, col.right, col.bottom + 0.05)
        self.box_m1(c, sr[0].left, y_sbus, sr[-1].right, y_sbus + 0.40)
        sx = al - 2.0
        self.box_m1(c, sx - 0.30, y_sbus, sr[0].left + 0.05, y_sbus + 0.40)
        self._via12(c, vs12, sx, y_sbus + 0.20)
        # All drain fingers → solid north plate
        for col in dr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_dbus + 0.40)
        self.box_m1(c, dr[0].left, y_dbus, dr[-1].right, y_dbus + 0.40)
        dx = ar + 2.0
        self.box_m1(c, dr[-1].right - 0.05, y_dbus, dx + 0.30, y_dbus + 0.40)
        self._via12(c, vs12, dx, y_dbus + 0.20)
        # Gate Cont well clear of S/D vias (al−5 / ar+5) [TOOL]
        gates = self.poly_gates(cid, t)
        g0, g1 = gates[0], gates[-1]
        y0, y1 = at + 0.08, at + 0.55
        c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            c.shapes(self.poly).insert(
                pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
        if gate_east:
            x_g = ar + 5.0
            c.shapes(self.poly).insert(
                pya.DBox(g1.right - 0.05, y0, x_g + 0.20, y1))
        else:
            x_g = al - 5.0
            c.shapes(self.poly).insert(
                pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
        c.shapes(self.poly).insert(
            pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
        y_ct = y0 + 0.20
        c.shapes(self.cont).insert(
            pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
        self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        # Gate stays on M1 until outside ring — Via12 only at east face
        # (local Via12 here merged en↔vref M2) [TOOL]
        return {
            "sx": sx, "sy": y_sbus + 0.20,
            "dx": dx, "dy": y_dbus + 0.20,
            "gx": x_g, "gy": y0 + 0.40,
            "al": al, "ar": ar, "at": at, "ab": ab,
        }

    def build_vr_lo_tg(self):
        c = self.ly.create_cell("vr_lo_tg")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        sw = self.pcell("nmos", {
            "w": "10.0u", "l": "0.13u", "ng": 4, "m": 1, **nog,
        })
        swp = self.pcell("pmos", {
            "w": "10.0u", "l": "0.13u", "ng": 4, "m": 1, **nog,
        })
        sloc = self.ly.cell(sw).bbox().to_dtype(self.ly.dbu)

        # Gap ≥ 8 µm nmos↔pmos [TOOL en_bp|en_bpb]
        bb_n, tn = self.place(c, sw, 10.0 - sloc.left, 12.0 - sloc.bottom)
        bb_p, tp = self.place(
            c, swp, bb_n.right + 8.0 - sloc.left, 12.0 - sloc.bottom)

        hn = self._hook_tg_device(c, vs12, sw, tn, gate_east=False)
        hp = self._hook_tg_device(c, vs12, swp, tp, gate_east=True)

        # Join sources on M2 (vref); drains on M2 (nref0)
        y_vref = min(hn["sy"], hp["sy"]) - 2.0
        y_nref = max(hn["dy"], hp["dy"]) + 2.0
        self.box_m2(c, hn["sx"] - 0.35, min(hn["sy"], y_vref) - 0.10,
                    hn["sx"] + 0.35, max(hn["sy"], y_vref) + 0.40)
        self.box_m2(c, hp["sx"] - 0.35, min(hp["sy"], y_vref) - 0.10,
                    hp["sx"] + 0.35, max(hp["sy"], y_vref) + 0.40)
        self.box_m2(c, min(hn["sx"], hp["sx"]) - 0.35, y_vref,
                    max(hn["sx"], hp["sx"]) + 0.35, y_vref + 0.40)

        self.box_m2(c, hn["dx"] - 0.35, min(hn["dy"], y_nref) - 0.10,
                    hn["dx"] + 0.35, max(hn["dy"], y_nref) + 0.40)
        self.box_m2(c, hp["dx"] - 0.35, min(hp["dy"], y_nref) - 0.10,
                    hp["dx"] + 0.35, max(hp["dy"], y_nref) + 0.40)
        self.box_m2(c, min(hn["dx"], hp["dx"]) - 0.35, y_nref,
                    max(hn["dx"], hp["dx"]) + 0.35, y_nref + 0.40)

        # PMOS NW tap → vref (nsd) [TOOL]
        ar_p = hp["ar"]
        ab_p, at_p = hp["ab"], hp["at"]
        nw_x0, nw_x1 = ar_p + 0.8, ar_p + 2.0
        nw_y0 = 0.5 * (ab_p + at_p) - 0.5
        nw_y1 = nw_y0 + 1.0
        c.shapes(self.nw).insert(pya.DBox(
            ar_p - 0.5, nw_y0 - 0.3, nw_x1 + 0.3, nw_y1 + 0.3))
        self._nw_vin_tap(c, nw_x0, nw_y0, nw_x1, nw_y1)
        nwx, nwy = 0.5 * (nw_x0 + nw_x1), 0.5 * (nw_y0 + nw_y1)
        self._via12(c, vs12, nwx, nwy)
        self.box_m2(c, nwx - 0.30, min(nwy, y_vref) - 0.10,
                    nwx + 0.30, max(nwy, y_vref) + 0.40)
        self.box_m2(c, min(hp["sx"], nwx) - 0.30, y_vref,
                    max(hp["sx"], nwx) + 0.30, y_vref + 0.40)

        # Ring
        core_l = min(bb_n.left, hn["gx"], hn["sx"]) - 1.0
        core_b = min(bb_n.bottom, bb_p.bottom, y_vref) - 1.0
        core_r = max(bb_p.right, hp["gx"], hp["dx"], nw_x1) + 1.0
        core_t = max(bb_n.top, bb_p.top, y_nref) + 1.0
        ox0, oy0, ox1, oy1 = self._ptap_ring_no_m1(
            c, core_l, core_b, core_r, core_t, ring=1.0, gap=2.5)

        # gnd south M1 pads only
        y_pad = oy0 + 0.3
        pads = []
        x = ox0 + 0.2
        while x < ox1 - 0.3:
            self.box_m1(c, x - 0.12, y_pad - 0.12, x + 0.28, y_pad + 0.28)
            pads.append(x + 0.08)
            x += 1.0
        if pads:
            self.box_m1(c, pads[0] - 0.20, y_pad - 0.05,
                        pads[-1] + 0.20, y_pad + 0.40)

        # Face pins outside ring. S/D on M2; gates stay M1 until east of
        # ring so en M2 never meets vref M2 [TOOL prior en|vref short].
        # nref0 N
        nref_y = oy1 + 1.5
        nref_x = 0.5 * (hn["dx"] + hp["dx"])
        self.box_m2(c, nref_x - 0.35, y_nref,
                    nref_x + 0.35, nref_y + 0.40)
        self._via12(c, vs12, nref_x, nref_y + 0.10)
        self.box_m1(c, nref_x - 0.40, nref_y - 0.20,
                    nref_x + 0.40, nref_y + 0.50)
        self.pin_m1(c, nref_x, nref_y + 0.10, "nref0")
        self.faces["nref0"] = (nref_x, nref_y + 0.10)

        # vref N (west of nref0) — M2 only on S/D Y, not gate Y
        vref_x = min(hn["sx"], hp["sx"]) - 1.0
        vref_y = nref_y
        self.box_m2(c, vref_x - 0.35, y_vref,
                    vref_x + 0.35, vref_y + 0.40)
        self.box_m2(c, vref_x - 0.35, y_vref,
                    max(hn["sx"], hp["sx"]) + 0.35, y_vref + 0.40)
        self._via12(c, vs12, vref_x, vref_y + 0.10)
        self.box_m1(c, vref_x - 0.40, vref_y - 0.20,
                    vref_x + 0.40, vref_y + 0.50)
        self.pin_m1(c, vref_x, vref_y + 0.10, "vref")
        self.faces["vref"] = (vref_x, vref_y + 0.10)

        # en_bp / en_bpb E. Never run en_bp M2 across the NMOS (that shorted
        # gate↔source → en_bp|vref) [TOOL]. Nmos gate goes west→north→east
        # outside the device; pmos gate goes east directly.
        en_x = ox1 + 1.5
        # en_bp north bus must clear nref0 vertical M2 (pin at nref_y) [TOOL]
        y_en_bp = nref_y + 2.5
        y_en_bpb = hp["gy"]
        assert y_en_bpb > y_vref + 1.5
        assert y_en_bp > nref_y + 2.0

        # en_bpb: pmos gate Cont → Via12 → M2 east (outer face already)
        self._via12(c, vs12, hp["gx"], hp["gy"])
        self.box_m2(c, hp["gx"] - 0.35, y_en_bpb - 0.10,
                    en_x + 0.10, y_en_bpb + 0.45)
        self._via12(c, vs12, en_x - 0.40, y_en_bpb + 0.10)
        self.box_m1(c, en_x - 0.55, y_en_bpb - 0.20,
                    en_x - 0.10, y_en_bpb + 0.50)
        self.pin_m1(c, en_x - 0.30, y_en_bpb + 0.10, "en_bpb")
        self.faces["en_bpb"] = (en_x - 0.30, y_en_bpb + 0.10)

        # en_bp: Via12 at gate, M2 west of everything, north above nref pin,
        # then east (never crosses nref0/vref columns at their Y) [TOOL]
        self._via12(c, vs12, hn["gx"], hn["gy"])
        x_west = min(ox0 - 1.0, hn["gx"] - 2.0, vref_x - 2.0)
        self.box_m2(c, x_west - 0.10, hn["gy"] - 0.10,
                    hn["gx"] + 0.35, hn["gy"] + 0.45)
        self.box_m2(c, x_west - 0.10, hn["gy"] - 0.10,
                    x_west + 0.45, y_en_bp + 0.45)
        self.box_m2(c, x_west - 0.10, y_en_bp,
                    en_x + 0.10, y_en_bp + 0.45)
        self._via12(c, vs12, en_x - 0.40, y_en_bp + 0.10)
        self.box_m1(c, en_x - 0.55, y_en_bp - 0.20,
                    en_x - 0.10, y_en_bp + 0.50)
        self.pin_m1(c, en_x - 0.30, y_en_bp + 0.10, "en_bp")
        self.faces["en_bp"] = (en_x - 0.30, y_en_bp + 0.10)

        # gnd S
        gnd_x = 0.5 * (ox0 + ox1)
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
        # NMOS bulk is substrate→gnd in extract (sch B=vref is soft intent);
        # PMOS bulk = vref. Combined W=10 (= ng=4 × 2.5) [TOOL].
        text = """* vr_lo_tg leaf [SCH mn_bp + mp_bp]
.subckt vr_lo_tg en_bp en_bpb gnd nref0 vref
Mmn_bp nref0 en_bp vref gnd sg13_lv_nmos w=10u l=0.13u m=1
Mmp_bp nref0 en_bpb vref vref sg13_lv_pmos w=10u l=0.13u m=1
.ends
"""
        open(os.path.join(OUT, "vr_lo_tg.spice"), "w").write(text)


def main():
    b = B()
    cid = b.build_vr_lo_tg()
    b.write_spice()
    gds, area, bb = b.write_cell("vr_lo_tg", cid)
    open(os.path.join(OUT, "summary_build_vr_lo_tg.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, "build_log_tg.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_drc_lvs.py"),
         "--cell", "vr_lo_tg"])
    # Finger check for this leaf
    sys.path.insert(0, HERE)
    import check_fingers as CF
    ly = CF.load("vr_lo_tg")
    lines = ["# vr_lo_tg fingers [TOOL]\n"]
    ok = False
    if ly is not None:
        n = CF.mos_fingers(ly, "nmos")
        p = CF.mos_fingers(ly, "pmos")
        ok = n == [4] and p == [4]
        lines.append(f"nmos={n} expect=[4]\npmos={p} expect=[4]\n")
        lines.append(f"All match: {'yes' if ok else 'NO'}\n")
    open(os.path.join(OUT, "summary_finger_check_vr_lo_tg.txt"), "w").write(
        "".join(lines))
    print("".join(lines))
    open(os.path.join(OUT, "summary_vr_lo_tg_layout.txt"), "w").write(
        f"vr_lo_tg leaf summary [GDS]\narea_mm2={area:.4f}\n"
        f"DRC/LVS see summary_prove_vr_lo_tg.txt\n"
        f"fingers={'PASS' if ok else 'FAIL'}\n")
    return rc if rc else (0 if ok else 1)


if __name__ == "__main__":
    raise SystemExit(main())
