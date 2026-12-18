#!/usr/bin/env python3
"""P3.8h — Prove one resistor + 2-switch attenuator unit (DRC + unique LVS).

Pattern from BiasLeaf (LVS-clean): Via12 on resistor pads (l≥10 µm), M2-only
signal routes, no M1 stub through a p+ ring wall, no south signal pin next to gnd.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)

import pya  # noqa: E402
from build_rx_lna_leaves import (  # noqa: E402
    L_MOS, NG_SW, W_SW, _RouteLeaf, q,
)

# l=10 µm, w for ≈820 Ω (ρ=260): w=260*10/820≈3.17
R_OHMS = 820.0
R_W = 3.17
R_L = 10.0


class AttUnitLeaf(_RouteLeaf):
    """One rppd + two series nmos. Ports: rin, out, ga, gb, gnd."""

    PORTS = ["rin", "out", "ga", "gb", "gnd"]

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell("rx_lna_att_unit")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        sw = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})
        r = self.pcell("rppd", {
            "R": f"{R_OHMS:g}", "w": f"{R_W:g}u", "l": f"{R_L:g}u",
            "b": 0, "Calculate": "R", **nog})

        bb_r, t_r = self.place(c, r, 60.0, 50.0)
        bb_a, t_a = self.place(c, sw, 120.0, 50.0)
        bb_b, t_b = self.place(c, sw, 190.0, 50.0)
        ha = self._nmos_hooks(c, vs12, sw, t_a)
        hb = self._nmos_hooks(c, vs12, sw, t_b)
        for h in (ha, hb):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])

        def gate_via(h, side):
            gx, gy = self._gate_off_activ(
                c, h["gates"], h["at"], h["al"], h["ar"], side)
            gx2 = q(h["al"] - 6.0) if side == "west" else q(h["ar"] + 6.0)
            self.box_m1(c, min(gx, gx2) - 0.40, gy - 0.40,
                        max(gx, gx2) + 0.40, gy + 0.40)
            self._via12(c, vs12, gx2, gy)
            self.box_m2(c, gx2 - 0.50, gy - 0.50, gx2 + 0.50, gy + 0.50)
            h["gx"], h["gy"] = q(gx2), q(gy)

        gate_via(ha, "west")
        gate_via(hb, "east")

        bot, top = self._r_terms(r, t_r)

        def rc(b):
            return q(0.5 * (b.left + b.right)), q(0.5 * (b.bottom + b.top))

        xt, yt = rc(top)
        xb, yb = rc(bot)
        self._via12(c, vs12, xt, yt)
        self._via12(c, vs12, xb, yb)
        for vx, vy in ((xt, yt), (xb, yb),
                       (ha["sx"], ha["sy"]), (ha["dx"], ha["dy"]),
                       (hb["sx"], hb["sy"]), (hb["dx"], hb["dy"])):
            self.box_m2(c, vx - 0.50, vy - 0.50, vx + 0.50, vy + 0.50)

        def m2_strip(pts, w=0.60):
            """Axis-aligned M2 strip; overlapping segments (no notch gap)."""
            h = 0.5 * w
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                self.box_m2(c, min(x0, x1) - h, min(y0, y1) - h,
                            max(x0, x1) + h, max(y0, y1) + h)

        # ntap: R bot → SW_a source. w ≥ |yb-sy| so parallel runs merge (M2.b) [P3.8h]
        x_jog = q(xb - 4.0)
        w_nt = max(0.70, abs(yb - ha["sy"]) + 0.10)
        m2_strip([(xb, yb), (x_jog, yb), (x_jog, ha["sy"]),
                  (ha["sx"], ha["sy"])], w=w_nt)

        # mid: drain_a → source_b
        mid_y = q(0.5 * (ha["dy"] + hb["sy"]))
        m2_strip([(ha["dx"], ha["dy"]), (ha["dx"], mid_y),
                  (hb["sx"], mid_y), (hb["sx"], hb["sy"])])

        bbs = [bb_r, bb_a, bb_b]
        ymax = max(b.top for b in bbs)
        ymin = min(b.bottom for b in bbs)
        core_l = min(b.left for b in bbs) - 4.0
        core_b = ymin - 6.0
        core_r = max(b.right for b in bbs) + 4.0
        core_t = ymax + 8.0
        pin_w = q(core_l - 2.0)
        pin_e = q(core_r + 2.0)
        pin_s = q(core_b - 2.0)

        # rin → R top
        y_rin = q(yt + 3.0)
        m2_strip([(xt, yt), (xt, y_rin), (pin_w, y_rin)])
        self.pin_m2(c, pin_w, y_rin, "rin")
        self.faces["rin"] = (pin_w, y_rin)

        # ga / gb / out: parallel horizontals at device Y (LVS-proven) [P3.8h]
        m2_strip([(ha["gx"], ha["gy"]), (pin_w, ha["gy"])], w=0.50)
        self.pin_m2(c, pin_w, ha["gy"], "ga")
        self.faces["ga"] = (pin_w, ha["gy"])

        # gb at gy; out lifted ≥2.5 µm above dy so parallel M2 clears M2.b [P3.8h]
        m2_strip([(hb["gx"], hb["gy"]), (pin_e + 0.40, hb["gy"])], w=0.60)
        self.pin_m2(c, pin_e, hb["gy"], "gb")
        self.faces["gb"] = (pin_e, hb["gy"])

        y_out = q(hb["dy"] + 2.5)
        m2_strip([(hb["dx"], hb["dy"]), (hb["dx"], y_out),
                  (pin_e + 0.40, y_out)], w=0.60)
        self.pin_m2(c, pin_e, y_out, "out")
        self.faces["out"] = (pin_e, y_out)

        # gnd: ptap south of SW, M2 to south pin (not bridged to sources)
        gap = 3.0
        tap_y = q(min(ha["ab"], hb["ab"]) - gap - 0.4)
        tap_x0 = q(min(ha["al"], hb["al"]) - 1.0)
        tap_x1 = q(max(ha["ar"], hb["ar"]) + 1.0)
        self.ptap_bar(c, tap_x0, tap_y - 0.4, tap_x1, tap_y + 0.4)
        tap_cx = q(0.5 * (tap_x0 + tap_x1))
        self._via12(c, vs12, tap_cx, tap_y)
        self.box_m2(c, tap_cx - 0.50, tap_y - 0.50, tap_cx + 0.50, tap_y + 0.50)
        m2_strip([(tap_cx, tap_y), (tap_cx, pin_s)])
        self.pin_m2(c, tap_cx, pin_s, "gnd")
        self.faces["gnd"] = (tap_cx, pin_s)

        open(os.path.join(OUT, "rx_lna_att_unit.spice"), "w").write(
            "* rx_lna_att_unit — R + 2 series SW [P3.8h]\n"
            ".subckt rx_lna_att_unit rin out ga gb gnd\n"
            f"Rr rin ntap gnd rppd w={R_W:g}u l={R_L:g}u ps=0u b=0 m=1\n"
            f"Msw_a mid ga ntap gnd sg13_lv_nmos "
            f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1\n"
            f"Msw_b out gb mid gnd sg13_lv_nmos "
            f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1\n"
            ".ends\n"
        )
        return self._write("rx_lna_att_unit", c)


if __name__ == "__main__":
    gds, area = AttUnitLeaf().build()
    print(f"unit area={area:.4f} mm2 gds={gds}", flush=True)
