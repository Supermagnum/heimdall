#!/usr/bin/env python3
"""P3.8m — RX mixer switch leaf and VHF/UHF parents [GDS].

Switch unit: sg13_lv_nmos w=40u l=0.13u ng=8. Ports rf, lo, bb, gnd.
M2 face pins, own p+ ring. Parents place the switch and route on M2/M3.
TIA ports stay open; TIA layout is the next run.

Run inside the container:
  python3 -u build_rx_mixer.py
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_rx_lna_leaves as L  # noqa: E402
import pya  # noqa: E402

OUT = L.OUT
W_SW, NG_SW, L_MOS = 40.0, 8, 0.13


class SwitchLeaf(L._RouteLeaf):
    """One mixer switch. Drain=rf, gate=lo, source=bb, bulk=gnd."""

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell("rx_mix_sw")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nmos = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1,
            "guardRingType": "none",
        })
        bb, t = self.place(c, nmos, 16.0, 16.0)
        h = self._nmos_hooks(c, vs12, nmos, t)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = L.q(h[k])
        gx, gy = self._gate_off_activ(
            c, h["gates"], h["at"], h["al"], h["ar"], "west")
        self._via12(c, vs12, gx, gy)
        gx, gy = L.q(gx), L.q(gy)

        core_l = min(bb.left, gx) - 1.0
        core_b = h["sy"] - 1.0
        core_r = bb.right + 1.0
        core_t = max(bb.top, gy) + 1.0
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=True)

        # rf leaves north on the drain column. A west strap crossed the lo riser.
        self.box_m2(c, h["dx"] - 0.25, h["dy"] - 0.25, h["dx"] + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, h["dx"], fr["pin_n"], "rf")
        self.faces["rf"] = (h["dx"], fr["pin_n"])

        # bb: source south of the ring gap, then east.
        y_bb = L.q(h["sy"])
        self.box_m2(c, h["sx"] - 0.25, y_bb - 0.25, fr["pin_e"] + 0.25, y_bb + 0.25)
        self.pin_m2(c, fr["pin_e"], y_bb, "bb")
        self.faces["bb"] = (fr["pin_e"], y_bb)

        # lo: gate west, then north.
        self.box_m2(c, gx - 0.25, gy - 0.25, gx + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, gx, fr["pin_n"], "lo")
        self.faces["lo"] = (gx, fr["pin_n"])

        # gnd on the south ring.
        gxnd = L.q(0.5 * (fr["ox0"] + fr["ox1"]))
        self.box_m2(c, gxnd - 0.25, fr["pin_s"] - 0.25, gxnd + 0.25, fr["oy0"] + 0.25)
        self._via12(c, vs12, gxnd, L.q(0.5 * (fr["oy0"] + fr["iy0"])))
        self.pin_m2(c, gxnd, fr["pin_s"], "gnd")
        self.faces["gnd"] = (gxnd, fr["pin_s"])

        open(os.path.join(OUT, "rx_mix_sw.spice"), "w").write(
            "* rx_mix_sw P3.8m\n"
            ".subckt rx_mix_sw rf lo bb gnd\n"
            f"Msw rf lo bb gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u "
            f"ng={NG_SW} m=1\n"
            ".ends\n"
        )
        return self._write("rx_mix_sw", c)


class ResLeaf(L._RouteLeaf):
    """Two-terminal rppd. Length is at least 6 um so the end vias stay apart."""

    def build(self, name: str, ohms: float):
        self._out = OUT
        self._init_route()
        self.faces = {}
        c = self.ly.create_cell(name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        w = 2.0
        length = max(6.0, L.rppd_l(ohms, w))
        # Keep the schematic ohms: widen if the 6 um floor would drop R.
        if L.rppd_l(ohms, w) < 6.0:
            w = round(260.0 * 6.0 / ohms, 3)
            length = 6.0
        dev = self.pcell("rppd", {
            "R": f"{ohms:g}", "w": f"{w:g}u", "l": f"{length:g}u",
            "b": 0, "Calculate": "R", "guardRingType": "none",
        })
        bb, t = self.place(c, dev, 12.0, 12.0)
        bot, top = self._r_terms(dev, t)
        xb = L.q(0.5 * (bot.left + bot.right))
        yb = L.q(0.5 * (bot.bottom + bot.top))
        xt = L.q(0.5 * (top.left + top.right))
        yt = L.q(0.5 * (top.bottom + top.top))
        self._via12(c, vs12, xb, yb)
        self._via12(c, vs12, xt, yt)
        fr = self.frame_pins(
            c, bb.left - 1.0, bb.bottom - 1.0, bb.right + 1.0, bb.top + 1.0,
            ring=True)
        self.box_m2(c, xb - 0.25, fr["pin_s"] - 0.25, xb + 0.25, yb + 0.25)
        self.pin_m2(c, xb, fr["pin_s"], "a")
        self.faces["a"] = (xb, fr["pin_s"])
        self.box_m2(c, xt - 0.25, yt - 0.25, xt + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, xt, fr["pin_n"], "b")
        self.faces["b"] = (xt, fr["pin_n"])
        # gnd exits east on the ring. A south stub crosses the a pin [P3.8m].
        yg = L.q(0.5 * (fr["oy0"] + fr["iy0"]))
        self._via12(c, vs12, L.q(0.5 * (fr["ox1"] + fr["ix1"])), yg)
        self.box_m2(c, fr["ox1"] - 0.25, yg - 0.25, fr["pin_e"] + 0.25, yg + 0.25)
        self.pin_m2(c, fr["pin_e"], yg, "gnd")
        self.faces["gnd"] = (fr["pin_e"], yg)
        open(os.path.join(OUT, f"{name}.spice"), "w").write(
            f"* {name} P3.8m\n"
            f".subckt {name} a b gnd\n"
            f"Rr a b gnd rppd w={w:g}u l={length:g}u ps=0u b=0 m=1\n"
            ".ends\n"
        )
        return self._write(name, c)


class CapLeaf(L._RouteLeaf):
    """rfcmim leaf. PLUS and MINUS come out on M2; TIE joins the gnd ring."""

    def build(self, name: str, c_pf: float):
        self._out = OUT
        self._init_route()
        self.faces = {}
        c = self.ly.create_cell(name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        w, length = L.mim_wl(c_pf)
        dev = self.pcell("rfcmim", {"w": w, "l": length, "wfeed": "5.0u"})
        bb, t = self.place(c, dev, 14.0, 14.0)
        pins = {}
        for s in self.ly.cell(dev).shapes(self.ly.layer(63, 0)).each():
            if s.is_text() and s.text.string in ("PLUS", "MINUS", "TIE"):
                dbu = self.ly.dbu
                pt = t.trans(pya.Point(int(s.text.x), int(s.text.y)))
                pins[s.text.string] = (L.q(pt.x * dbu), L.q(pt.y * dbu))
        if set(pins) != {"PLUS", "MINUS", "TIE"}:
            raise RuntimeError(f"rfcmim pins {pins}")
        # MIM terminals are Metal5. Land M2-M5 and bring M2 to the face.
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        # PLUS is the TM1 feed; MINUS is the Metal5 plate [rfcmim pins].
        vs2tm1 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 2, "vt1_rows": 2,
        })
        fr = self.frame_pins(
            c, bb.left - 2.0, bb.bottom - 2.0, bb.right + 2.0, bb.top + 2.0,
            ring=True)
        for net, stack, pin_x in (
            ("plus", vs2tm1, fr["pin_w"]),
            ("minus", vs25, fr["pin_e"]),
        ):
            px, py = pins["PLUS" if net == "plus" else "MINUS"]
            self.place(c, stack, px, py)
            self.box_m2(c, min(px, pin_x) - 0.3, py - 0.3,
                        max(px, pin_x) + 0.3, py + 0.3)
            self.pin_m2(c, pin_x, py, net)
            self.faces[net] = (pin_x, py)
        tx, ty = pins["TIE"]
        self._via12(c, vs12, tx, ty)
        self.box_m1(c, tx - 0.3, min(ty, fr["iy0"]) - 0.2,
                    tx + 0.3, max(ty, fr["iy0"]) + 0.2)
        gx = L.q(0.5 * (fr["ox0"] + fr["ox1"]))
        self.pin_m2(c, gx, fr["pin_s"], "gnd")
        self.faces["gnd"] = (gx, fr["pin_s"])
        self.box_m2(c, gx - 0.25, fr["pin_s"] - 0.25, gx + 0.25, fr["oy0"] + 0.25)
        self._via12(c, vs12, gx, L.q(0.5 * (fr["oy0"] + fr["iy0"])))
        open(os.path.join(OUT, f"{name}.spice"), "w").write(
            f"* {name} P3.8m\n"
            f".subckt {name} plus minus gnd\n"
            f"Cc plus minus gnd rfcmim w={w} l={length} wfeed=5u m=1\n"
            ".ends\n"
        )
        return self._write(name, c)


class InvLeaf(L._RouteLeaf):
    """UHF LO inverter. PMOS w=4u, NMOS w=2u, l=0.13u."""

    def build(self):
        self._out = OUT
        self._init_route()
        self.faces = {}
        c = self.ly.create_cell("rx_mix_inv")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nmos = self.pcell("nmos", {
            "w": "2u", "l": "0.13u", "ng": 1, "m": 1, "guardRingType": "none",
        })
        pmos = self.pcell("pmos", {
            "w": "4u", "l": "0.13u", "ng": 1, "m": 1, "guardRingType": "none",
        })
        bb_n, tn = self.place(c, nmos, 16.0, 14.0)
        bb_p, tp = self.place(c, pmos, 16.0, bb_n.top + 6.0)
        hn = self._nmos_hooks(c, vs12, nmos, tn)
        hp = self._pmos_hooks(c, vs12, pmos, tp)
        for h in (hn, hp):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = L.q(h[k])
        gn = self._gate_off_activ(c, hn["gates"], hn["at"], hn["al"], hn["ar"], "west")
        gp = self._gate_off_activ(c, hp["gates"], hp["at"], hp["al"], hp["ar"], "west")
        self._via12(c, vs12, gn[0], gn[1])
        self._via12(c, vs12, gp[0], gp[1])
        # drains tied as the inverter output
        self.box_m2(c, hn["dx"] - 0.25, hn["dy"] - 0.25, hn["dx"] + 0.25, hp["dy"] + 0.25)
        self.box_m2(c, min(hn["dx"], hp["dx"]) - 0.25, hp["dy"] - 0.25,
                    max(hn["dx"], hp["dx"]) + 0.25, hp["dy"] + 0.25)
        # gates tied
        gx = L.q(min(gn[0], gp[0]))
        self.box_m2(c, gx - 0.25, min(gn[1], gp[1]) - 0.25, gx + 0.25, max(gn[1], gp[1]) + 0.25)
        # nwell tap to the PMOS source
        ntap = self.pcell("ntap1", {"w": "1u", "l": "1u"})
        bb_t, tt = self.place(c, ntap, bb_p.right + 3.0, bb_p.bottom)
        tx = L.q(0.5 * (bb_t.left + bb_t.right))
        ty = L.q(0.5 * (bb_t.bottom + bb_t.top))
        # PMOS nwell and ntap nwell do not touch; bridge them so the bulk is vdd.
        c.shapes(self.ly.layer(31, 0)).insert(pya.DBox(
            bb_p.left - 0.4, min(bb_p.bottom, bb_t.bottom) - 0.4,
            bb_t.right + 0.4, max(bb_p.top, bb_t.top) + 0.4))
        self._via12(c, vs12, tx, ty)
        self.box_m2(c, min(tx, hp["sx"]) - 0.25, hp["sy"] - 0.25,
                    max(tx, hp["sx"]) + 0.25, hp["sy"] + 0.25)
        self.box_m2(c, tx - 0.25, min(ty, hp["sy"]) - 0.25, tx + 0.25, max(ty, hp["sy"]) + 0.25)

        core_l = min(bb_n.left, gx) - 1.5
        core_b = hn["sy"] - 1.5
        core_r = bb_t.right + 1.5
        core_t = hp["sy"] + 1.5
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=True)
        self.box_m2(c, gx - 0.25, gn[1] - 0.25, fr["pin_w"] - 0.0, gn[1] + 0.25)
        self.pin_m2(c, fr["pin_w"], gn[1], "in")
        self.faces["in"] = (fr["pin_w"], gn[1])
        y_out = L.q(0.5 * (hn["dy"] + hp["dy"]))
        self.box_m2(c, hn["dx"] - 0.25, y_out - 0.25, fr["pin_e"] + 0.25, y_out + 0.25)
        self.pin_m2(c, fr["pin_e"], y_out, "out")
        self.faces["out"] = (fr["pin_e"], y_out)
        self.box_m2(c, hp["sx"] - 0.25, hp["sy"] - 0.25, hp["sx"] + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, hp["sx"], fr["pin_n"], "vdd")
        self.faces["vdd"] = (hp["sx"], fr["pin_n"])
        # Ring via sits on the source column so the M2 strap does not
        # leave an M2.b gap beside the via pad [P3.8m].
        y_ring = L.q(0.5 * (fr["oy0"] + fr["iy0"]))
        self.box_m2(c, hn["sx"] - 0.3, fr["pin_s"] - 0.3, hn["sx"] + 0.3, hn["sy"] + 0.3)
        self._via12(c, vs12, hn["sx"], y_ring)
        self.pin_m2(c, hn["sx"], fr["pin_s"], "gnd")
        self.faces["gnd"] = (hn["sx"], fr["pin_s"])
        ptap = self.pcell("ptap1", {"w": "1u", "l": "1u"})
        bb_pt, _tp = self.place(c, ptap, bb_n.left - 3.0, bb_n.bottom)
        px = L.q(0.5 * (bb_pt.left + bb_pt.right))
        py = L.q(0.5 * (bb_pt.bottom + bb_pt.top))
        self._via12(c, vs12, px, py)
        self.box_m2(c, min(px, hn["sx"]) - 0.25, hn["sy"] - 0.25,
                    max(px, hn["sx"]) + 0.25, hn["sy"] + 0.25)
        self.box_m2(c, px - 0.25, min(py, hn["sy"]) - 0.25, px + 0.25, max(py, hn["sy"]) + 0.25)
        # ntap must land on the vdd strap.
        self.box_m1(c, tx - 0.3, ty - 0.3, tx + 0.3, ty + 0.3)
        open(os.path.join(OUT, "rx_mix_inv.spice"), "w").write(
            "* rx_mix_inv P3.8m\n"
            ".subckt rx_mix_inv in out vdd gnd\n"
            "Mp out in vdd vdd sg13_lv_pmos w=4u l=0.13u ng=1 m=1\n"
            "Mn out in gnd gnd sg13_lv_nmos w=2u l=0.13u ng=1 m=1\n"
            ".ends\n"
        )
        return self._write("rx_mix_inv", c)


class MixTop(L._RouteLeaf):
    """Parent mixer. TIA is not laid out; vg_* stay as face pins."""

    def _pins_of(self, cell_name):
        pins = {}
        cell = self.ly.cell(cell_name)
        for s in cell.shapes(self.ly.layer(10, 25)).each():
            if s.is_text():
                pins[s.text.string] = (
                    L.q(s.text.x * self.ly.dbu), L.q(s.text.y * self.ly.dbu))
        return pins

    def _put(self, parent, cell_name, x, y):
        cell = self.ly.cell(cell_name)
        parent.insert(pya.DCellInstArray(
            cell.cell_index(), pya.DTrans(pya.DVector(x, y))))
        out = {}
        for name, (px, py) in self._pins_of(cell_name).items():
            out[name] = (L.q(px + x), L.q(py + y))
        return out

    def _m2(self, c, x0, y0, x1, y1, w=0.5):
        h = 0.5 * w
        x0, y0, x1, y1 = L.q(x0), L.q(y0), L.q(x1), L.q(y1)
        if abs(x0 - x1) >= 0.05:
            self.box_m2(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
        if abs(y0 - y1) >= 0.05:
            self.box_m2(c, x1 - h, min(y0, y1) - h, x1 + h, max(y0, y1) + h)

    def _m3(self, c, x0, y0, x1, y1, w=0.5):
        h = 0.5 * w
        x0, y0, x1, y1 = L.q(x0), L.q(y0), L.q(x1), L.q(y1)
        if abs(x0 - x1) >= 0.05:
            self.box_m3(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
        if abs(y0 - y1) >= 0.05:
            self.box_m3(c, x1 - h, min(y0, y1) - h, x1 + h, max(y0, y1) + h)

    def _to_m3(self, c, vs23, x, y):
        self.box_m2(c, x - 0.3, y - 0.3, x + 0.3, y + 0.3)
        self.place(c, vs23, x, y)

    def build_vhf(self):
        self._out = OUT
        self._init_route()
        for name in ("rx_mix_sw", "rx_mix_r100", "rx_mix_r141", "rx_mix_r200",
                     "rx_mix_c1"):
            self.ly.read(os.path.join(OUT, f"{name}.gds"))
        c = self.ly.create_cell("rx_mixer_vhf")
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 1, "vn_rows": 1,
        })
        m4 = self.ly.layer(50, 0)
        m5 = self.ly.layer(67, 0)

        def h_m5(x0, x1, y):
            c.shapes(m5).insert(pya.DBox(
                min(x0, x1) - 0.16, y - 0.16, max(x0, x1) + 0.16, y + 0.16))

        def v_m5(x, y0, y1):
            c.shapes(m5).insert(pya.DBox(
                x - 0.16, min(y0, y1) - 0.16, x + 0.16, max(y0, y1) + 0.16))

        # Caps on the south row. LO and vg tracks sit on Metal5 over the
        # switch and resistor rows, so those rows no longer need a channel.
        y_sw_i, y_sw_q = 124.0, 160.0
        y_res_i, y_res_q = 206.0, 236.0
        caps = {}
        for i in range(8):
            caps[f"i{i}"] = self._put(c, "rx_mix_c1", 20.0 + i * 58.0, 8.0)
            caps[f"q{i}"] = self._put(c, "rx_mix_c1", 20.0 + i * 58.0, 66.0)
        sw = {}
        for i in range(8):
            sw[f"i{i}"] = self._put(c, "rx_mix_sw", 36.0 + i * 58.0, y_sw_i)
            sw[f"q{i}"] = self._put(c, "rx_mix_sw", 36.0 + i * 58.0, y_sw_q)
        weights = {
            "i0": (200, "vg_i"), "i1": (141, "vg_i"), "i2": (200, "vg_i"),
            "i4": (200, "vg_ib"), "i5": (141, "vg_ib"), "i6": (200, "vg_ib"),
            "q1": (200, "vg_q"), "q2": (141, "vg_q"), "q3": (200, "vg_q"),
            "q5": (200, "vg_qb"), "q6": (141, "vg_qb"), "q7": (200, "vg_qb"),
        }
        res = {}
        # One resistor per switch column. A packed row made the a straps
        # cross neighbouring baseband risers [P3.8m].
        for key, (ohms, _vg) in weights.items():
            leaf = {100: "rx_mix_r100", 141: "rx_mix_r141", 200: "rx_mix_r200"}[ohms]
            bank, idx = key[0], int(key[1])
            # LO and vg now cross on Metal5, so the weight rows sit just
            # above the Q baseband channel.
            y_res = y_res_i if bank == "i" else y_res_q
            res[key] = self._put(c, leaf, 36.0 + idx * 58.0, y_res)
        # Both isolators stay west of the LO risers. The Q drop used to
        # cross every LO M3 track and short lo0 to rf.
        riso_i = self._put(c, "rx_mix_r100", 6.0, y_res_i)
        riso_q = self._put(c, "rx_mix_r100", 6.0, y_res_q + 32.0)

        # M2 is vertical and M3 is horizontal. A net changes layer only at a via.
        def v_m2(x, y0, y1):
            self._m2(c, x, y0, x, y1)

        def h_m3(x0, x1, y):
            self._m3(c, x0, y, x1, y)

        def via(x, y):
            self._to_m3(c, vs23, x, y)

        y_gnd = 2.0
        gnd_pts = []
        for group in (caps, sw, res):
            for pins in group.values():
                gnd_pts.append(pins["gnd"])
        gnd_pts += [riso_i["gnd"], riso_q["gnd"]]
        for cap in caps.values():
            gnd_pts.append(cap["minus"])
        xs = [p[0] for p in gnd_pts]
        # Occupied verticals are filled while the signal nets are drawn.
        used_x = []

        def claim(x):
            used_x.append(L.q(x))

        gnd_boxes = []

        def free_x(px, py, y_top=None, strap_y=None, column=True):
            # Stay 1 um off claimed columns and off any M2 already drawn,
            # including MIM plus straps that a downward drop would cross.
            if y_top is None:
                y_top = py
            if strap_y is None:
                strap_y = py
            deltas = [0.0]
            step = 1.2
            while step <= 60.0:
                deltas.extend((step, -step))
                step = round(step + 1.2, 2)
            # Leaf pad metal, plus the via pad that sits on it, belongs to
            # this pin. The via box does not reach the pin text.
            pin_box = pya.DBox(px - 0.45, strap_y - 0.45, px + 0.45, strap_y + 0.45)
            own = []
            it = c.begin_shapes_rec(self.ly.layer(10, 0))
            while not it.at_end():
                sh = it.shape()
                if sh.is_box() or sh.is_polygon():
                    bb = sh.polygon.transformed(it.trans()).bbox().to_dtype(
                        self.ly.dbu)
                    if bb.overlaps(pin_box):
                        own.append(bb)
                it.next()
            it = c.begin_shapes_rec(self.ly.layer(10, 0))
            while not it.at_end():
                sh = it.shape()
                if sh.is_box() or sh.is_polygon():
                    bb = sh.polygon.transformed(it.trans()).bbox().to_dtype(
                        self.ly.dbu)
                    if any(bb.overlaps(ob) for ob in own):
                        own.append(bb)
                it.next()
            for delta in deltas:
                xd = L.q(px + delta)
                if any(abs(xd - u) < 1.0 for u in used_x):
                    continue
                # Skip the pin pad itself. The drop runs from just below the
                # strap down to the south bus.
                if column:
                    probe = pya.DBox(
                        xd - 0.46, y_gnd + 0.8, xd + 0.46, y_top - 1.0)
                else:
                    # M4 carries the drop, so only the M2 landing at the
                    # strap height has to be clear.
                    probe = pya.DBox(
                        xd - 0.46, y_top - 0.46, xd + 0.46, y_top + 0.46)
                # The strap from the pin to the column must not cross a
                # signal pad. A west strap from a resistor gnd pin crossed
                # the a riser and shorted the weight to vss [P3.8m].
                if abs(xd - px) >= 0.05:
                    x_lo, x_hi = (px + 0.8, xd) if xd > px else (xd, px - 0.8)
                    strap = pya.DBox(x_lo, strap_y - 0.3, x_hi, strap_y + 0.3)
                else:
                    strap = None
                hit = False
                it = c.begin_shapes_rec(self.ly.layer(10, 0))
                while not it.at_end():
                    sh = it.shape()
                    if sh.is_box() or sh.is_polygon():
                        bb = sh.polygon.transformed(it.trans()).bbox().to_dtype(
                            self.ly.dbu)
                        near_pin = any(bb.overlaps(ob) for ob in own)
                        def covered(box):
                            if box is None or not bb.overlaps(box):
                                return True
                            ov = bb & box
                            return any(ov.left >= gb.left - 0.02
                                       and ov.right <= gb.right + 0.02
                                       and ov.bottom >= gb.bottom - 0.02
                                       and ov.top <= gb.top + 0.02
                                       for gb in gnd_boxes)
                        strap_hit = (strap is not None and bb.overlaps(strap)
                                     and not near_pin)
                        if ((bb.overlaps(probe) and not covered(probe))
                                or (strap_hit and not covered(strap))):
                            hit = True
                            break
                    it.next()
                if not hit:
                    return xd
            raise RuntimeError(f"no free gnd column near {px},{py}")

        y_rfi = y_sw_i + 32.0
        y_rfq = y_sw_q + 34.0
        for i in range(8):
            pi = sw[f"i{i}"]
            pq = sw[f"q{i}"]
            # rf buses are M3. An M2 bus shorted every LO riser that crossed it.
            via(pi["rf"][0], pi["rf"][1])
            self._m3(c, pi["rf"][0], pi["rf"][1], pi["rf"][0], y_rfi)
            via(pq["rf"][0], pq["rf"][1])
            self._m3(c, pq["rf"][0], pq["rf"][1], pq["rf"][0], y_rfq)
            # I channel sits between the I and Q switch rows. A Q channel
            # below the I row made the Q bb strap cross the I bb riser.
            for bank, pins, y_ch in (
                ("i", pi, y_sw_i + 34.0), ("q", pq, y_sw_q + 38.0)):
                bb = pins["bb"]
                cap = caps[f"{bank}{i}"]
                # I and Q share a column, so the bb verticals use separate x.
                # Q riser stays west of the I riser. A Q strap to the east
                # crossed the I riser and shorted the two banks [P3.8m].
                xb = L.q(bb[0] + (10.0 if bank == "i" else 4.0))
                self._m2(c, bb[0], bb[1], xb, bb[1])
                v_m2(xb, bb[1], y_ch)
                claim(xb)
                via(xb, y_ch)
                h_m3(xb, cap["plus"][0], y_ch)
                # I and Q MIMs share a column, and the I plus pin sits under
                # the Q plus pin. The I riser jogs east at the I plus y,
                # below the Q MIM, so it never crosses the Q plus pin.
                # West of plus is the previous MIM minus pin.
                px = cap["plus"][0]
                if bank == "i":
                    # Q plus pad extends about 9 um east of the pin.
                    px = L.q(cap["plus"][0] + 11.0)
                    self._m2(c, cap["plus"][0], cap["plus"][1], px, cap["plus"][1])
                via(px, y_ch)
                v_m2(px, y_ch, cap["plus"][1])
                claim(px)
                h_m3(xb, px, y_ch)
                key = f"{bank}{i}"
                if key in res:
                    rp = res[key]
                    y_ra = (y_res_i - 6.0) if bank == "i" else (y_res_q - 6.0)
                    via(xb, y_ch)
                    v_m2(xb, y_ch, y_ra)
                    via(xb, y_ra)
                    h_m3(xb, rp["a"][0], y_ra)
                    # a and b share an x. A vertical on that x shorts the resistor.
                    # Jog east, away from the LO risers that sit west of each switch.
                    xa = L.q(rp["a"][0] + 4.5)
                    self._m2(c, rp["a"][0], rp["a"][1], xa, rp["a"][1])
                    v_m2(xa, rp["a"][1], y_ra)
                    claim(xa)
                    via(xa, y_ra)
                    h_m3(xa, rp["a"][0], y_ra)
        i_rf = [sw[f"i{i}"]["rf"][0] for i in range(8)]
        q_rf = [sw[f"q{i}"]["rf"][0] for i in range(8)]
        self._m3(c, min(i_rf), y_rfi, max(i_rf), y_rfi, w=0.8)
        self._m3(c, min(q_rf), y_rfq, max(q_rf), y_rfq, w=0.8)
        # Isolator a and b share an x. The b drop jogs east so its M3
        # vertical does not cross the a via.
        # Drop west of every baseband M3 channel. Those channels start at
        # the first MIM plus pin, near x=20.
        for riso, y_bus, rf_xs, jog in (
            (riso_i, y_rfi, i_rf, 12.0),
            (riso_q, y_rfq, q_rf, 15.0),
        ):
            xb = L.q(jog)
            self._m2(c, riso["b"][0], riso["b"][1], xb, riso["b"][1])
            via(xb, riso["b"][1])
            self._m3(c, xb, riso["b"][1], xb, y_bus)
            self._m3(c, xb, y_bus, min(rf_xs), y_bus)
        # rf joins both isolator a pins on M2. An M3 strap here crossed the
        # b-pin drops and shorted each isolator.
        self._m2(c, 4.0, riso_i["a"][1], riso_i["a"][0], riso_i["a"][1])
        self._m2(c, 4.0, riso_q["a"][1], riso_q["a"][0], riso_q["a"][1])
        v_m2(4.0, riso_i["a"][1], riso_q["a"][1])
        claim(4.0)
        self.pin_m2(c, 4.0, riso_i["a"][1], "rf")

        x_lo = L.q(max(sw[f"q{i}"]["bb"][0] for i in range(8)) + 18.0)
        for i in range(8):
            # Metal5 over the I switch row. The switch leaf stops at Metal3.
            y = L.q(136.0 + i * 1.0)
            for bank in ("i", "q"):
                lp = sw[f"{bank}{i}"]["lo"]
                xl = L.q(lp[0] - (3.0 if bank == "i" else 6.0))
                self._m2(c, lp[0], lp[1], xl, lp[1])
                claim(xl)
                self.place(c, vs25, xl, lp[1])
                v_m5(xl, lp[1], y)
                h_m5(xl, x_lo, y)
            self.place(c, vs25, x_lo, y)
            self.pin_m2(c, x_lo, y, f"lo{i}")

        vg_y = {"vg_i": 272.0, "vg_ib": 274.0, "vg_q": 276.0, "vg_qb": 278.0}
        vg_x = x_lo + 10.0
        vs24b = vs24
        vs45 = self.pcell("via_stack", {
            "b_layer": "Metal4", "t_layer": "Metal5",
            "vn_columns": 1, "vn_rows": 1,
        })
        for key, (_ohms, vg) in weights.items():
            bp = res[key]["b"]
            # a and b share an x. A Q b drop runs down past the a pin, so
            # the drop jogs east before it crosses that pin [P3.8m].
            bx = bp[0]
            if key[0] == "q":
                # East of b is the resistor gnd pad. Jog west, clear of the a jog.
                bx = L.q(bp[0] - 4.5)
                self._m2(c, bp[0], bp[1], bx, bp[1])
            claim(bx)
            # Rise on Metal4. A Metal5 rise crosses the lower vg tracks.
            self.place(c, vs24b, bx, bp[1])
            c.shapes(m4).insert(pya.DBox(
                bx - 0.2, min(bp[1], vg_y[vg]) - 0.2,
                bx + 0.2, max(bp[1], vg_y[vg]) + 0.2))
            self.place(c, vs45, bx, vg_y[vg])
            h_m5(bx, vg_x, vg_y[vg])
        for vg, yy in vg_y.items():
            self.place(c, vs25, vg_x, yy)
            self.pin_m2(c, vg_x, yy, vg)
        self._m2(c, min(xs) - 2.0, y_gnd, max(xs) + 2.0, y_gnd, w=1.2)
        for px, py in gnd_pts:
            # Resistor gnd sits between the a riser and the cell edge. A
            # strap at that y crosses the a riser, so the drop rises above
            # the b risers first and then runs to a free column.
            if (y_res_i - 2.0 < py < y_res_i + 28.0
                    or y_res_q - 2.0 < py < y_res_q + 28.0):
                y_hi = (y_res_i + 26.0) if py < y_res_q - 2.0 else (y_res_q + 26.0)
                v_m2(px, py, y_hi)
                gnd_boxes.append(pya.DBox(px - 0.3, py - 0.3, px + 0.3, y_hi + 0.3))
                xd = free_x(px, py, y_top=y_hi, strap_y=y_hi, column=False)
                claim(xd)
                self._m2(c, px, y_hi, xd, y_hi)
                # M2 columns are crossed by the baseband straps, so the
                # long drop runs on M4.
                self.place(c, vs24, xd, y_hi)
                self.place(c, vs24, xd, y_gnd)
                c.shapes(m4).insert(pya.DBox(xd - 0.3, y_gnd, xd + 0.3, y_hi))
                gnd_boxes.append(pya.DBox(min(px, xd) - 0.3, y_hi - 0.3,
                                          max(px, xd) + 0.3, y_hi + 0.3))
            else:
                try:
                    xd = free_x(px, py)
                    on_m4 = False
                except RuntimeError:
                    # LO risers and baseband straps cut the M2 field. Drop on M4.
                    xd = free_x(px, py, column=False)
                    on_m4 = True
                claim(xd)
                self._m2(c, px, py, xd, py)
                if on_m4:
                    self.place(c, vs24, xd, py)
                    self.place(c, vs24, xd, y_gnd)
                    c.shapes(m4).insert(pya.DBox(xd - 0.3, y_gnd, xd + 0.3, py))
                else:
                    v_m2(xd, py, y_gnd)
                    gnd_boxes.append(pya.DBox(
                        xd - 0.3, y_gnd - 0.3, xd + 0.3, py + 0.3))
                gnd_boxes.append(pya.DBox(min(px, xd) - 0.3, py - 0.3,
                                          max(px, xd) + 0.3, py + 0.3))
        self.pin_m2(c, min(xs), y_gnd, "vss")

        gds, area = self._write("rx_mixer_vhf", c)
        self._write_lvs(gds, os.path.join(OUT, "rx_mixer_vhf_lvs.gds"))
        lines = [
            "* rx_mixer_vhf P3.9i — LO and vg on Metal5, TIA omitted",
            ".subckt rx_mixer_vhf rf vg_i vg_ib vg_q vg_qb vss "
            "lo0 lo1 lo2 lo3 lo4 lo5 lo6 lo7",
            "Xri rf rf_i vss rx_mix_r100",
            "Xrq rf rf_q vss rx_mix_r100",
        ]
        for i in range(8):
            lines.append(f"Xsi{i} rf_i lo{i} bbi{i} vss rx_mix_sw")
            lines.append(f"Xci{i} bbi{i} vss vss rx_mix_c1")
            lines.append(f"Xsq{i} rf_q lo{i} bbq{i} vss rx_mix_sw")
            lines.append(f"Xcq{i} bbq{i} vss vss rx_mix_c1")
        for key, (ohms, vg) in weights.items():
            bb = ("bbi" if key[0] == "i" else "bbq") + key[1]
            leaf = {141: "rx_mix_r141", 200: "rx_mix_r200"}[ohms]
            lines.append(f"Xr{key} {bb} {vg} vss {leaf}")
        lines.append(".ends")
        for leaf in ("rx_mix_sw", "rx_mix_r100", "rx_mix_r141", "rx_mix_r200",
                     "rx_mix_c1"):
            lines.append(open(os.path.join(OUT, f"{leaf}.spice")).read())
        open(os.path.join(OUT, "rx_mixer_vhf.spice"), "w").write(
            "\n".join(lines) + "\n")
        return gds, area

    def build_uhf(self):
        """4-phase mixer. TIA omitted; vg_* are the 5 pF far plates."""
        self._out = OUT
        self._init_route()
        for name in ("rx_mix_sw", "rx_mix_inv", "rx_mix_c1", "rx_mix_c5"):
            self.ly.read(os.path.join(OUT, f"{name}.gds"))
        c = self.ly.create_cell("rx_mixer_uhf")
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        pitch = 110.0
        caps1, caps5, sw, inv = {}, {}, {}, {}
        for i in range(4):
            x = 16.0 + i * pitch
            caps1[i] = self._put(c, "rx_mix_c1", x, 8.0)
            caps5[i] = self._put(c, "rx_mix_c5", x, 70.0)
            # Switch and inverter sit just above the 5 pF row. The old
            # gaps held no device; the routes follow the pin coordinates.
            sw[i] = self._put(c, "rx_mix_sw", x + 28.0, 158.0)
            inv[i] = self._put(c, "rx_mix_inv", x + 20.0, 204.0)

        def via(x, y):
            self._to_m3(c, vs23, x, y)

        y_gnd = 2.0
        # mix node: switch bb, 1 pF plus, and 5 pF plus share one M2 riser
        # jogged east of both plus pins.
        vg_name = {0: "vg_i", 1: "vg_q", 2: "vg_ib", 3: "vg_qb"}
        rf_xs = []
        for i in range(4):
            bb = sw[i]["bb"]
            xb = L.q(bb[0] + 8.0)
            self._m2(c, bb[0], bb[1], xb, bb[1])
            self._m2(c, xb, caps1[i]["plus"][1], xb, bb[1])
            # A horizontal at the 1 pF plus y crosses the minus pin and
            # shorts the mix node to ground. Rise above the 1 pF first.
            y_up = L.q(caps1[i]["plus"][1] + 30.0)
            self._m2(c, caps1[i]["plus"][0], caps1[i]["plus"][1],
                     caps1[i]["plus"][0], y_up)
            self._m2(c, caps1[i]["plus"][0], y_up, xb, y_up)
            self._m2(c, caps5[i]["plus"][0], caps5[i]["plus"][1],
                     xb, caps5[i]["plus"][1])
            # 5 pF far plate is the TIA-side pin.
            mp = caps5[i]["minus"]
            self.pin_m2(c, mp[0], mp[1], vg_name[i])
            rf = sw[i]["rf"]
            rf_xs.append(rf[0])
            via(rf[0], rf[1])
            self._m3(c, rf[0], rf[1], rf[0], 200.0)
            # inverter out to switch lo, jogged so the riser misses rf.
            out = inv[i]["out"]
            lo = sw[i]["lo"]
            xl = L.q(lo[0] - 4.0)
            self._m2(c, lo[0], lo[1], xl, lo[1])
            self._m2(c, xl, lo[1], xl, out[1])
            self._m2(c, xl, out[1], out[0], out[1])
            inn = inv[i]["in"]
            self.pin_m2(c, inn[0], inn[1], f"lo{i}")
        self._m3(c, min(rf_xs), 200.0, max(rf_xs), 200.0, w=0.8)
        self.pin_m2(c, min(rf_xs), 200.0, "rf")
        # rf pin is M2. Drop a via on the bus end.
        via(min(rf_xs), 200.0)

        vdd_y = 252.0
        vdd_xs = []
        for i in range(4):
            vp = inv[i]["vdd"]
            vdd_xs.append(vp[0])
            via(vp[0], vp[1])
            self._m3(c, vp[0], vp[1], vp[0], vdd_y)
        self._m3(c, min(vdd_xs), vdd_y, max(vdd_xs), vdd_y, w=0.8)
        via(min(vdd_xs), vdd_y)
        self.pin_m2(c, min(vdd_xs), vdd_y, "vdd")

        xs = []
        gnd_pts = []
        for i in range(4):
            gnd_pts.extend((
                caps1[i]["gnd"], caps1[i]["minus"],
                caps5[i]["gnd"],
                sw[i]["gnd"], inv[i]["gnd"],
            ))
        xs = [p[0] for p in gnd_pts]
        self._m2(c, min(xs) - 2.0, y_gnd, max(xs) + 2.0, y_gnd, w=1.2)
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        m4 = self.ly.layer(50, 0)
        # Drop each ground pin on M4 at the pin. A horizontal gnd strap
        # crossed the mix riser and shorted the baseband nodes to vss.
        for px, py in gnd_pts:
            self.place(c, vs24, px, py)
            self.place(c, vs24, px, y_gnd)
            c.shapes(m4).insert(pya.DBox(px - 0.3, y_gnd, px + 0.3, py))
        self.pin_m2(c, min(xs), y_gnd, "vss")

        gds, area = self._write("rx_mixer_uhf", c)
        self._write_lvs(gds, os.path.join(OUT, "rx_mixer_uhf_lvs.gds"))
        lines = [
            "* rx_mixer_uhf P3.8m — TIA omitted, vg_* are the 5 pF far plates",
            ".subckt rx_mixer_uhf rf vg_i vg_ib vg_q vg_qb vdd vss "
            "lo0 lo1 lo2 lo3",
        ]
        mix = {0: "mix_ip", 1: "mix_qp", 2: "mix_in", 3: "mix_qn"}
        for i in range(4):
            lines.append(f"Xd{i} lo{i} loc{i} vdd vss rx_mix_inv")
            lines.append(f"Xs{i} rf loc{i} {mix[i]} vss rx_mix_sw")
            lines.append(f"Xc1{i} {mix[i]} vss vss rx_mix_c1")
            lines.append(f"Xc5{i} {mix[i]} {vg_name[i]} vss rx_mix_c5")
        lines.append(".ends")
        for leaf in ("rx_mix_sw", "rx_mix_inv", "rx_mix_c1", "rx_mix_c5"):
            lines.append(open(os.path.join(OUT, f"{leaf}.spice")).read())
        open(os.path.join(OUT, "rx_mixer_uhf.spice"), "w").write(
            "\n".join(lines) + "\n")
        return gds, area

    def _write_lvs(self, gds_in: str, gds_out: str) -> None:
        """Drop child pin texts so flatten extract does not merge nets."""
        ly = pya.Layout()
        ly.read(gds_in)
        top = ly.top_cell().name
        kill = {
            "rf", "lo", "bb", "gnd", "a", "b", "plus", "minus",
            "in", "out", "vdd", "vss",
        }
        for cell in ly.each_cell():
            if cell.name == top:
                continue
            for li in ly.layer_indexes():
                if ly.get_info(li).datatype != 25:
                    continue
                to_del = [
                    s for s in cell.shapes(li).each()
                    if s.is_text() and s.text.string in kill
                ]
                for s in to_del:
                    cell.shapes(li).erase(s)
        ly.write(gds_out)
        print(f"wrote LVS gds {gds_out} (child pins stripped)", flush=True)


def main() -> int:
    print("=== rx_mix_sw ===", flush=True)
    gds, area = SwitchLeaf().build()
    print(f"switch {gds} {area:.4f} mm2", flush=True)
    for name, ohms in (("rx_mix_r100", 100.0), ("rx_mix_r141", 141.0),
                       ("rx_mix_r200", 200.0)):
        print(f"=== {name} ===", flush=True)
        ResLeaf().build(name, ohms)
    for name, cpf in (("rx_mix_c1", 1.0), ("rx_mix_c5", 5.0)):
        print(f"=== {name} ===", flush=True)
        CapLeaf().build(name, cpf)
    print("=== rx_mix_inv ===", flush=True)
    InvLeaf().build()
    print("=== rx_mixer_vhf ===", flush=True)
    gds, area = MixTop().build_vhf()
    print(f"vhf {gds} {area:.4f} mm2", flush=True)
    print("=== rx_mixer_uhf ===", flush=True)
    gds, area = MixTop().build_uhf()
    print(f"uhf {gds} {area:.4f} mm2", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
