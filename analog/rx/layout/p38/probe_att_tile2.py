#!/usr/bin/env python3
"""P3.8h bisect: two R+2SW tiles + spines, no invs."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)

from build_rx_lna_leaves import (  # noqa: E402
    AttLeaf, L_MOS, NG_SW, W_SW, q,
)


class T2(AttLeaf):
    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell("rx_lna_att_t2")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        sw = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})
        ohms, w, l = self.RPPD["rs6"]
        rp = self.pcell("rppd", {
            "R": f"{ohms:g}", "w": f"{w:g}u", "l": f"{l:g}u",
            "b": 0, "Calculate": "R", **nog})

        x_r, x_a, x_b = 40.0, 100.0, 165.0
        rows = [50.0, 100.0]
        bbs, taps = [], []
        for y in rows:
            bb_r, t_r = self.place(c, rp, x_r, y)
            bb_a, ha = self._place_sw(c, vs12, sw, x_a, y, "west")
            bb_b, hb = self._place_sw(c, vs12, sw, x_b, y, "east")
            rb, rt = self._r_onpad(c, vs12, rp, t_r)
            bbs += [bb_r, bb_a, bb_b]
            taps.append((rb, rt, ha, hb))
            mid_y = q(0.5 * (ha["dy"] + hb["sy"]))
            self._m2_strip(c, [
                (ha["dx"], ha["dy"]), (ha["dx"], mid_y),
                (hb["sx"], mid_y), (hb["sx"], hb["sy"]),
            ])
            x_jog = q(rb[0] - 4.0)
            w_nt = max(0.70, abs(rb[1] - ha["sy"]) + 0.10)
            self._m2_strip(c, [
                rb, (x_jog, rb[1]), (x_jog, ha["sy"]), (ha["sx"], ha["sy"]),
            ], w=w_nt)

        y_gate_max = max(max(t[2]["gy"], t[3]["gy"]) for t in taps)
        y_att = q(max(max(t[1][1] for t in taps), y_gate_max) + 5.0)
        core_l = min(b.left for b in bbs) - 4.0
        pin_w = q(core_l - 2.0)
        # spine WEST of pin_w — R lift must not cross ga horizontals [P3.8h]
        spine_x = q(pin_w - 3.0)
        for rb, rt, ha, hb in taps:
            # Jog west BELOW gate Y, then up at spine (west of pin_w) [P3.8h]
            y_jog = q(min(rt[1], ha["gy"] - 2.0))
            self._m2_strip(c, [
                (rt[0], rt[1]), (rt[0], y_jog), (spine_x, y_jog),
                (spine_x, y_att),
            ])
        y_rf = q(max(max(t[3]["dy"] for t in taps), y_gate_max) + 8.0)
        rf_x = q(x_b + 25.0)
        for rb, rt, ha, hb in taps:
            self._m2_strip(c, [
                (hb["dx"], hb["dy"]), (hb["dx"], y_rf), (rf_x, y_rf),
            ], w=0.60)

        ab_min = min(t[2]["ab"] for t in taps)
        tap_y = q(ab_min - 3.4)
        self.ptap_bar(c, x_a - 5.0, tap_y - 0.4, x_b + 30.0, tap_y + 0.4)
        tap_cx = q(0.5 * (x_a + x_b))
        self._via12(c, vs12, tap_cx, tap_y)
        self.box_m2(c, tap_cx - 0.50, tap_y - 0.50, tap_cx + 0.50, tap_y + 0.50)

        core_b = tap_y - 4.0
        core_r = max(b.right for b in bbs) + 4.0
        core_t = max(y_att, y_rf) + 4.0
        pin_e = q(core_r + 2.0)
        pin_s = q(core_b - 2.0)

        self._m2_strip(c, [(spine_x, y_att), (pin_w, y_att)])
        self.pin_m2(c, pin_w, y_att, "att_in")
        self.faces["att_in"] = (pin_w, y_att)
        self._m2_strip(c, [(rf_x, y_rf), (pin_e, y_rf)])
        self.pin_m2(c, pin_e, y_rf, "rf_out")
        self.faces["rf_out"] = (pin_e, y_rf)
        for i, (rb, rt, ha, hb) in enumerate(taps):
            self._m2_strip(c, [(ha["gx"], ha["gy"]), (pin_w, ha["gy"])], w=0.50)
            self.pin_m2(c, pin_w, ha["gy"], f"ga{i}")
            self.faces[f"ga{i}"] = (pin_w, ha["gy"])
            y_gb = q(hb["gy"] + 2.5)
            x_gb = q(max(hb["ar"] + 8.0, rf_x + 3.0))
            self._m2_strip(c, [
                (hb["gx"], hb["gy"]), (x_gb, hb["gy"]), (x_gb, y_gb),
                (pin_e, y_gb),
            ], w=0.50)
            self.pin_m2(c, pin_e, y_gb, f"gb{i}")
            self.faces[f"gb{i}"] = (pin_e, y_gb)

        self._m2_strip(c, [(tap_cx, tap_y), (tap_cx, pin_s)])
        self.pin_m2(c, tap_cx, pin_s, "gnd")
        self.faces["gnd"] = (tap_cx, pin_s)

        open(os.path.join(OUT, "rx_lna_att_t2.spice"), "w").write(
            "* two tiles\n"
            ".subckt rx_lna_att_t2 att_in rf_out ga0 gb0 ga1 gb1 gnd\n"
            f"Rr0 att_in n0 gnd rppd w={w:g}u l={l:g}u ps=0u b=0 m=1\n"
            f"Rr1 att_in n1 gnd rppd w={w:g}u l={l:g}u ps=0u b=0 m=1\n"
            f"Ma0 mid0 ga0 n0 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u "
            f"ng={NG_SW} m=1\n"
            f"Mb0 rf_out gb0 mid0 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u "
            f"ng={NG_SW} m=1\n"
            f"Ma1 mid1 ga1 n1 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u "
            f"ng={NG_SW} m=1\n"
            f"Mb1 rf_out gb1 mid1 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u "
            f"ng={NG_SW} m=1\n"
            ".ends\n"
        )
        return self._write("rx_lna_att_t2", c)


if __name__ == "__main__":
    gds, area = T2().build()
    print(f"t2 area={area:.4f}", flush=True)
