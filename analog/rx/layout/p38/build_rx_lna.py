#!/usr/bin/env python3
"""P3.8b — rx_lna leaf layout close (D30) [GDS].

Cascode + Ls (fab inductor3; LVS black-box pads) + rfcmim + rppd/rhigh + atten.
Own p+ ring; M2 face pins; local M1/M2 routing (no chip-wide M1 bus).

Run: python3 -u build_rx_lna.py
"""
from __future__ import annotations

import gzip
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

PLL = os.path.abspath(os.path.join(HERE, "..", "..", "..", "pll", "layout", "p275a"))
VR = os.path.abspath(os.path.join(HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
sys.path[:0] = [
    PLL, VR,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401
from pll_leaf_common import LeafBase  # noqa: E402

CELL = "rx_lna"
PORTS = ["rf_in", "rf_out", "vr_ana2", "iref", "vcas", "g0", "g1", "gnd"]
W_IN, W_CAS, NG = 100.0, 100.0, 20
W_REF, NG_REF = 5.0, 1
W_SW, NG_SW = 80.0, 16
L_MOS = 0.13
RLOAD, RBIAS = 280.0, 5000.0
RS6, RS12, RS24 = 820.0, 2700.0, 12000.0
RBLEED, ROUT_DC = 20000.0, 50000.0
MIM_FF = 1.5e-3


def mim_wl(c_pf: float) -> tuple[str, str]:
    side = max(7.0, min(math.sqrt(c_pf / MIM_FF), 200.0))
    return f"{side:.2f}u", f"{side:.2f}u"


def rppd_l(ohms: float, w_um: float = 2.0) -> float:
    return round(float(ohms) * float(w_um) / 260.0, 3)


def rhigh_l(ohms: float, w_um: float = 0.5) -> float:
    return round(float(ohms) * float(w_um) / 1300.0, 3)


def q(v: float) -> float:
    return round(float(v), 3)


class LnaLeaf(LeafBase):
    def _r_terms(self, cid, t):
        boxes = []
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                boxes.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
        if len(boxes) < 2:
            raise RuntimeError("resistor terminals")
        boxes.sort(key=lambda b: b.bottom)
        return boxes[0], boxes[-1]

    def _text_xy(self, t, tx):
        dbu = self.ly.dbu
        pt = t.trans(pya.Point(int(tx.x), int(tx.y)))
        return q(pt.x * dbu), q(pt.y * dbu)

    def _mim_pins(self, cid, t):
        out = {}
        for s in self.ly.cell(cid).shapes(self.ly.layer(63, 0)).each():
            if s.is_text() and s.text.string in ("PLUS", "MINUS", "TIE"):
                out[s.text.string] = self._text_xy(t, s.text)
        if set(out) != {"PLUS", "MINUS", "TIE"}:
            raise RuntimeError(f"rfcmim pins {out}")
        return out

    def _m2(self, c, x0, y0, x1, y1, w=0.5):
        """Same-layer L — only for short same-net stubs (no crossings)."""
        h = 0.5 * w
        self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m2(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def _m1(self, c, x0, y0, x1, y1, w=0.5):
        h = 0.5 * w
        self.box_m1(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m1(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def _track(self, key: str) -> float:
        """Unique M3 horizontal trunk Y per net (3.0 µm pitch)."""
        if key not in self._net_track:
            self._net_track[key] = q(
                self._track_base - 3.0 * len(self._net_track))
        return self._net_track[key]

    def _alloc_vert_x(self, net_key: str, x_hint: float) -> float:
        """M2 vertical X near endpoint; ≥1.0 µm from every other net's verticals.

        Shared pin-X spines were the P3.8b mega-short
        (g0|g1|iref|rf_in|rf_out|vr_ana2) [LVS]. Short M2 H jog (≤2 µm) to
        the free column; no long M2 H across the cell.
        """
        key = (net_key, round(float(x_hint), 1))
        if key in self._vert_x:
            return self._vert_x[key]
        others = [v for k, v in self._vert_x.items() if k[0] != net_key]
        step = 1.0
        signed = [0.0, step, -step, 2 * step, -2 * step, 3 * step, -3 * step]
        for d in signed:
            cand = q(x_hint + d)
            if abs(cand - x_hint) > 2.0:
                continue
            if all(abs(cand - u) >= 1.0 for u in others):
                self._vert_x[key] = cand
                return cand
        # No short jog free: keep hint X (caller must not draw long M2 H).
        # Prefer slight east nudge past nearest conflict within 2 µm.
        cand = q(x_hint)
        for _ in range(8):
            if all(abs(cand - u) >= 1.0 for u in others):
                break
            cand = q(cand + 0.5)
            if abs(cand - x_hint) > 2.0:
                cand = q(x_hint)
                break
        self._vert_x[key] = cand
        return cand

    def box_m3(self, cell, x0, y0, x1, y1):
        if not hasattr(self, "m3") or self.m3 is None:
            self.m3 = self.ly.layer(30, 0)
        cell.shapes(self.m3).insert(pya.DBox(x0, y0, x1, y1))

    def _route(self, c, vs23, x0, y0, x1, y1, net_key: str, w: float = 0.5):
        """M2 verticals at unique X + M3 horizontal at unique Y (no long M2 H).

        Parent M1 is not used for signal joins; pins leave on M2.
        """
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        if abs(x0 - x1) < 0.05 and abs(y0 - y1) < 0.05:
            return
        h = 0.5 * w
        if abs(x0 - x1) < 0.05:
            self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
            return
        if abs(y0 - y1) < 0.05:
            self.box_m2(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
            return
        ty = self._track(net_key)
        xs = []
        for x, y in ((x0, y0), (x1, y1)):
            xv = self._alloc_vert_x(net_key, x)
            if abs(xv - x) >= 0.05:
                self.box_m2(c, min(x, xv) - h, y - h, max(x, xv) + h, y + h)
            self.box_m2(c, xv - h, min(y, ty) - h, xv + h, max(y, ty) + h)
            self.place(c, vs23, xv, ty)
            xs.append(xv)
        self.box_m3(c, min(xs) - h, ty - h, max(xs) + h, ty + h)

    def build(self):
        self._out = OUT
        self._ls_pads = None  # (la_xy, lc_xy) for LVS black-box pads
        self._net_track = {}
        self._vert_x = {}  # (net_key, ep) -> unique M2 vertical X
        self._track_base = 30.0
        c = self.ly.create_cell(CELL)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs2tm1 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs2tm2 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._vs23 = vs23
        nog = {"guardRingType": "none"}

        ms = self.pcell("nmos", {"w": f"{W_IN:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        mc = self.pcell("nmos", {"w": f"{W_CAS:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        mref = self.pcell("nmos", {"w": f"{W_REF:g}u", "l": f"{L_MOS:g}u", "ng": NG_REF, "m": 1, **nog})
        sw = self.pcell("nmos", {"w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})
        invn = self.pcell("nmos", {"w": "0.5u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})
        invp = self.pcell("pmos", {"w": "1.0u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})

        y0 = 50.0
        bb_ms, t_ms = self.place(c, ms, 80.0, y0)
        bb_mc, t_mc = self.place(c, mc, 80.0, bb_ms.top + 12.0)
        bb_ref, t_ref = self.place(c, mref, bb_ms.left - 35.0, y0)

        h_ms = self._nmos_hooks(c, vs12, ms, t_ms)
        h_mc = self._nmos_hooks(c, vs12, mc, t_mc)
        h_ref = self._nmos_hooks(c, vs12, mref, t_ref)
        for h in (h_ms, h_mc, h_ref):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])

        gx_ms, gy_ms = self._gate_off_activ(
            c, h_ms["gates"], h_ms["at"], h_ms["al"], h_ms["ar"], "west")
        gx_mc, gy_mc = self._gate_off_activ(
            c, h_mc["gates"], h_mc["at"], h_mc["al"], h_mc["ar"], "east")
        gx_ref, gy_ref = self._gate_off_activ(
            c, h_ref["gates"], h_ref["at"], h_ref["al"], h_ref["ar"], "west")
        for gx, gy in ((gx_ms, gy_ms), (gx_mc, gy_mc), (gx_ref, gy_ref)):
            self._via12(c, vs12, gx, gy)
        gx_ms, gy_ms, gx_mc, gy_mc, gx_ref, gy_ref = map(
            q, (gx_ms, gy_ms, gx_mc, gy_mc, gx_ref, gy_ref))

        # cas node M2 (ms.d – mc.s)
        self.box_m2(
            c,
            min(h_ms["dx"], h_mc["sx"]) - 0.5,
            min(h_ms["dy"], h_mc["sy"]) - 0.5,
            max(h_ms["dx"], h_mc["sx"]) + 0.5,
            max(h_ms["dy"], h_mc["sy"]) + 0.5,
        )

        # Resistors
        rload = self.pcell("rppd", {
            "R": f"{RLOAD:g}", "w": "2.0u", "l": f"{rppd_l(RLOAD):g}u",
            "b": 0, "Calculate": "R", **nog})
        rbias = self.pcell("rhigh", {
            "R": f"{RBIAS:g}", "w": "0.5u", "l": f"{rhigh_l(RBIAS):g}u",
            "b": 0, "Calculate": "R", **nog})
        rtie = self.pcell("rppd", {
            "R": "65", "w": "2.0u", "l": "0.50u", "b": 0, "Calculate": "R", **nog})

        def mk_rppd(ohms):
            return self.pcell("rppd", {
                "R": f"{ohms:g}", "w": "1.0u", "l": f"{rppd_l(ohms, 1.0):g}u",
                "b": 0, "Calculate": "R", **nog})

        rs6, rs12, rs24 = mk_rppd(RS6), mk_rppd(RS12), mk_rppd(RS24)
        rbleed = self.pcell("rhigh", {
            "R": f"{RBLEED:g}", "w": "0.5u", "l": f"{rhigh_l(RBLEED):g}u",
            "b": 0, "Calculate": "R", **nog})
        rout = self.pcell("rhigh", {
            "R": f"{ROUT_DC:g}", "w": "0.5u", "l": f"{rhigh_l(ROUT_DC):g}u",
            "b": 0, "Calculate": "R", **nog})

        bb_rl, t_rl = self.place(c, rload, 80.0, bb_mc.top + 18.0)
        bb_rb, t_rb = self.place(c, rbias, bb_ref.left, bb_ref.top + 10.0)
        bb_tie, t_tie = self.place(c, rtie, bb_ref.left - 18.0, bb_ref.bottom)

        # MIMs east
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        cg = self.pcell("rfcmim", {"w": w_cg, "l": l_cg, "wfeed": "5.0u"})
        cout = self.pcell("rfcmim", {"w": w_co, "l": l_co, "wfeed": "5.0u"})
        cex = self.pcell("rfcmim", {"w": w_cx, "l": l_cx, "wfeed": "5.0u"})
        x_mim = max(bb_ms.right, bb_mc.right) + 30.0
        bb_cg, t_cg = self.place(c, cg, x_mim, y0)
        bb_cx, t_cx = self.place(c, cex, x_mim, bb_cg.top + 12.0)
        bb_co, t_co = self.place(c, cout, x_mim, bb_cx.top + 12.0)
        p_cg, p_cx, p_co = self._mim_pins(cg, t_cg), self._mim_pins(cex, t_cx), self._mim_pins(cout, t_co)

        # Fab inductor west (IND texts stripped from a copy used only for area/DRC)
        ls = self.pcell("inductor3", {
            "w": "2u", "s": "2.1u", "d": "60u", "nr_r": 4, "guardRingType": "none",
        })
        loc = self.ly.cell(ls).bbox().to_dtype(self.ly.dbu)
        x_ls = bb_ms.left - loc.width() - 20.0 - loc.left
        y_ls = bb_ms.bottom - loc.bottom
        bb_ls, t_ls = self.place(c, ls, x_ls, y_ls)
        # LVS black-box: TM2 pads at LA/LC; do NOT leave IND.pin as top ports —
        # cover by routing into src/gnd M2 and delete texts on a flat copy later.
        la = lc = None
        for lyr in self.ly.cell(ls).layout().layer_indexes():
            for s in self.ly.cell(ls).shapes(lyr).each():
                if s.is_text() and s.text.string in ("LA", "LC"):
                    xy = self._text_xy(t_ls, s.text)
                    if s.text.string == "LA":
                        la = xy
                    else:
                        lc = xy
        if not la or not lc:
            # fallback relative to bbox
            la = (q(bb_ls.left + 10.0), q(bb_ls.bottom + 2.0))
            lc = (q(bb_ls.right - 10.0), q(bb_ls.bottom + 2.0))
        self._ls_pads = (la, lc)
        self.place(c, vs2tm2, la[0], la[1])
        self.place(c, vs2tm2, lc[0], lc[1])

        # Attenuator
        x_att = bb_co.right + 25.0
        sws = []
        for i in range(8):
            bb_s, t_s = self.place(
                c, sw, x_att + (i % 2) * 42.0, y0 + (i // 2) * 38.0)
            h_s = self._nmos_hooks(c, vs12, sw, t_s)
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h_s[k] = q(h_s[k])
            gx, gy = self._gate_off_activ(
                c, h_s["gates"], h_s["at"], h_s["al"], h_s["ar"],
                "west" if i % 2 == 0 else "east")
            self._via12(c, vs12, gx, gy)
            h_s["gx"], h_s["gy"] = q(gx), q(gy)
            sws.append((bb_s, h_s))

        bb_i0n, t_i0n = self.place(c, invn, x_att, y0 + 170.0)
        bb_i0p, t_i0p = self.place(c, invp, x_att + 28.0, y0 + 170.0)
        bb_i1n, t_i1n = self.place(c, invn, x_att, y0 + 198.0)
        bb_i1p, t_i1p = self.place(c, invp, x_att + 28.0, y0 + 198.0)
        h_i0n = self._nmos_hooks(c, vs12, invn, t_i0n)
        h_i0p = self._pmos_hooks(c, vs12, invp, t_i0p)
        h_i1n = self._nmos_hooks(c, vs12, invn, t_i1n)
        h_i1p = self._pmos_hooks(c, vs12, invp, t_i1p)
        for h in (h_i0n, h_i0p, h_i1n, h_i1p):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                if k in h:
                    h[k] = q(h[k])
        for h, side in (
            (h_i0n, "west"), (h_i0p, "east"), (h_i1n, "west"), (h_i1p, "east"),
        ):
            gx, gy = self._gate_off_activ(
                c, h["gates"], h["at"], h["al"], h["ar"], side)
            self._via12(c, vs12, gx, gy)
            h["gx"], h["gy"] = q(gx), q(gy)

        bb_rs6, t_rs6 = self.place(c, rs6, x_att + 90.0, y0)
        bb_rs12, t_rs12 = self.place(c, rs12, x_att + 90.0, y0 + 45.0)
        bb_rs24, t_rs24 = self.place(c, rs24, x_att + 90.0, y0 + 90.0)
        bb_rbl, t_rbl = self.place(c, rbleed, x_att + 90.0, y0 + 135.0)
        bb_rout, t_rout = self.place(c, rout, x_att + 90.0, y0 + 180.0)

        def rc(bb):
            return q(0.5 * (bb.left + bb.right)), q(0.5 * (bb.bottom + bb.top))

        rl_b, rl_t = self._r_terms(rload, t_rl)
        rb_b, rb_t = self._r_terms(rbias, t_rb)
        tie_b, tie_t = self._r_terms(rtie, t_tie)
        rs6_b, rs6_t = self._r_terms(rs6, t_rs6)
        rs12_b, rs12_t = self._r_terms(rs12, t_rs12)
        rs24_b, rs24_t = self._r_terms(rs24, t_rs24)
        rbl_b, rbl_t = self._r_terms(rbleed, t_rbl)
        rout_b, rout_t = self._r_terms(rout, t_rout)

        # --- Local routing: unique M2 V X + unique M3 trunk Y per net ---
        y_g = q(min(bb_ms.bottom, bb_ls.bottom) - 6.0)
        self._track_base = y_g - 4.0
        vs23 = self._vs23

        # rload: bot drain, top vr
        self._via12(c, vs12, h_mc["dx"], h_mc["dy"])
        xd, yd = rc(rl_b)
        self._via12(c, vs12, xd, yd)
        self._route(c, vs23, h_mc["dx"], h_mc["dy"], xd, yd, "drain")
        xt, yt = rc(rl_t)
        self._via12(c, vs12, xt, yt)
        net_vr = (xt, yt)

        # rbias / vbias / gate
        xb, yb = rc(rb_b)
        self._via12(c, vs12, xb, yb)
        self._via12(c, vs12, h_ref["dx"], h_ref["dy"])
        self._route(c, vs23, h_ref["dx"], h_ref["dy"], xb, yb, "vbias")
        self._route(c, vs23, h_ref["dx"], h_ref["dy"], gx_ref, gy_ref, "vbias")
        xtb, ytb = rc(rb_t)
        self._via12(c, vs12, xtb, ytb)
        self._route(c, vs23, xtb, ytb, gx_ms, gy_ms, "gate")
        net_vbias = (h_ref["dx"], h_ref["dy"])
        net_gate = (gx_ms, gy_ms)
        net_vcas = (gx_mc, gy_mc)

        xib, yib = rc(tie_b)
        xit, yit = rc(tie_t)
        self._via12(c, vs12, xit, yit)
        self._route(c, vs23, xit, yit, net_vbias[0], net_vbias[1], "vbias")
        self._via12(c, vs12, xib, yib)
        net_iref = (xib, yib)

        # Ls: LA→src (M2 only — do NOT strap src M1 to y_g gnd bar), LC→gnd
        self._via12(c, vs12, h_ms["sx"], h_ms["sy"])
        self._route(c, vs23, la[0], la[1], h_ms["sx"], h_ms["sy"], "src")
        self._via12(c, vs12, lc[0], y_g)
        self._m2(c, lc[0], lc[1], lc[0], y_g)  # pure vertical
        self._m1(c, lc[0], y_g, lc[0] + 0.01, y_g)  # local gnd pad at LC via
        # ref source → gnd (diode-connected mirror); input src stays off gnd metal
        self._m1(c, h_ref["sx"], y_g, h_ref["sx"], h_ref["sy"])
        net_src = (h_ms["sx"], h_ms["sy"])

        def mim_route(pins, plus_xy, minus_xy, plus_net, minus_net):
            px, py = pins["PLUS"]
            mx, my = pins["MINUS"]
            tx, ty = pins["TIE"]
            self.place(c, vs2tm1, px, py)
            self.place(c, vs25, mx, my)
            if plus_xy:
                self._route(c, vs23, px, py, plus_xy[0], plus_xy[1], plus_net)
            if minus_xy:
                self._route(c, vs23, mx, my, minus_xy[0], minus_xy[1], minus_net)
            self._m1(c, tx, y_g, tx, ty)

        net_rfin = p_cg["PLUS"]
        mim_route(p_cg, None, net_gate, "rfin", "gate")
        mim_route(p_cx, net_gate, net_src, "gate", "src")
        net_att = p_co["MINUS"]
        mim_route(p_co, (h_mc["dx"], h_mc["dy"]), None, "drain", "att")

        for top, bot in ((rs6_t, rs6_b), (rs12_t, rs12_b), (rs24_t, rs24_b)):
            xt, yt = rc(top)
            self._via12(c, vs12, xt, yt)
            self._route(c, vs23, xt, yt, net_att[0], net_att[1], "att")
        n6, n12, n24 = rc(rs6_b), rc(rs12_b), rc(rs24_b)
        for nx, ny in (n6, n12, n24):
            self._via12(c, vs12, nx, ny)
        xt, yt = rc(rbl_t)
        xb, yb = rc(rbl_b)
        self._via12(c, vs12, xt, yt)
        self._route(c, vs23, xt, yt, net_att[0], net_att[1], "att")
        self._via12(c, vs12, xb, yb)
        self._m1(c, xb, y_g, xb, yb)

        def mid_join(ha, hb, key):
            self._route(c, vs23, ha["dx"], ha["dy"], hb["sx"], hb["sy"], key)

        self._route(c, vs23, sws[0][1]["sx"], sws[0][1]["sy"],
                    net_att[0], net_att[1], "att")
        mid_join(sws[0][1], sws[1][1], "mid00")
        net_rfout = (sws[1][1]["dx"], sws[1][1]["dy"])
        self._via12(c, vs12, net_rfout[0], net_rfout[1])
        self._route(c, vs23, sws[2][1]["sx"], sws[2][1]["sy"], n6[0], n6[1], "n6")
        mid_join(sws[2][1], sws[3][1], "mid01")
        self._route(c, vs23, sws[3][1]["dx"], sws[3][1]["dy"],
                    net_rfout[0], net_rfout[1], "rfout")
        self._route(c, vs23, sws[4][1]["sx"], sws[4][1]["sy"],
                    n12[0], n12[1], "n12")
        mid_join(sws[4][1], sws[5][1], "mid10")
        self._route(c, vs23, sws[5][1]["dx"], sws[5][1]["dy"],
                    net_rfout[0], net_rfout[1], "rfout")
        self._route(c, vs23, sws[6][1]["sx"], sws[6][1]["sy"],
                    n24[0], n24[1], "n24")
        mid_join(sws[6][1], sws[7][1], "mid11")
        self._route(c, vs23, sws[7][1]["dx"], sws[7][1]["dy"],
                    net_rfout[0], net_rfout[1], "rfout")

        # Inverter internals: short local M2 only
        self._m2(c, h_i0n["dx"], h_i0n["dy"], h_i0p["dx"], h_i0p["dy"])
        self._m2(c, h_i1n["dx"], h_i1n["dy"], h_i1p["dx"], h_i1p["dy"])
        self._m2(c, h_i0n["gx"], h_i0n["gy"], h_i0p["gx"], h_i0p["gy"])
        self._m2(c, h_i1n["gx"], h_i1n["gy"], h_i1p["gx"], h_i1p["gy"])
        self._m1(c, h_i0n["sx"], y_g, h_i0n["sx"], h_i0n["sy"])
        self._m1(c, h_i1n["sx"], y_g, h_i1n["sx"], h_i1n["sy"])
        self._via12(c, vs12, h_i0p["sx"], h_i0p["sy"])
        self._via12(c, vs12, h_i1p["sx"], h_i1p["sy"])
        self._route(c, vs23, h_i0p["sx"], h_i0p["sy"], net_vr[0], net_vr[1], "vr")
        self._route(c, vs23, h_i1p["sx"], h_i1p["sy"], net_vr[0], net_vr[1], "vr")
        net_g0, net_g0b = (h_i0n["gx"], h_i0n["gy"]), (h_i0n["dx"], h_i0n["dy"])
        net_g1, net_g1b = (h_i1n["gx"], h_i1n["gy"]), (h_i1n["dx"], h_i1n["dy"])
        for idx, net, key in (
            (0, net_g0b, "g0b"), (4, net_g0b, "g0b"), (2, net_g0, "g0"),
            (6, net_g0, "g0"), (1, net_g1b, "g1b"), (3, net_g1b, "g1b"),
            (5, net_g1, "g1"), (7, net_g1, "g1"),
        ):
            h = sws[idx][1]
            self._route(c, vs23, h["gx"], h["gy"], net[0], net[1], key)
        xt, yt = rc(rout_t)
        xb, yb = rc(rout_b)
        self._via12(c, vs12, xt, yt)
        self._route(c, vs23, xt, yt, net_rfout[0], net_rfout[1], "rfout")
        self._via12(c, vs12, xb, yb)
        self._m1(c, xb, y_g, xb, yb)

        bbs = [
            bb_ms, bb_mc, bb_ref, bb_rl, bb_rb, bb_cg, bb_cx, bb_co, bb_ls,
            bb_rs6, bb_rs12, bb_rs24, bb_rbl, bb_rout, bb_tie,
            bb_i0n, bb_i0p, bb_i1n, bb_i1p,
        ] + [s[0] for s in sws]
        core_l = min(b.left for b in bbs) - 2.0
        core_b = min(y_g - 2.0, min(b.bottom for b in bbs) - 2.0)
        core_r = max(b.right for b in bbs) + 2.0
        core_t = max(b.top for b in bbs) + 2.0
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=True)
        cx = q(0.5 * (fr["ox0"] + fr["ox1"]))
        cy = q(0.5 * (fr["oy0"] + fr["oy1"]))

        # Face pins + joins. Stagger via X/Y so M2 verticals do not merge into
        # one west/east/centre spine (that shorted all face nets) [TOOL].
        pin_map = {
            "rf_in": (fr["pin_w"], cy - 30.0, fr["ix0"] + 2.0, cy - 30.0, net_rfin),
            "iref": (fr["pin_w"], cy, fr["ix0"] + 5.0, cy, net_iref),
            "vcas": (fr["pin_w"], cy + 30.0, fr["ix0"] + 8.0, cy + 30.0, net_vcas),
            "rf_out": (fr["pin_e"], cy - 30.0, fr["ix1"] - 2.0, cy - 30.0, net_rfout),
            "g0": (fr["pin_e"], cy, fr["ix1"] - 5.0, cy, net_g0),
            "g1": (fr["pin_e"], cy + 30.0, fr["ix1"] - 8.0, cy + 30.0, net_g1),
            "vr_ana2": (cx - 10.0, fr["pin_n"], cx - 10.0, fr["iy1"] - 2.0, net_vr),
            "gnd": (cx + 10.0, fr["pin_s"], cx + 10.0, fr["iy0"] + 2.0, (cx + 10.0, y_g)),
        }
        for name, (px, py, vx, vy, net) in pin_map.items():
            self.face_pin_m2(c, vs12, name, px, py, via_x=vx, via_y=vy)
            if name == "rf_in":
                self.place(c, vs2tm1, net[0], net[1])
                self._route(c, vs23, vx, vy, net[0], net[1], "rfin")
            elif name == "gnd":
                self._m1(c, vx, fr["oy0"] + 0.5, vx, y_g)
                self._m1(c, vx, y_g, net[0], y_g)
            else:
                self._route(c, vs23, vx, vy, net[0], net[1], name)

        gds = os.path.join(self._out, f"{CELL}.gds")
        self.ly.write(gds)
        # LVS GDS: drop fab spiral (shorts LA–LB–LC); keep TM2 pads + strip pin texts
        gds_lvs = os.path.join(self._out, f"{CELL}_lvs.gds")
        self._write_lvs_gds(gds, gds_lvs, self._ls_pads)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = c.bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        self.say(f"wrote LVS gds {gds_lvs} (inductor3 → pads, LA/LB/LC texts stripped)")
        spice = self._spice()
        open(os.path.join(self._out, f"{CELL}.spice"), "w").write(spice)
        self.say(f"faces={self.faces}")
        return gds, area, bb

    def _write_lvs_gds(self, gds_in: str, gds_out: str, pads) -> None:
        ly = pya.Layout()
        ly.read(gds_in)
        top = ly.top_cell()
        # Remove inductor3 instances (spiral metal shorts LA–CT–LB in LVS stack)
        for inst in list(top.each_inst()):
            if "inductor3" in (inst.cell.name or ""):
                top.erase(inst)
        # TM2 black-box pads at former LA / LC (src / gnd)
        tm2 = None
        for li in ly.layer_indexes():
            info = ly.get_info(li)
            if info.name == "TopMetal2" and info.datatype == 0:
                tm2 = li
                break
        if tm2 is None:
            tm2 = ly.layer(134, 0)
        if pads:
            la, lc = pads
            for x, y in (la, lc):
                top.shapes(tm2).insert(
                    pya.DBox(x - 4.0, y - 4.0, x + 4.0, y + 4.0))
        kill = {"LA", "LB", "LC", "inductor3"}
        for cell in ly.each_cell():
            for li in ly.layer_indexes():
                info = ly.get_info(li)
                if info.datatype != 25 and info.layer != 63 and "IND" not in (
                        info.name or ""):
                    continue
                to_del = []
                for s in cell.shapes(li).each():
                    if s.is_text() and s.text.string in kill:
                        to_del.append(s)
                    elif info.datatype == 2 and "IND" in (info.name or ""):
                        to_del.append(s)
                for s in to_del:
                    cell.shapes(li).erase(s)
        ly.write(gds_out)

    def _spice(self) -> str:
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        rl, rb = rppd_l(RLOAD), rhigh_l(RBIAS)
        # Black-box inductor3: LA=src LC=gnd LB=gnd (CT tied)
        lines = [
            f"* {CELL} P3.8b leaf [SCH]",
            f".subckt {CELL} " + " ".join(PORTS),
            f"Xms cas gate src gnd sg13_lv_nmos w={W_IN:g}u l={L_MOS:g}u ng={NG} m=1",
            f"Xmc drain vcas cas gnd sg13_lv_nmos w={W_CAS:g}u l={L_MOS:g}u ng={NG} m=1",
            f"Xmref vbias vbias gnd gnd sg13_lv_nmos w={W_REF:g}u l={L_MOS:g}u ng={NG_REF} m=1",
            f"Rr_iref_tie iref vbias gnd rppd w=2.0u l=0.50u ps=0u b=0 m=1",
            f"Rrbias vbias gate gnd rhigh w=0.5u l={rb:g}u ps=0u b=0 m=1",
            f"Rrload vr_ana2 drain gnd rppd w=2.0u l={rl:g}u ps=0u b=0 m=1",
            f"Xls src gnd gnd inductor3 w=2u s=2.1u d=60u nr_r=4",
            f"Ccg rf_in gate gnd rfcmim w={w_cg} l={l_cg} wfeed=5u m=1",
            f"Ccex gate src gnd rfcmim w={w_cx} l={l_cx} wfeed=5u m=1",
            f"Ccout drain att_in gnd rfcmim w={w_co} l={l_co} wfeed=5u m=1",
            f"Rrbleed att_in gnd gnd rhigh w=0.5u l={rhigh_l(RBLEED):g}u ps=0u b=0 m=1",
            f"Rrs6 att_in n6 gnd rppd w=1.0u l={rppd_l(RS6,1.0):g}u ps=0u b=0 m=1",
            f"Rrs12 att_in n12 gnd rppd w=1.0u l={rppd_l(RS12,1.0):g}u ps=0u b=0 m=1",
            f"Rrs24 att_in n24 gnd rppd w=1.0u l={rppd_l(RS24,1.0):g}u ps=0u b=0 m=1",
            f"Xinv0p g0b g0 vr_ana2 vr_ana2 sg13_lv_pmos w=1.0u l={L_MOS:g}u ng=1 m=1",
            f"Xinv0n g0b g0 gnd gnd sg13_lv_nmos w=0.5u l={L_MOS:g}u ng=1 m=1",
            f"Xinv1p g1b g1 vr_ana2 vr_ana2 sg13_lv_pmos w=1.0u l={L_MOS:g}u ng=1 m=1",
            f"Xinv1n g1b g1 gnd gnd sg13_lv_nmos w=0.5u l={L_MOS:g}u ng=1 m=1",
            f"Xp00a mid00 g0b att_in gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp00b rf_out g1b mid00 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp01a mid01 g0 n6 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp01b rf_out g1b mid01 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp10a mid10 g0b n12 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp10b rf_out g1 mid10 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp11a mid11 g0 n24 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Xp11b rf_out g1 mid11 gnd sg13_lv_nmos w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1",
            f"Rrout_dc rf_out gnd gnd rhigh w=0.5u l={rhigh_l(ROUT_DC):g}u ps=0u b=0 m=1",
            ".ends",
            "",
            "* LVS black-box for spiral (metal pads only in _lvs.gds)",
            ".subckt inductor3 LA LC LB",
            ".ends",
            "",
        ]
        return "\n".join(lines)


def main() -> int:
    b = LnaLeaf()
    gds, area, bb = b.build()
    text = (
        f"# P3.8b rx_lna layout build\n\n"
        f"| Item | Value | Tag |\n"
        f"|---|---|---|\n"
        f"| gds | `{gds}` | GDS |\n"
        f"| gds_lvs | `{os.path.join(OUT, CELL + '_lvs.gds')}` | GDS |\n"
        f"| area | {area:.4f} mm² | GDS |\n"
        f"| bbox | {bb} | GDS |\n"
        f"| faces | {b.faces} | GDS |\n"
        f"| Ls | fab inductor3; LVS black-box + IND labels stripped | HAND |\n"
    )
    open(os.path.join(OUT, "summary_build_rx_lna.txt"), "w").write(text)
    open(os.path.join(HERE, "build_log_rx_lna.txt"), "w").write("\n".join(b.log) + "\n")
    print(text, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
