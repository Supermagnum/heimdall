#!/usr/bin/env python3
"""pll_cp_drv — UP/DN complementary drivers [join rule / M2 faces / p+ ring].

16 x ng=1, L=0.13. Inverter chain stacked per side; TG beside the 2nd
stage. Supplies on M1 (vdd bus + gnd to the p+ ring). Signals on M2.
Drain is the left S/D column, source the right (PDK ng=1).

Ports: up dn upb upd dnb dnd vdd gnd.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCH = os.path.abspath(os.path.join(
    HERE, "..", "..", "sch", "netlists", "pll_cp_drv.spice"))
sys.path.insert(0, HERE)
from build_pll_cp_mir import Route, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402

CELL = "pll_cp_drv"
PORTS = ["up", "dn", "upb", "upd", "dnb", "dnd", "vdd", "gnd"]
EXPECT_NG = ",".join(["1"] * 16)

# Floorplan (pcell origin = Activ SW). Pitch leaves a private M2 spine
# beside each column; L=0.13 devices are only 0.81 um wide.
# Columns are ~1 um devices. 22 um pitch keeps the private M2 spines
# (offset 8-18) from the next column. Was 50/52 um of empty pitch.
# UP and DN chains stay 36 um apart so the +14/-14 spines do not meet.
X_BUS_W = 8.0
X_BU = 20.0       # bu1 / bu2 / su
X_TG = 42.0       # sut
X_DT = 78.0       # sdt
X_BD = 110.0      # bd1 / bd2 / sd; SP_DN = X_BD-18 clears the DT vdd pad
X_BUS_E = 126.0
SP_UP = X_BU + 18.0     # 68, chain spine (x_up1 / upq)
SP_UPB = X_BU + 9.0     # 59, upb exit
SP_UPD = X_TG - 8.0     # 94, upd exit (west of sut, clear of upq at sx)
SP_DN = X_BD - 18.0     # 200, chain spine
SP_DNB = X_BD - 9.0     # 209
SP_DND = X_DT + 8.0     # 174, dnd exit (east of sdt)
SP_TG_E = X_TG + 14.0   # upq riser to sut pmos source
SP_DT_W = X_DT - 14.0   # dnq riser to sdt pmos source

GAP_NP = 8.0
GAP_ST = 10.0


def _ys(y_n, w_n, w_p):
    y_p = y_n + w_n + GAP_NP
    return y_n, y_p, y_p + w_p


class B(LeafBase):
    def __init__(self):
        super().__init__()
        self.m1r = Route()

    def add_m1(self, net, x0, y0, x1, y1):
        self.m1r.add(net, x0, y0, x1, y1)
        self.box_m1(self._c, x0, y0, x1, y1)

    def m1_h(self, net, x0, x1, y, hw=0.18):
        self.add_m1(net, min(x0, x1), y - hw, max(x0, x1), y + hw)

    def m1_v(self, net, x, y0, y1, hw=0.18):
        self.add_m1(net, x - hw, min(y0, y1), x + hw, max(y0, y1))

    def _origin(self, cell, cid, x, y):
        return self.place(cell, cid, x, y)

    def _gate(self, c, gates, at, al, ar, side):
        uniq = {}
        for g in gates:
            uniq[round(0.5 * (g.left + g.right), 3)] = g
        gates = [uniq[k] for k in sorted(uniq)]
        if len(gates) != 1:
            raise RuntimeError(f"expected 1 gate, got {len(gates)}")
        return self._gate_off_activ(c, gates, at, al, ar, side)

    def _m1_block(self, net, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self.m1r.blocks.setdefault(net, []).append(r)

    def _record_dev_m1(self, h):
        """Supply source columns join the M1 net. Signal S/D is M2, so
        those M1 shapes only keep spacing."""
        cols = self.m1_cols(h["cid"], h["trans"])
        dr, sr = self._route_mos_sd(self._c, cols, True)
        sup_s = h["ns"] in ("vdd", "gnd")
        for col in dr:
            self._m1_block(h["nd"], col.left, col.bottom, col.right, col.top)
        for col in sr:
            put = self.m1r.add if sup_s else self._m1_block
            put(h["ns"], col.left, col.bottom, col.right, col.top)
        e = 0.34
        self._m1_block(h["nd"], h["dx"] - e, h["dy"] - e, h["dx"] + e, h["dy"] + e)
        if sup_s:
            self.m1r.add(h["ns"], h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)
            if h["kind"] == "nmos":
                self.m1r.add(h["ns"], h["sx"] - 0.08, h["sy"] - 0.25,
                             h["sx"] + 0.08, h["ab"] + 0.08)
            else:
                self.m1r.add(h["ns"], h["sx"] - 0.08, h["at"] - 0.08,
                             h["sx"] + 0.08, h["sy"] + 0.25)
        else:
            self._m1_block(h["ns"], h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)

    def _record_gate_m1(self, net, x_g, at):
        """Metal the stock gate contact draws, plus the Via12 pad."""
        y0 = at + 0.08
        gy = y0 + 0.40
        put = self.m1r.add if net in ("vdd", "gnd") else self._m1_block
        put(net, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        put(net, x_g - 0.34, gy - 0.34, x_g + 0.34, gy + 0.34)
        return gy

    def _place_dev(self, c, vs12, spec):
        name, kind, w, l, x, y, nd, ngate, ns = spec
        cid = self.pcell(kind, {
            "w": f"{w:g}u", "l": f"{l:g}u", "ng": 1, "m": 1,
            "guardRingType": "none",
        })
        _bb, trans = self._origin(c, cid, x, y)
        if kind == "nmos":
            h = self._nmos_hooks(c, vs12, cid, trans)
        else:
            h = self._pmos_hooks(c, vs12, cid, trans)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        h.update({
            "name": name, "kind": kind, "w": w, "l": l,
            "nd": nd, "ngate": ngate, "ns": ns, "x": x, "y": y,
            "cid": cid, "trans": trans,
        })
        self.say(
            f"  {name:5} {kind} {nd:6} {ngate:6} {ns:4} "
            f"dx={h['dx']:.2f} dy={h['dy']:.2f} "
            f"sx={h['sx']:.2f} sy={h['sy']:.2f}")
        self._record_dev_m1(h)
        return h

    def _jog(self, y_lo, y_hi, tag):
        """Via-clear Y strictly between two via centers."""
        a, b = (y_lo, y_hi) if y_lo < y_hi else (y_hi, y_lo)
        lo, hi = a + 1.15, b - 1.15
        if hi <= lo + 0.4:
            raise RuntimeError(
                f"{tag} jog collapsed {a:.2f}..{b:.2f}")
        return q(0.5 * (lo + hi))

    def build(self, ring=True):
        self.ring = ring
        c = self.ly.create_cell(CELL)
        self._c = c
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._vs12 = vs12

        y = 42.0
        y_bu1_n, y_bu1_p, top = _ys(y, 1.0, 2.0)
        y = top + GAP_ST
        y_bu2_n, y_bu2_p, top = _ys(y, 2.0, 4.0)
        y = top + GAP_ST
        y_su_n, y_su_p, top = _ys(y, 2.0, 4.0)
        # DN stack shares the stage Ys (separate X).
        specs = [
            ("bu1n", "nmos", 1, 0.13, X_BU, y_bu1_n, "x_up1", "up", "gnd"),
            ("bu1p", "pmos", 2, 0.13, X_BU, y_bu1_p, "x_up1", "up", "vdd"),
            ("bu2n", "nmos", 2, 0.13, X_BU, y_bu2_n, "upq", "x_up1", "gnd"),
            ("bu2p", "pmos", 4, 0.13, X_BU, y_bu2_p, "upq", "x_up1", "vdd"),
            ("sun", "nmos", 2, 0.13, X_BU, y_su_n, "upb", "upq", "gnd"),
            ("sup", "pmos", 4, 0.13, X_BU, y_su_p, "upb", "upq", "vdd"),
            ("sutn", "nmos", 2, 0.13, X_TG, y_su_n, "upd", "vdd", "upq"),
            ("sutp", "pmos", 4, 0.13, X_TG, y_su_p, "upd", "gnd", "upq"),
            ("bd1n", "nmos", 1, 0.13, X_BD, y_bu1_n, "x_dn1", "dn", "gnd"),
            ("bd1p", "pmos", 2, 0.13, X_BD, y_bu1_p, "x_dn1", "dn", "vdd"),
            ("bd2n", "nmos", 2, 0.13, X_BD, y_bu2_n, "dnq", "x_dn1", "gnd"),
            ("bd2p", "pmos", 4, 0.13, X_BD, y_bu2_p, "dnq", "x_dn1", "vdd"),
            ("sdn", "nmos", 2, 0.13, X_BD, y_su_n, "dnb", "dnq", "gnd"),
            ("sdp", "pmos", 4, 0.13, X_BD, y_su_p, "dnb", "dnq", "vdd"),
            ("sdtn", "nmos", 2, 0.13, X_DT, y_su_n, "dnd", "vdd", "dnq"),
            ("sdtp", "pmos", 4, 0.13, X_DT, y_su_p, "dnd", "gnd", "dnq"),
        ]
        dev = {}
        for spec in specs:
            dev[spec[0]] = self._place_dev(c, vs12, spec)

        # Gates. Inverters: both devices share a side so one M2 riser ties
        # them. TG: nmos gate is vdd (inner side), pmos gate is gnd (outer).
        gate_plan = {
            "bu1n": "west", "bu1p": "west",
            "bu2n": "west", "bu2p": "west",
            "sun": "west", "sup": "west",
            "sutn": "west", "sutp": "east",
            "bd1n": "east", "bd1p": "east",
            "bd2n": "east", "bd2p": "east",
            "sdn": "east", "sdp": "east",
            "sdtn": "east", "sdtp": "west",
        }
        for name, side in gate_plan.items():
            h = dev[name]
            gx, gy = self._gate(
                c, h["gates"], h["at"], h["al"], h["ar"], side)
            gx, gy = q(gx), q(gy)
            self._via12(c, vs12, gx, gy)
            self._record_gate_m1(h["ngate"], gx, h["at"])
            h["gx"], h["gy"] = gx, gy
            self.say(f"  gate {name:5} {side:5} ({gx:.2f},{gy:.2f}) {h['ngate']}")

        self._supplies(c, dev)
        self._signals(c, dev)
        self._ring_and_pins(c, dev)
        self.m1r.check()
        self._rt.check()
        self._rt.paint(self, c)
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def _tap(self, c, h, tx, ty):
        """n+ tap in an nwell that also covers this PMOS. Bulk = vdd."""
        x0 = min(h["x"] - 0.45, tx - 0.7)
        x1 = max(h["x"] + 1.35, tx + 0.7)
        y0 = h["y"] - 0.45
        y1 = h["y"] + h["w"] + 0.45
        # Keep the well off the NMOS stacked under an inverter.
        c.shapes(self.nw).insert(pya.DBox(x0, y0, x1, y1))
        self._nw_vin_tap(c, tx - 0.45, ty - 0.40, tx + 0.45, ty + 0.40)
        self.m1r.add("vdd", tx - 0.20, ty - 0.20, tx + 0.20, ty + 0.20)
        return tx, ty

    def _supplies(self, c, dev):
        """vdd on an M1 bus per side; gnd M1 to a collector the ring joins."""
        # PMOS source -> side bus. TG sources are NOT vdd.
        for name, bus in (
            ("bu1p", X_BUS_W), ("bu2p", X_BUS_W), ("sup", X_BUS_W),
            ("bd1p", X_BUS_E), ("bd2p", X_BUS_E), ("sdp", X_BUS_E),
        ):
            h = dev[name]
            self.m1_h("vdd", h["sx"], bus, h["sy"])

        # One tap per PMOS. Inverter taps hop to the side bus without
        # crossing a channel. TG taps rise to the top vdd bar.
        self._tg_taps = []
        taps = {
            "bu1p": (X_BU - 5.0, dev["bu1p"]["y"] + 1.0, X_BUS_W),
            "bu2p": (X_BU - 5.0, dev["bu2p"]["y"] + 2.0, X_BUS_W),
            "sup": (X_BU - 5.0, dev["sup"]["y"] + 2.0, X_BUS_W),
            "sutp": (X_TG + 5.5, dev["sutp"]["y"] + 2.0, None),
            "bd1p": (X_BD + 5.0, dev["bd1p"]["y"] + 1.0, X_BUS_E),
            "bd2p": (X_BD + 5.0, dev["bd2p"]["y"] + 2.0, X_BUS_E),
            "sdp": (X_BD + 5.0, dev["sdp"]["y"] + 2.0, X_BUS_E),
            "sdtp": (X_DT - 5.5, dev["sdtp"]["y"] + 2.0, None),
        }
        for name, (tx, ty, bus) in taps.items():
            tx, ty = q(tx), q(ty)
            self._tap(c, dev[name], tx, ty)
            if bus is None:
                self._tg_taps.append((tx, ty))
            else:
                self.m1_h("vdd", tx, bus, ty)
            self.say(f"  tap {name} ({tx:.2f},{ty:.2f})")

        y_bus_lo = min(dev["bu1p"]["sy"], dev["bd1p"]["sy"],
                       min(t[1] for t in taps.values()))
        y_bus_hi = max(dev["sup"]["sy"], dev["sdp"]["sy"]) + 6.0
        self._y_bus_lo = q(y_bus_lo)
        self._y_bus_hi = q(y_bus_hi)
        self.m1_v("vdd", X_BUS_W, self._y_bus_lo, self._y_bus_hi)
        self.m1_v("vdd", X_BUS_E, self._y_bus_lo, self._y_bus_hi)

        # TG nmos gates are vdd. Hop above the NMOS drain stubs (the
        # direct strap at gy clips the neighbour column).
        for name, bus in (("sutn", X_BUS_W), ("sdtn", X_BUS_E)):
            h = dev[name]
            y_hop = q(h["at"] + 3.4)
            self.m1_v("vdd", h["gx"], h["gy"], y_hop, hw=0.16)
            self.m1_h("vdd", h["gx"], bus, y_hop, hw=0.16)

        # Inverter NMOS sources -> gnd spine on the side opposite the
        # vdd bus, so the strap never crosses the bus.
        self._gnd_x_w = q(X_BU + 14.0)
        self._gnd_x_e = q(X_BD - 12.0)
        for name, gx in (
            ("bu1n", self._gnd_x_w), ("bu2n", self._gnd_x_w),
            ("sun", self._gnd_x_w),
            ("bd1n", self._gnd_x_e), ("bd2n", self._gnd_x_e),
            ("sdn", self._gnd_x_e),
        ):
            h = dev[name]
            self.m1_h("gnd", h["sx"], gx, h["sy"], hw=0.16)
        y_g0 = min(dev["bu1n"]["sy"], dev["bd1n"]["sy"])
        y_g1 = max(dev["sun"]["sy"], dev["sdn"]["sy"])
        self.m1_v("gnd", self._gnd_x_w, y_g0 - 6.0, y_g1, hw=0.16)
        self.m1_v("gnd", self._gnd_x_e, y_g0 - 6.0, y_g1, hw=0.16)
        self._gnd_drop_y = q(y_g0 - 6.0)

        # TG pmos gates are gnd. Drop M1 in the empty column under the
        # outer gate, down toward the ring (extended after the ring exists).
        for name in ("sutp", "sdtp"):
            h = dev[name]
            self.m1_v("gnd", h["gx"], self._gnd_drop_y, h["gy"], hw=0.16)

    def _via_m2(self, rt, net, x, y, connect=True):
        rt.via(net, x, y, connect=connect)

    def _signals(self, c, dev):
        rt = Route()
        self._rt = rt

        def tie_drains(h_n, h_p, net):
            if abs(h_n["dx"] - h_p["dx"]) > 0.05:
                raise RuntimeError(
                    f"{net} drain X {h_n['dx']} vs {h_p['dx']}")
            rt.v(net, h_n["dx"], h_n["dy"], h_p["dy"])
            self._via_m2(rt, net, h_n["dx"], h_n["dy"])
            self._via_m2(rt, net, h_p["dx"], h_p["dy"])

        def tie_gates(h_n, h_p, net):
            if abs(h_n["gx"] - h_p["gx"]) > 0.05:
                raise RuntimeError(
                    f"{net} gate X {h_n['gx']} vs {h_p['gx']}")
            rt.v(net, h_n["gx"], h_n["gy"], h_p["gy"])
            self._via_m2(rt, net, h_n["gx"], h_n["gy"])
            self._via_m2(rt, net, h_p["gx"], h_p["gy"])

        # Supply via pads are M2 islands (the net continues on M1).
        for name, net, connect in (
            ("bu1n", "gnd", False), ("bu2n", "gnd", False),
            ("sun", "gnd", False),
            ("bd1n", "gnd", False), ("bd2n", "gnd", False),
            ("sdn", "gnd", False),
            ("bu1p", "vdd", False), ("bu2p", "vdd", False),
            ("sup", "vdd", False),
            ("bd1p", "vdd", False), ("bd2p", "vdd", False),
            ("sdp", "vdd", False),
        ):
            h = dev[name]
            self._via_m2(rt, net, h["sx"], h["sy"], connect=connect)

        for pair in (
            ("bu1n", "bu1p"), ("bu2n", "bu2p"), ("sun", "sup"),
            ("bd1n", "bd1p"), ("bd2n", "bd2p"), ("sdn", "sdp"),
            ("sutn", "sutp"), ("sdtn", "sdtp"),
        ):
            hn, hp = dev[pair[0]], dev[pair[1]]
            tie_drains(hn, hp, hn["nd"])

        for pair in (
            ("bu1n", "bu1p"), ("bu2n", "bu2p"), ("sun", "sup"),
            ("bd1n", "bd1p"), ("bd2n", "bd2p"), ("sdn", "sdp"),
        ):
            hn, hp = dev[pair[0]], dev[pair[1]]
            tie_gates(hn, hp, hn["ngate"])

        # TG gates land on vdd/gnd, which continue on M1. The Via12
        # pad is an M2 island, not part of the supply pin route.
        for name in ("sutn", "sutp", "sdtn", "sdtp"):
            h = dev[name]
            self._via_m2(rt, h["ngate"], h["gx"], h["gy"], connect=False)

        # TG sources (signal, not a supply).
        for name in ("sutn", "sutp", "sdtn", "sdtp"):
            h = dev[name]
            self._via_m2(rt, h["ns"], h["sx"], h["sy"])

        self._chain_up(rt, dev)
        self._chain_dn(rt, dev)
        self._ports(rt, dev)

    def _chain_up(self, rt, dev):
        """x_up1: bu1 drains -> bu2 gates. upq: bu2 drains -> su gates
        and both sut sources."""
        bu1n, bu1p = dev["bu1n"], dev["bu1p"]
        bu2n, bu2p = dev["bu2n"], dev["bu2p"]
        sun, sup = dev["sun"], dev["sup"]
        sutn, sutp = dev["sutn"], dev["sutp"]

        y1 = self._jog(bu1n["dy"], bu1p["dy"], "x_up1")
        rt.h("x_up1", bu1n["dx"], SP_UP, y1)
        rt.v("x_up1", SP_UP, y1, bu2n["gy"])
        # Narrow: this track crosses the drain column just under its via.
        rt.h("x_up1", SP_UP, bu2n["gx"], bu2n["gy"], hw=0.12)

        y2 = self._jog(bu2n["dy"], bu2p["dy"], "upq")
        rt.h("upq", bu2n["dx"], SP_UP, y2)
        rt.v("upq", SP_UP, y2, sun["gy"])
        rt.h("upq", SP_UP, sun["gx"], sun["gy"], hw=0.12)

        # sut nmos source is below the top row. pmos source is reached
        # above the gnd gate contact so the strap does not clip that via.
        y_br = q(sutn["sy"] - 1.6)
        y_ps = q(sutp["sy"] + 1.35)
        rt.h("upq", SP_UP, SP_TG_E, y_br)
        rt.v("upq", sutn["sx"], y_br, sutn["sy"])
        rt.v("upq", SP_TG_E, y_br, y_ps)
        rt.h("upq", SP_TG_E, sutp["sx"], y_ps)
        rt.v("upq", sutp["sx"], y_ps, sutp["sy"])
        self.say(f"  x_up1 jog={y1:.2f} upq jog={y2:.2f} branch={y_br:.2f}")

    def _chain_dn(self, rt, dev):
        bd1n, bd1p = dev["bd1n"], dev["bd1p"]
        bd2n, bd2p = dev["bd2n"], dev["bd2p"]
        sdn, sdp = dev["sdn"], dev["sdp"]
        sdtn, sdtp = dev["sdtn"], dev["sdtp"]

        y1 = self._jog(bd1n["dy"], bd1p["dy"], "x_dn1")
        rt.h("x_dn1", bd1n["dx"], SP_DN, y1)
        rt.v("x_dn1", SP_DN, y1, bd2n["gy"])
        rt.h("x_dn1", SP_DN, bd2n["gx"], bd2n["gy"], hw=0.12)

        y2 = self._jog(bd2n["dy"], bd2p["dy"], "dnq")
        rt.h("dnq", bd2n["dx"], SP_DN, y2)
        rt.v("dnq", SP_DN, y2, sdn["gy"])
        rt.h("dnq", SP_DN, sdn["gx"], sdn["gy"], hw=0.12)

        y_br = q(sdtn["sy"] - 1.6)
        y_ps = q(sdtp["sy"] + 1.35)
        rt.h("dnq", SP_DT_W, SP_DN, y_br)
        rt.v("dnq", sdtn["sx"], y_br, sdtn["sy"])
        rt.v("dnq", SP_DT_W, y_br, y_ps)
        rt.h("dnq", SP_DT_W, sdtp["sx"], y_ps)
        rt.v("dnq", sdtp["sx"], y_ps, sdtp["sy"])
        self.say(f"  x_dn1 jog={y1:.2f} dnq jog={y2:.2f} branch={y_br:.2f}")

    def _ports(self, rt, dev):
        """Face pins. UP exits west, DN exits east. Exits sit above the
        PMOS source via so they clear the gate riser and the source pad."""
        sun, sup = dev["sun"], dev["sup"]
        sutn, sutp = dev["sutn"], dev["sutp"]
        sdn, sdp = dev["sdn"], dev["sdp"]
        sdtn, sdtp = dev["sdtn"], dev["sdtp"]

        y_upb = q(max(sup["sy"], sutp["sy"]) + 2.4)
        y_upd = q(y_upb + 2.2)
        y_dnb = y_upb
        y_dnd = y_upd

        # upb: su drain already tied. Jog west of the column? The column
        # spine SP_UP is upq and stops at su's gate, below this exit.
        yj = self._jog(sun["dy"], sup["dy"], "upb")
        rt.h("upb", sun["dx"], SP_UPB, yj)
        rt.v("upb", SP_UPB, yj, y_upb)

        yj = self._jog(sutn["dy"], sutp["dy"], "upd")
        rt.h("upd", sutn["dx"], SP_UPD, yj)
        rt.v("upd", SP_UPD, yj, y_upd)

        yj = self._jog(sdn["dy"], sdp["dy"], "dnb")
        rt.h("dnb", sdn["dx"], SP_DNB, yj)
        rt.v("dnb", SP_DNB, yj, y_dnb)

        yj = self._jog(sdtn["dy"], sdtp["dy"], "dnd")
        rt.h("dnd", sdtn["dx"], SP_DND, yj)
        rt.v("dnd", SP_DND, yj, y_dnd)

        self._y_upb = y_upb
        self._y_upd = y_upd
        self._y_dnb = y_dnb
        self._y_dnd = y_dnd
        self.say(f"  exits upb/dnb={y_upb:.2f} upd/dnd={y_upd:.2f}")

    def _ring_and_pins(self, c, dev):
        rt = self._rt
        # Core covers devices, buses, spines, taps. Pins and the one vdd
        # Via12 that feeds the north pin sit just outside / inside.
        xs = [h["dx"] for h in dev.values()] + [h["gx"] for h in dev.values()]
        xs += [X_BUS_W, X_BUS_E, self._gnd_x_w, self._gnd_x_e,
               SP_UP, SP_TG_E, SP_DN, SP_DT_W, SP_UPD, SP_DND]
        ys = [h["sy"] for h in dev.values()] + [h["gy"] for h in dev.values()]
        core_l = q(min(xs) - 4.0)
        core_r = q(max(xs) + 4.0)
        core_b = q(self._gnd_drop_y - 2.0)
        core_t = q(self._y_upd + 4.0)
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=self.ring)
        ox0, oy0 = fr["ox0"], fr["oy0"]
        iy0 = fr["iy0"]
        pin_w, pin_e = fr["pin_w"], fr["pin_e"]
        pin_n, pin_s = fr["pin_n"], fr["pin_s"]
        for rect in fr["gnd_rects"]:
            self.m1r.add("gnd", *rect)

        # Collectors already end at _gnd_drop_y; extend into the bottom bar.
        self.m1_v("gnd", self._gnd_x_w, oy0 + 0.35, self._gnd_drop_y + 0.3, hw=0.16)
        self.m1_v("gnd", self._gnd_x_e, oy0 + 0.35, self._gnd_drop_y + 0.3, hw=0.16)
        self.m1_v("gnd", dev["sutp"]["gx"], oy0 + 0.35, self._gnd_drop_y + 0.3, hw=0.16)
        self.m1_v("gnd", dev["sdtp"]["gx"], oy0 + 0.35, self._gnd_drop_y + 0.3, hw=0.16)

        # Signal horizontals to the face. UP west, DN east.
        rt.h("up", pin_w, dev["bu1n"]["gx"], dev["bu1n"]["gy"])
        rt.h("upb", pin_w, SP_UPB, self._y_upb)
        rt.h("upd", pin_w, SP_UPD, self._y_upd)
        rt.h("dn", dev["bd1n"]["gx"], pin_e, dev["bd1n"]["gy"])
        rt.h("dnb", SP_DNB, pin_e, self._y_dnb)
        rt.h("dnd", SP_DND, pin_e, self._y_dnd)

        # vdd: join the M1 buses inside the core, one Via12, M2 to the north pin.
        y_bar = q(core_t - 1.2)
        self.m1_h("vdd", X_BUS_W, X_BUS_E, y_bar, hw=0.22)
        self.m1_v("vdd", X_BUS_W, dev["sup"]["sy"], y_bar, hw=0.18)
        self.m1_v("vdd", X_BUS_E, dev["sdp"]["sy"], y_bar, hw=0.18)
        for tx, ty in self._tg_taps:
            self.m1_v("vdd", tx, ty, y_bar, hw=0.18)
        x_vdd = q(0.5 * (X_BUS_W + X_BUS_E))
        self._via12(c, self._vs12, x_vdd, y_bar)
        self.m1r.add("vdd", x_vdd - 0.34, y_bar - 0.34, x_vdd + 0.34, y_bar + 0.34)
        rt.via("vdd", x_vdd, y_bar)
        rt.v("vdd", x_vdd, y_bar, pin_n)

        # gnd pin: Via12 just outside the bottom bar, M1 into the bar.
        gnd_x = q(self._gnd_x_w)
        gnd_via_y = q(oy0 - 0.75) if self.ring else pin_s
        self._via12(c, self._vs12, gnd_x, gnd_via_y)
        self.m1_v("gnd", gnd_x, pin_s, iy0 - 0.05, hw=0.22)
        self.m1r.add("gnd", gnd_x - 0.34, gnd_via_y - 0.34,
                     gnd_x + 0.34, gnd_via_y + 0.34)
        rt.via("gnd", gnd_x, gnd_via_y)
        rt.v("gnd", gnd_x, gnd_via_y, pin_s)

        self.pin_m2(c, pin_w, dev["bu1n"]["gy"], "up")
        self.pin_m2(c, pin_w, self._y_upb, "upb")
        self.pin_m2(c, pin_w, self._y_upd, "upd")
        self.pin_m2(c, pin_e, dev["bd1n"]["gy"], "dn")
        self.pin_m2(c, pin_e, self._y_dnb, "dnb")
        self.pin_m2(c, pin_e, self._y_dnd, "dnd")
        self.pin_m2(c, x_vdd, pin_n, "vdd")
        self.pin_m2(c, gnd_x, pin_s, "gnd")
        self.faces = {
            "up": (pin_w, dev["bu1n"]["gy"]),
            "upb": (pin_w, self._y_upb),
            "upd": (pin_w, self._y_upd),
            "dn": (pin_e, dev["bd1n"]["gy"]),
            "dnb": (pin_e, self._y_dnb),
            "dnd": (pin_e, self._y_dnd),
            "vdd": (x_vdd, pin_n),
            "gnd": (gnd_x, pin_s),
        }
        self.say(f"faces={self.faces}")
        self.say(
            f"frame=({fr['ox0']:.2f},{fr['oy0']:.2f})-"
            f"({fr['ox1']:.2f},{fr['oy1']:.2f}) ring={self.ring}")


def main():
    b = B()
    cid = b.build()
    shutil.copyfile(SCH, os.path.join(OUT, f"{CELL}.spice"))
    gds, area, bb = b.write_cell(CELL, cid)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    if os.environ.get("SKIP_PROVE"):
        print("SKIP_PROVE", flush=True)
        return 0
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
         "--cell", CELL, "--expect-ng", EXPECT_NG])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
