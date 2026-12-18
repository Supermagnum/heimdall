#!/usr/bin/env python3
"""P3.8k — Attenuator g0b/g1b CMOS inverter leaf [GDS].

Own leaf so PMOS S/D M2 columns stay ≥2 µm apart (P3.8j LVS merged
g0b/g1b↔vr when invs sat under the tiles with centred hooks). Drawn
ntap1 + NWell → vr_ana2 (no deck tap inference). Own p+ ring. M2 face
pins for west-island join.

Ports: g0 g0b g1 g1b vr_ana2 gnd
Run inside container:
  python3 -u build_att_inv.py
  python3 -u run_drc_lvs_leaf.py rx_lna_att_inv
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)

import pya  # noqa: E402
from build_rx_lna_leaves import L_MOS, _RouteLeaf, q  # noqa: E402


CELL = "rx_lna_att_inv"
WN, WP = 0.5, 1.0
# Lateral S/D via offset keeps drain and source M2 ≥2 µm clear [P3.8k]
SD_SEP = 2.5
M2W = 1.0  # wider S/D metal than tile hooks (0.5 µm half → 1.0 µm)
# Centre-to-centre for parallel M2 runs must be ≥ M2W + 2.0 (clear) [P3.8k]
M2_PITCH = M2W + 2.0


class AttInvLeaf(_RouteLeaf):
    """Two CMOS invs: g0→g0b, g1→g1b; shared vr_ana2 / gnd."""

    PORTS = ["g0", "g0b", "g1", "g1b", "vr_ana2", "gnd"]

    def _m2w(self, c, x0, y0, x1, y1, w=M2W):
        h = 0.5 * w
        self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m2(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def _one_inv(self, c, vs12, nmos, pmos, x_n, y_n, x_p, y_p, tag: str):
        """Build one CMOS inv with lateral S/D vias (lo_inv pattern).

        Returns dict of net touch points on M2 (gx,gy / dx,dy / sx_n / sx_p).
        """
        bb_n, tn = self.place(c, nmos, x_n, y_n)
        bb_p, tp = self.place(c, pmos, x_p, y_p)
        cols_n = self.m1_cols(nmos, tn)
        cols_p = self.m1_cols(pmos, tp)
        # even = drain, odd = source
        drn_n = [cols_n[i] for i in range(0, len(cols_n), 2)]
        src_n = [cols_n[i] for i in range(1, len(cols_n), 2)]
        drn_p = [cols_p[i] for i in range(0, len(cols_p), 2)]
        src_p = [cols_p[i] for i in range(1, len(cols_p), 2)]
        gn = self.poly_gates(nmos, tn)
        gp = self.poly_gates(pmos, tp)
        at_n = self.activ_top(nmos, tn)
        at_p = self.activ_top(pmos, tp)
        ab_n = self.activ_bottom(nmos, tn)
        ab_p = self.activ_bottom(pmos, tp)

        # --- NMOS drain → out: via WEST of D cols ---
        y_d_n = q(at_n + 1.20)
        x_d_n = q(bb_n.left - SD_SEP)
        for col in drn_n:
            vx = q(col.left - 0.55)
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_d_n + 0.40)
            self.box_m1(c, vx - 0.30, y_d_n, col.right, y_d_n + 0.40)
            self._via12(c, vs12, vx, y_d_n + 0.20)
        self.box_m2(c, x_d_n - 0.50, y_d_n,
                    q(max(col.left for col in drn_n) - 0.25), y_d_n + M2W)
        self._via12(c, vs12, x_d_n, y_d_n + 0.20)
        self.box_m2(c, x_d_n - 0.50, y_d_n, x_d_n + 0.50, y_d_n + M2W)

        # --- NMOS source → gnd: via WEST, clear of out column (M2_PITCH) ---
        y_s_n = q(ab_n - 1.20)
        x_s_n = q(x_d_n - M2_PITCH)
        for col in src_n:
            vx = q(col.left - 0.55)
            self.box_m1(c, col.left, y_s_n, col.right, col.bottom + 0.05)
            self.box_m1(c, vx - 0.30, y_s_n, col.right, y_s_n + 0.40)
            self._via12(c, vs12, vx, y_s_n + 0.20)
        self.box_m2(c, x_s_n - 0.50, y_s_n,
                    q(max(col.left for col in src_n) - 0.25), y_s_n + M2W)
        self._via12(c, vs12, x_s_n, y_s_n + 0.20)
        self.box_m2(c, x_s_n - 0.50, y_s_n, x_s_n + 0.50, y_s_n + M2W)

        # Dedicated west escape X between gnd-source and gate (stacked g1b)
        x_esc = q(x_s_n - M2_PITCH)

        # --- PMOS drain → out: via WEST ---
        y_d_p = q(ab_p - 1.20)
        x_d_p = q(bb_p.left - SD_SEP)
        for col in drn_p:
            vx = q(col.left - 0.55)
            self.box_m1(c, col.left, y_d_p, col.right, col.bottom + 0.05)
            self.box_m1(c, vx - 0.30, y_d_p, col.right, y_d_p + 0.40)
            self._via12(c, vs12, vx, y_d_p + 0.20)
        self.box_m2(c, x_d_p - 0.50, y_d_p,
                    q(max(col.left for col in drn_p) - 0.25), y_d_p + M2W)
        self._via12(c, vs12, x_d_p, y_d_p + 0.20)
        self.box_m2(c, x_d_p - 0.50, y_d_p, x_d_p + 0.50, y_d_p + M2W)

        # Join N+P drains on a west out column (shared X)
        x_out = q(min(x_d_n, x_d_p))
        self._m2w(c, x_d_n, y_d_n + 0.50 * M2W, x_out, y_d_n + 0.50 * M2W)
        self._m2w(c, x_d_p, y_d_p + 0.50 * M2W, x_out, y_d_p + 0.50 * M2W)
        self._m2w(c, x_out, y_d_n + 0.50 * M2W, x_out, y_d_p + 0.50 * M2W)
        y_out = q(0.5 * (y_d_n + y_d_p))

        # --- PMOS source → vr: via EAST ---
        y_s_p = q(at_p + 1.20)
        x_s_p = q(bb_p.right + SD_SEP)
        for col in src_p:
            vx = q(col.right + 0.55)
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_s_p + 0.40)
            self.box_m1(c, col.left, y_s_p, vx + 0.30, y_s_p + 0.40)
            self._via12(c, vs12, vx, y_s_p + 0.20)
        self.box_m2(c,
                    q(min(col.right for col in src_p) + 0.25), y_s_p,
                    x_s_p + 0.50, y_s_p + M2W)
        self._via12(c, vs12, x_s_p, y_s_p + 0.20)
        self.box_m2(c, x_s_p - 0.50, y_s_p, x_s_p + 0.50, y_s_p + M2W)

        # --- Gates: Cont off activ; west corridor; N↔P on M2 ---
        gx_n, gy_n = self._gate_off_activ(
            c, gn, at_n, bb_n.left, bb_n.right, "west")
        gx_p, gy_p = self._gate_off_activ(
            c, gp, at_p, bb_p.left, bb_p.right, "west")
        # Gate west of escape column
        x_g = q(x_esc - M2_PITCH)
        self.box_m1(c, min(gx_n, x_g) - 0.40, gy_n - 0.40,
                    max(gx_n, x_g) + 0.40, gy_n + 0.40)
        self.box_m1(c, min(gx_p, x_g) - 0.40, gy_p - 0.40,
                    max(gx_p, x_g) + 0.40, gy_p + 0.40)
        self._via12(c, vs12, x_g, gy_n)
        self._via12(c, vs12, x_g, gy_p)
        self._m2w(c, x_g, gy_n, x_g, gy_p)

        # Prove S/D M2 column separation
        sep = abs(x_out - x_s_p)
        self.say(f"{tag}: out_x={x_out:.2f} vr_x={x_s_p:.2f} "
                 f"sep={sep:.2f} µm (need ≥{SD_SEP}) [GDS]")
        if sep < SD_SEP:
            raise RuntimeError(f"{tag}: S/D M2 sep {sep:.2f} < {SD_SEP}")

        return {
            "bb_n": bb_n, "bb_p": bb_p,
            "gx": q(x_g), "gy": q(0.5 * (gy_n + gy_p)),
            "dx": q(x_out), "dy": q(y_out),
            "sx_n": q(x_s_n), "sy_n": q(y_s_n + 0.20),
            "sx_p": q(x_s_p), "sy_p": q(y_s_p + 0.20),
            "x_esc": q(x_esc),
            "al": q(min(bb_n.left, bb_p.left)),
            "ar": q(max(bb_n.right, bb_p.right)),
            "ab": q(min(bb_n.bottom, bb_p.bottom)),
            "at": q(max(bb_n.top, bb_p.top)),
        }

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell(CELL)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        nmos = self.pcell("nmos", {
            "w": f"{WN:g}u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})
        pmos = self.pcell("pmos", {
            "w": f"{WP:g}u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})
        ntap = self.pcell("ntap1", {"w": "0.78u", "l": "0.78u"})

        # Two CMOS invs stacked vertically (same X) so face routes never
        # cross the other inv's S/D columns [P3.8k]
        nloc = self.ly.cell(nmos).bbox().to_dtype(self.ly.dbu)
        ploc = self.ly.cell(pmos).bbox().to_dtype(self.ly.dbu)
        n_h = nloc.top - nloc.bottom
        gap_np = 10.0
        inv_pitch = 55.0  # Y pitch between inv origins

        y_n0 = 20.0
        y_p0 = y_n0 + n_h + gap_np
        x_dev = 25.0
        h0 = self._one_inv(
            c, vs12, nmos, pmos,
            x_dev - nloc.left, y_n0 - nloc.bottom,
            x_dev - ploc.left, y_p0 - ploc.bottom,
            "inv0")
        h1 = self._one_inv(
            c, vs12, nmos, pmos,
            x_dev - nloc.left, y_n0 + inv_pitch - nloc.bottom,
            x_dev - ploc.left, y_p0 + inv_pitch - ploc.bottom,
            "inv1")

        # Per-PMOS NWell + ntap (cover each PMOS; metal to vr) [LVS bulk]
        def add_ntap(h, tag):
            ntx = q(h["sx_p"])
            nty = q(h["sy_p"] + 2.5)
            nw_l = q(h["bb_p"].left - 2.5)
            nw_r = q(ntx + 1.5)
            nw_b = q(h["bb_p"].bottom - 1.0)
            nw_t = q(nty + 1.2)
            c.shapes(self.nw).insert(pya.DBox(nw_l, nw_b, nw_r, nw_t))
            self.place(c, ntap, ntx - 0.39, nty)
            self.box_m1(c, ntx - 0.40, q(h["sy_p"] - 0.40),
                        ntx + 0.40, nty + 0.78)
            self._via12(c, vs12, ntx, nty + 0.39)
            self.box_m2(c, ntx - 0.50, nty, ntx + 0.50, nty + 0.78)
            h["nty"] = nty
            h["ntx"] = ntx
            self.say(f"{tag} ntap @({ntx:.2f},{nty:.2f}) [GDS]")

        add_ntap(h0, "inv0")
        add_ntap(h1, "inv1")

        # vr far east. gnd: south on sx_n to y_gnd_s then west — no tall
        # west spine through gate Y [P3.8k]
        x_vr = q(max(h0["sx_p"], h1["sx_p"]) + 6.0)
        y_gnd_s = q(min(h0["sy_n"], h1["sy_n"]) - 4.0)
        y_vr_bus = q(max(h0["nty"], h1["nty"]) + 3.0)
        x_gnd_face = q(min(h0["gx"], h1["gx"]) - M2_PITCH)
        x_west_esc = q(x_gnd_face - M2_PITCH)
        y_jog1 = q(y_gnd_s + M2_PITCH)

        for h in (h0, h1):
            self._m2w(c, h["sx_p"], h["sy_p"], h["sx_p"], h["nty"] + 0.39)
            self._m2w(c, h["sx_p"], h["nty"] + 0.39, x_vr, h["nty"] + 0.39)
            self._m2w(c, h["sx_n"], h["sy_n"], h["sx_n"], y_gnd_s)
        self._m2w(c, x_vr, h0["nty"] + 0.39, x_vr, y_vr_bus)
        self._m2w(c, x_vr, h1["nty"] + 0.39, x_vr, y_vr_bus)
        self._m2w(c, h0["sx_n"], y_gnd_s, x_gnd_face, y_gnd_s)
        self.ptap_bar(
            c, q(min(h0["bb_n"].left, h1["bb_n"].left) - 1.0), y_gnd_s - 0.4,
            q(max(h0["bb_n"].right, h1["bb_n"].right) + 1.0), y_gnd_s + 0.4)
        self._via12(c, vs12, x_gnd_face, y_gnd_s)

        x_w0 = q(h0["dx"])
        x_w1 = q(h0["x_esc"])

        core_l = q(x_west_esc - 2.0)
        core_r = q(x_vr + 2.0)
        core_b = q(y_gnd_s - 2.0)
        core_t = q(y_vr_bus + 2.0)

        fr = self.frame_pins(
            c, core_l, core_b, core_r, core_t, ring=True, gap=3.0, ring_w=1.0)
        pin_w, pin_e = fr["pin_w"], fr["pin_e"]
        pin_n, pin_s = fr["pin_n"], fr["pin_s"]

        def pin_at(x, y, name):
            self.pin_m2(c, x, y, name)
            self.faces[name] = (q(x), q(y))

        for h, name in ((h0, "g0"), (h1, "g1")):
            y_over = q(h["bb_p"].top + 1.0)
            self._m2w(c, h["gx"], h["gy"], h["gx"], y_over)
            self._m2w(c, h["gx"], y_over, pin_w, y_over)
            pin_at(pin_w, y_over, name)

        # Out pins on south face. g0b south on east escape (between ar and
        # sx_p) — not on dx, which crosses the NMOS source M2 stub [P3.8k]
        x_e0 = q(0.5 * (h0["ar"] + h0["sx_p"]))
        self._m2w(c, h0["dx"], h0["dy"], x_e0, h0["dy"])
        self._m2w(c, x_e0, h0["dy"], x_e0, pin_s)
        pin_at(x_e0, pin_s, "g0b")
        self._m2w(c, h1["dx"], h1["dy"], x_w1, h1["dy"])
        self._m2w(c, x_w1, h1["dy"], x_w1, y_jog1)
        self._m2w(c, x_w1, y_jog1, x_west_esc, y_jog1)
        self._m2w(c, x_west_esc, y_jog1, x_west_esc, pin_s)
        pin_at(x_west_esc, pin_s, "g1b")

        self._m2w(c, x_vr, y_vr_bus, x_vr, pin_n)
        pin_at(x_vr, pin_n, "vr_ana2")
        y_ring_s = q(0.5 * (fr["oy0"] + fr["iy0"]))
        self._via12(c, vs12, x_gnd_face, y_ring_s)
        self._m2w(c, x_gnd_face, y_gnd_s, x_gnd_face, pin_s)
        pin_at(x_gnd_face, pin_s, "gnd")

        open(os.path.join(OUT, f"{CELL}.spice"), "w").write(self._spice())
        gds, area = self._write(CELL, c)
        self.say(f"{CELL} area={area:.5f} mm² [GDS]")
        return gds, area

    def _spice(self) -> str:
        return "\n".join([
            f"* {CELL} — att control inverters [P3.8k]",
            f".subckt {CELL} g0 g0b g1 g1b vr_ana2 gnd",
            f"Minv0n g0b g0 gnd gnd sg13_lv_nmos w={WN:g}u l={L_MOS:g}u ng=1 m=1",
            f"Minv0p g0b g0 vr_ana2 vr_ana2 sg13_lv_pmos w={WP:g}u l={L_MOS:g}u ng=1 m=1",
            f"Minv1n g1b g1 gnd gnd sg13_lv_nmos w={WN:g}u l={L_MOS:g}u ng=1 m=1",
            f"Minv1p g1b g1 vr_ana2 vr_ana2 sg13_lv_pmos w={WP:g}u l={L_MOS:g}u ng=1 m=1",
            ".ends",
            "",
        ])


if __name__ == "__main__":
    gds, area = AttInvLeaf().build()
    print(f"att inv area={area:.5f} mm2 gds={gds}", flush=True)
