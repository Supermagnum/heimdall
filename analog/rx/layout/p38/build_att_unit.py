#!/usr/bin/env python3
"""P3.8i — Attenuator unit cells (R+2SW and SW2) for hierarchical tile.

M2-only signals; Via12 on R pads; l≥10 µm for short rppd; no p+ frame ring.
"""
from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)

import pya  # noqa: E402
from build_rx_lna_leaves import (  # noqa: E402
    L_MOS, NG_SW, RS6, RS12, RS24, W_SW, _RouteLeaf, q, rppd_l,
)


def rppd_wl(ohms: float) -> tuple[float, float]:
    """l≥10 µm; w = 260*l/R so Via12-on-pad does not merge ends [P3.8h]."""
    l = max(10.0, rppd_l(ohms, 1.0))
    w = round(260.0 * l / float(ohms), 3)
    return w, l


class AttUnitLeaf(_RouteLeaf):
    """One rppd + two series nmos. Ports: rin, out, ga, gb, gnd."""

    PORTS = ["rin", "out", "ga", "gb", "gnd"]

    def __init__(self, cell_name: str, ohms: float):
        super().__init__()
        self.cell_name = cell_name
        self.ohms = float(ohms)
        self.r_w, self.r_l = rppd_wl(self.ohms)

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell(self.cell_name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        sw = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})
        r = self.pcell("rppd", {
            "R": f"{self.ohms:g}", "w": f"{self.r_w:g}u", "l": f"{self.r_l:g}u",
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
            h = 0.5 * w
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if abs(x0 - x1) >= 0.05 and abs(y0 - y1) >= 0.05:
                    self.box_m2(c, x0 - h, min(y0, y1) - h,
                                x0 + h, max(y0, y1) + h)
                    self.box_m2(c, min(x0, x1) - h, y1 - h,
                                max(x0, x1) + h, y1 + h)
                else:
                    self.box_m2(c, min(x0, x1) - h, min(y0, y1) - h,
                                max(x0, x1) + h, max(y0, y1) + h)

        x_jog = q(xb - 4.0)
        w_nt = max(0.70, abs(yb - ha["sy"]) + 0.10)
        m2_strip([(xb, yb), (x_jog, yb), (x_jog, ha["sy"]),
                  (ha["sx"], ha["sy"])], w=w_nt)
        mid_y = q(0.5 * (ha["dy"] + hb["sy"]))
        m2_strip([(ha["dx"], ha["dy"]), (ha["dx"], mid_y),
                  (hb["sx"], mid_y), (hb["sx"], hb["sy"])], w=2.0)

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

        y_rin = q(yt + 3.0)
        m2_strip([(xt, yt), (xt, y_rin), (pin_w, y_rin)], w=2.0)
        self.pin_m2(c, pin_w, y_rin, "rin")
        self.faces["rin"] = (pin_w, y_rin)

        m2_strip([(ha["gx"], ha["gy"]), (pin_w, ha["gy"])], w=0.50)
        self.pin_m2(c, pin_w, ha["gy"], "ga")
        self.faces["ga"] = (pin_w, ha["gy"])

        m2_strip([(hb["gx"], hb["gy"]), (pin_e + 0.40, hb["gy"])], w=0.60)
        self.pin_m2(c, pin_e, hb["gy"], "gb")
        self.faces["gb"] = (pin_e, hb["gy"])

        y_out = q(hb["dy"] + 2.5)
        m2_strip([(hb["dx"], hb["dy"]), (hb["dx"], y_out),
                  (pin_e + 0.40, y_out)], w=2.0)
        self.pin_m2(c, pin_e, y_out, "out")
        self.faces["out"] = (pin_e, y_out)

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

        open(os.path.join(OUT, f"{self.cell_name}.spice"), "w").write(
            f"* {self.cell_name} — R + 2 series SW [P3.8i]\n"
            f".subckt {self.cell_name} rin out ga gb gnd\n"
            f"Rr rin ntap gnd rppd w={self.r_w:g}u l={self.r_l:g}u "
            f"ps=0u b=0 m=1\n"
            f"Msw_a mid ga ntap gnd sg13_lv_nmos "
            f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1\n"
            f"Msw_b out gb mid gnd sg13_lv_nmos "
            f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1\n"
            ".ends\n"
        )
        return self._write(self.cell_name, c)


class Sw2UnitLeaf(_RouteLeaf):
    """Two series nmos (direct attenuator path). Ports: rin, out, ga, gb, gnd."""

    PORTS = ["rin", "out", "ga", "gb", "gnd"]

    def __init__(self, cell_name: str = "rx_lna_att_sw2"):
        super().__init__()
        self.cell_name = cell_name

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell(self.cell_name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        sw = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})

        bb_a, t_a = self.place(c, sw, 60.0, 50.0)
        bb_b, t_b = self.place(c, sw, 130.0, 50.0)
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
        for vx, vy in ((ha["sx"], ha["sy"]), (ha["dx"], ha["dy"]),
                       (hb["sx"], hb["sy"]), (hb["dx"], hb["dy"])):
            self.box_m2(c, vx - 0.50, vy - 0.50, vx + 0.50, vy + 0.50)

        def m2_strip(pts, w=0.60):
            h = 0.5 * w
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if abs(x0 - x1) >= 0.05 and abs(y0 - y1) >= 0.05:
                    self.box_m2(c, x0 - h, min(y0, y1) - h,
                                x0 + h, max(y0, y1) + h)
                    self.box_m2(c, min(x0, x1) - h, y1 - h,
                                max(x0, x1) + h, y1 + h)
                else:
                    self.box_m2(c, min(x0, x1) - h, min(y0, y1) - h,
                                max(x0, x1) + h, max(y0, y1) + h)

        # rin → SW_a source
        pin_w = q(min(bb_a.left, bb_b.left) - 6.0)
        pin_e = q(max(bb_a.right, bb_b.right) + 6.0)
        # 0 dB straps. 2.0 um extracted 21.3 ohm on the mid strap.
        # Clearance to the next M2 is 1.75 um, so 2.8 um stays clear.
        # Gate straps stay 0.50 / 0.60 um. A 3.0 um strap with a 4.0 um
        # parent strap shorted g1 to gnd.
        m2_strip([(ha["sx"], ha["sy"]), (pin_w, ha["sy"])], w=2.8)
        self.pin_m2(c, pin_w, ha["sy"], "rin")
        self.faces["rin"] = (pin_w, ha["sy"])

        mid_y = q(0.5 * (ha["dy"] + hb["sy"]))
        m2_strip([(ha["dx"], ha["dy"]), (ha["dx"], mid_y),
                  (hb["sx"], mid_y), (hb["sx"], hb["sy"])], w=2.8)

        m2_strip([(ha["gx"], ha["gy"]), (pin_w, ha["gy"])], w=0.50)
        self.pin_m2(c, pin_w, ha["gy"], "ga")
        self.faces["ga"] = (pin_w, ha["gy"])

        m2_strip([(hb["gx"], hb["gy"]), (pin_e + 0.40, hb["gy"])], w=0.60)
        self.pin_m2(c, pin_e, hb["gy"], "gb")
        self.faces["gb"] = (pin_e, hb["gy"])

        y_out = q(hb["dy"] + 2.5)
        m2_strip([(hb["dx"], hb["dy"]), (hb["dx"], y_out),
                  (pin_e + 0.40, y_out)], w=2.8)
        self.pin_m2(c, pin_e, y_out, "out")
        self.faces["out"] = (pin_e, y_out)

        gap = 3.0
        tap_y = q(min(ha["ab"], hb["ab"]) - gap - 0.4)
        tap_x0 = q(min(ha["al"], hb["al"]) - 1.0)
        tap_x1 = q(max(ha["ar"], hb["ar"]) + 1.0)
        self.ptap_bar(c, tap_x0, tap_y - 0.4, tap_x1, tap_y + 0.4)
        tap_cx = q(0.5 * (tap_x0 + tap_x1))
        self._via12(c, vs12, tap_cx, tap_y)
        self.box_m2(c, tap_cx - 0.50, tap_y - 0.50, tap_cx + 0.50, tap_y + 0.50)
        pin_s = q(tap_y - 4.0)
        m2_strip([(tap_cx, tap_y), (tap_cx, pin_s)])
        self.pin_m2(c, tap_cx, pin_s, "gnd")
        self.faces["gnd"] = (tap_cx, pin_s)

        open(os.path.join(OUT, f"{self.cell_name}.spice"), "w").write(
            f"* {self.cell_name} — 2 series SW [P3.8i]\n"
            f".subckt {self.cell_name} rin out ga gb gnd\n"
            f"Msw_a mid ga rin gnd sg13_lv_nmos "
            f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1\n"
            f"Msw_b out gb mid gnd sg13_lv_nmos "
            f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1\n"
            ".ends\n"
        )
        return self._write(self.cell_name, c)


def build_all_units() -> list[tuple[str, float]]:
    """Build rs6/rs12/rs24 units + sw2. Returns (name, area) list."""
    specs = [
        ("rx_lna_att_unit", RS6),  # keep proven name as rs6 alias
        ("rx_lna_att_unit_rs6", RS6),
        ("rx_lna_att_unit_rs12", RS12),
        ("rx_lna_att_unit_rs24", RS24),
    ]
    out = []
    for name, ohms in specs:
        gds, area = AttUnitLeaf(name, ohms).build()
        out.append((name, area))
        print(f"unit {name} area={area:.4f} gds={gds}", flush=True)
    gds, area = Sw2UnitLeaf().build()
    out.append(("rx_lna_att_sw2", area))
    print(f"unit rx_lna_att_sw2 area={area:.4f} gds={gds}", flush=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="build all unit variants")
    ap.add_argument("--name", default="rx_lna_att_unit")
    ap.add_argument("--ohms", type=float, default=RS6)
    ap.add_argument("--sw2", action="store_true")
    args = ap.parse_args()
    if args.all:
        build_all_units()
    elif args.sw2:
        gds, area = Sw2UnitLeaf(args.name).build()
        print(f"unit area={area:.4f} mm2 gds={gds}", flush=True)
    else:
        gds, area = AttUnitLeaf(args.name, args.ohms).build()
        print(f"unit area={area:.4f} mm2 gds={gds}", flush=True)
