#!/usr/bin/env python3
"""P3.8 — rx_lna leaf layout (D30 / P3.4d) [GDS].

Cascode NMOS + Ls inductor3 + rfcmim Cg/Cex/Cout + rppd/rhigh + attenuator.
Own p+ ring; face pins on M2; parent joins M2/M3 only.

Ports: rf_in rf_out vr_ana2 iref vcas g0 g1 gnd
  (sch uses 0 for gnd; LVS spice adds gnd pin)

Run inside hpretl/iic-osic-tools:2026.10:
  cd /foss/designs/analog/rx/layout/p38
  python3 -u build_rx_lna.py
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

# Reuse PLL leaf base (p+ ring, M2 pins, via helpers)
PLL = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "pll", "layout", "p275a"))
VR = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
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

# Device sizes match build_lna.py / rx_lna_core.inc [SCH]
W_IN, W_CAS, NG = 100.0, 100.0, 20
W_REF, NG_REF = 5.0, 1
W_SW, NG_SW = 80.0, 16
L_MOS = 0.13
RLOAD = 280.0
RBIAS = 5000.0
RS6, RS12, RS24 = 820.0, 2700.0, 12000.0
RBLEED, ROUT_DC = 20000.0, 50000.0
# rfcmim: 1.5 fF/µm² [PDK]; Cg/Cout 20 pF → ~115 µm side; Cex 3.3 pF → ~47 µm
MIM_FF = 1.5e-3  # fF/µm² as pF/µm² = 1.5e-3


def mim_wl(c_pf: float) -> tuple[str, str]:
    side = math.sqrt(c_pf / MIM_FF)
    side = max(7.0, min(side, 200.0))
    return f"{side:.2f}u", f"{side:.2f}u"


def rppd_l(ohms: float, w_um: float = 2.0) -> float:
    """rppd Rspec≈260 Ω/sq [PDK]."""
    return round(float(ohms) * float(w_um) / 260.0, 3)


def rhigh_l(ohms: float, w_um: float = 0.5) -> float:
    """rhigh Rspec≈1300 Ω/sq [PDK]."""
    return round(float(ohms) * float(w_um) / 1300.0, 3)


def q(v: float) -> float:
    return round(float(v), 3)


class LnaLeaf(LeafBase):
    def _r_terms(self, cid, t):
        """Bottom/top M1 resistor terminals in parent coords."""
        boxes = []
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                boxes.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
        if len(boxes) < 2:
            raise RuntimeError("resistor: need 2 M1 terminals")
        boxes.sort(key=lambda b: b.bottom)
        return boxes[0], boxes[-1]

    def _text_xy(self, t, tx) -> tuple[float, float]:
        """Parent-µm coords for a shape text under instance Trans t."""
        dbu = self.ly.dbu
        pt = t.trans(pya.Point(int(tx.x), int(tx.y)))
        return q(pt.x * dbu), q(pt.y * dbu)

    def _mim_pins(self, cid, t):
        """PLUS/MINUS/TIE centres from TEXT.drawing (parent coords)."""
        cell = self.ly.cell(cid)
        out = {}
        for s in cell.shapes(self.ly.layer(63, 0)).each():
            if not s.is_text():
                continue
            tx = s.text
            if tx.string in ("PLUS", "MINUS", "TIE"):
                out[tx.string] = self._text_xy(t, tx)
        if set(out) != {"PLUS", "MINUS", "TIE"}:
            raise RuntimeError(f"rfcmim pins {out}")
        return out

    def _ind_pins(self, cid, t):
        """LA/LB/LC from IND.text (parent coords)."""
        cell = self.ly.cell(cid)
        out = {}
        for lyr in cell.layout().layer_indexes():
            for s in cell.shapes(lyr).each():
                if not s.is_text():
                    continue
                tx = s.text
                if tx.string in ("LA", "LB", "LC"):
                    out[tx.string] = self._text_xy(t, tx)
        if "LA" not in out or "LC" not in out:
            raise RuntimeError(f"inductor pins {out}")
        return out

    def _m2_jog(self, c, x0, y0, x1, y1, w=0.7):
        """Manhattan M2: vertical then horizontal."""
        h = 0.5 * w
        self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m2(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def _m1_jog(self, c, x0, y0, x1, y1, w=0.7):
        h = 0.5 * w
        self.box_m1(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m1(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def build(self):
        # LeafBase.write_cell uses pll OUT; keep artifacts here.
        global OUT
        self._out = OUT
        c = self.ly.create_cell(CELL)
        self._c = c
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
        nog = {"guardRingType": "none"}

        # --- FEOL: cascode stack + ref + attenuator ---
        ms = self.pcell("nmos", {
            "w": f"{W_IN:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        mc = self.pcell("nmos", {
            "w": f"{W_CAS:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        mref = self.pcell("nmos", {
            "w": f"{W_REF:g}u", "l": f"{L_MOS:g}u", "ng": NG_REF, "m": 1, **nog})
        sw = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})
        invn = self.pcell("nmos", {
            "w": "0.5u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})
        invp = self.pcell("pmos", {
            "w": "1.0u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})

        # Place core: ms south, mc north of ms (cascode)
        y0 = 40.0
        bb_ms, t_ms = self.place(c, ms, 40.0, y0)
        y1 = bb_ms.top + 10.0
        bb_mc, t_mc = self.place(c, mc, 40.0, y1)
        # mref west of ms
        bb_ref, t_ref = self.place(
            c, mref, bb_ms.left - 30.0, y0)

        h_ms = self._nmos_hooks(c, vs12, ms, t_ms)
        h_mc = self._nmos_hooks(c, vs12, mc, t_mc)
        h_ref = self._nmos_hooks(c, vs12, mref, t_ref)
        for h in (h_ms, h_mc, h_ref):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])

        # Gate straps
        gx_ms, gy_ms = self._gate_off_activ(
            c, h_ms["gates"], h_ms["at"], h_ms["al"], h_ms["ar"], "west")
        gx_mc, gy_mc = self._gate_off_activ(
            c, h_mc["gates"], h_mc["at"], h_mc["al"], h_mc["ar"], "east")
        gx_ref, gy_ref = self._gate_off_activ(
            c, h_ref["gates"], h_ref["at"], h_ref["al"], h_ref["ar"], "west")
        for gx, gy in ((gx_ms, gy_ms), (gx_mc, gy_mc), (gx_ref, gy_ref)):
            self._via12(c, vs12, gx, gy)

        # M1.b fill on multi-finger S/D stubs (same as pll_rows)
        for h, ng in ((h_ms, NG), (h_mc, NG), (h_ref, NG_REF)):
            if ng > 1:
                self.box_m1(
                    c, h["al"] - 0.30, h["dy"] - 0.70,
                    h["ar"] + 0.30, h["dy"] + 0.50)
                self.box_m1(
                    c, h["al"] - 0.30, h["sy"] - 0.50,
                    h["ar"] + 0.30, h["sy"] + 0.70)

        # cas node: ms drain = mc source (M2)
        self.box_m2(c, min(h_ms["dx"], h_mc["sx"]) - 0.4,
                    min(h_ms["dy"], h_mc["sy"]) - 0.4,
                    max(h_ms["dx"], h_mc["sx"]) + 0.4,
                    max(h_ms["dy"], h_mc["sy"]) + 0.4)

        # --- Resistors ---
        # rload 280 Ω rppd w=2
        rl = rppd_l(RLOAD, 2.0)
        rload = self.pcell("rppd", {
            "R": f"{RLOAD:g}", "w": "2.0u", "l": f"{rl:g}u", "b": 0,
            "Calculate": "R", **nog})
        # rbias 5k rhigh
        rb = rhigh_l(RBIAS, 0.5)
        rbias = self.pcell("rhigh", {
            "R": f"{RBIAS:g}", "w": "0.5u", "l": f"{rb:g}u", "b": 0,
            "Calculate": "R", **nog})
        # attenuator R
        def rppd(ohms):
            ll = rppd_l(ohms, 1.0)
            return self.pcell("rppd", {
                "R": f"{ohms:g}", "w": "1.0u", "l": f"{ll:g}u", "b": 0,
                "Calculate": "R", **nog})

        rs6 = rppd(RS6)
        rs12 = rppd(RS12)
        rs24 = rppd(RS24)
        rbleed = self.pcell("rhigh", {
            "R": f"{RBLEED:g}", "w": "0.5u",
            "l": f"{rhigh_l(RBLEED):g}u", "b": 0, "Calculate": "R", **nog})
        rout = self.pcell("rhigh", {
            "R": f"{ROUT_DC:g}", "w": "0.5u",
            "l": f"{rhigh_l(ROUT_DC):g}u", "b": 0, "Calculate": "R", **nog})
        # 1 Ω tie: use short wide rppd (Lmin≈0.5 µm → Rmin≈65 Ω); accept HAND
        rtie = self.pcell("rppd", {
            "R": "65", "w": "2.0u", "l": "0.50u", "b": 0,
            "Calculate": "R", **nog})

        # Place rload above mc (to vr_ana2)
        y_r = bb_mc.top + 15.0
        bb_rl, t_rl = self.place(c, rload, 40.0, y_r)
        bb_rb, t_rb = self.place(c, rbias, bb_ref.left, bb_ref.top + 8.0)
        bb_tie, t_tie = self.place(c, rtie, bb_ref.left - 20.0, bb_ref.bottom)

        # --- MIMs (rfcmim) east of core ---
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        cg = self.pcell("rfcmim", {"w": w_cg, "l": l_cg, "wfeed": "5.0u"})
        cout = self.pcell("rfcmim", {"w": w_co, "l": l_co, "wfeed": "5.0u"})
        cex = self.pcell("rfcmim", {"w": w_cx, "l": l_cx, "wfeed": "5.0u"})
        x_mim = max(bb_ms.right, bb_mc.right) + 25.0
        bb_cg, t_cg = self.place(c, cg, x_mim, y0)
        bb_cx, t_cx = self.place(c, cex, x_mim, bb_cg.top + 10.0)
        bb_co, t_co = self.place(c, cout, x_mim, bb_cx.top + 10.0)
        p_cg = self._mim_pins(cg, t_cg)
        p_cx = self._mim_pins(cex, t_cx)
        p_co = self._mim_pins(cout, t_co)

        # --- Inductor west of core (Ls: LA=src, LC=gnd, LB=gnd CT) ---
        ls = self.pcell("inductor3", {
            "w": "2u", "s": "2.1u", "d": "60u", "nr_r": 4,
            "guardRingType": "none",
        })
        loc_ls = self.ly.cell(ls).bbox().to_dtype(self.ly.dbu)
        bb_ls, t_ls = self.place(
            c, ls,
            bb_ms.left - loc_ls.width() - 15.0 - loc_ls.left,
            bb_ms.bottom - loc_ls.bottom,
        )
        p_ls = self._ind_pins(ls, t_ls)

        # --- Attenuator row east of cout ---
        x_att = bb_co.right + 20.0
        y_att = y0
        sws = []
        for i in range(8):
            bb_s, t_s = self.place(c, sw, x_att + (i % 2) * 40.0,
                                   y_att + (i // 2) * 35.0)
            h_s = self._nmos_hooks(c, vs12, sw, t_s)
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h_s[k] = q(h_s[k])
            gx, gy = self._gate_off_activ(
                c, h_s["gates"], h_s["at"], h_s["al"], h_s["ar"],
                "west" if i % 2 == 0 else "east")
            self._via12(c, vs12, gx, gy)
            h_s["gx"], h_s["gy"] = q(gx), q(gy)
            if NG_SW > 1:
                self.box_m1(
                    c, h_s["al"] - 0.30, h_s["dy"] - 0.70,
                    h_s["ar"] + 0.30, h_s["dy"] + 0.50)
                self.box_m1(
                    c, h_s["al"] - 0.30, h_s["sy"] - 0.50,
                    h_s["ar"] + 0.30, h_s["sy"] + 0.70)
            sws.append((bb_s, h_s))

        # inv0 / inv1 — keep hooks
        bb_i0n, t_i0n = self.place(c, invn, x_att, y_att + 160.0)
        bb_i0p, t_i0p = self.place(c, invp, x_att + 25.0, y_att + 160.0)
        bb_i1n, t_i1n = self.place(c, invn, x_att, y_att + 185.0)
        bb_i1p, t_i1p = self.place(c, invp, x_att + 25.0, y_att + 185.0)
        h_i0n = self._nmos_hooks(c, vs12, invn, t_i0n)
        h_i0p = self._pmos_hooks(c, vs12, invp, t_i0p)
        h_i1n = self._nmos_hooks(c, vs12, invn, t_i1n)
        h_i1p = self._pmos_hooks(c, vs12, invp, t_i1p)
        for h in (h_i0n, h_i0p, h_i1n, h_i1p):
            for k in ("sx", "sy", "dx", "dy"):
                h[k] = q(h[k])
        # gate exits for inv
        for h, cid, t, side in (
            (h_i0n, invn, t_i0n, "west"), (h_i0p, invp, t_i0p, "east"),
            (h_i1n, invn, t_i1n, "west"), (h_i1p, invp, t_i1p, "east"),
        ):
            gx, gy = self._gate_off_activ(
                c, h["gates"], h["at"], h["al"], h["ar"], side)
            self._via12(c, vs12, gx, gy)
            h["gx"], h["gy"] = q(gx), q(gy)

        # Place series R near att (keep transforms)
        bb_rs6, t_rs6 = self.place(c, rs6, x_att + 80.0, y_att)
        bb_rs12, t_rs12 = self.place(c, rs12, x_att + 80.0, y_att + 40.0)
        bb_rs24, t_rs24 = self.place(c, rs24, x_att + 80.0, y_att + 80.0)
        bb_rbl, t_rbl = self.place(c, rbleed, x_att + 80.0, y_att + 120.0)
        bb_rout, t_rout = self.place(c, rout, x_att + 80.0, y_att + 160.0)

        # ---- Core net routing (M1/M2 + MIM/inductor vias) ----
        # cas: already M2 between ms.d and mc.s
        # gnd: ms/ref sources + inductor LC/LB + MIM TIE + ring
        # src: ms.s + LA + Cex MINUS path
        # gate: ms.g + rbias + Cg MINUS + Cex PLUS
        # drain: mc.d + rload + Cout PLUS
        # vcas: mc.g
        # vbias: mref.g/d + rbias + rtie
        # att_in: Cout MINUS + rbleed + rs* + sw drains/sources per map

        def r_cent(bb):
            return q(0.5 * (bb.left + bb.right)), q(0.5 * (bb.bottom + bb.top))

        # Resistor terminal centres
        rl_bot, rl_top = self._r_terms(rload, t_rl)
        rb_bot, rb_top = self._r_terms(rbias, t_rb)
        tie_bot, tie_top = self._r_terms(rtie, t_tie)
        rs6_b, rs6_t = self._r_terms(rs6, t_rs6)
        rs12_b, rs12_t = self._r_terms(rs12, t_rs12)
        rs24_b, rs24_t = self._r_terms(rs24, t_rs24)
        rbl_b, rbl_t = self._r_terms(rbleed, t_rbl)
        rout_b, rout_t = self._r_terms(rout, t_rout)

        # --- gnd straps (M1) from sources / ties toward south ---
        # (ring added after; extend later)
        y_gnd_bus = min(bb_ms.bottom, bb_ls.bottom) - 4.0

        # --- rload: bot→drain (mc), top→vr_ana2 ---
        self._via12(c, vs12, h_mc["dx"], h_mc["dy"])
        xd, yd = r_cent(rl_bot)
        self._via12(c, vs12, xd, yd)
        self._m2_jog(c, h_mc["dx"], h_mc["dy"], xd, yd)
        xt, yt = r_cent(rl_top)
        self._via12(c, vs12, xt, yt)
        # vr_ana2 bus point (north face later)
        net_vr = (xt, yt)

        # --- rbias: bot→vbias (mref), top→gate ---
        xb, yb = r_cent(rb_bot)
        self._via12(c, vs12, xb, yb)
        self._via12(c, vs12, h_ref["dx"], h_ref["dy"])
        self._m2_jog(c, h_ref["dx"], h_ref["dy"], xb, yb)
        # diode-connect mref: gate to drain
        self._m2_jog(c, h_ref["dx"], h_ref["dy"], gx_ref, gy_ref)
        xtb, ytb = r_cent(rb_top)
        self._via12(c, vs12, xtb, ytb)
        self._m2_jog(c, xtb, ytb, gx_ms, gy_ms)
        net_vbias = (h_ref["dx"], h_ref["dy"])
        net_gate = (gx_ms, gy_ms)

        # --- iref tie resistor → vbias ---
        xib, yib = r_cent(tie_bot)
        xit, yit = r_cent(tie_top)
        self._via12(c, vs12, xit, yit)
        self._m2_jog(c, xit, yit, net_vbias[0], net_vbias[1])
        self._via12(c, vs12, xib, yib)
        net_iref = (xib, yib)

        # --- vcas gate ---
        net_vcas = (gx_mc, gy_mc)

        # --- Inductor: LA→src (ms.s), LC→gnd, LB→gnd ---
        la_x, la_y = p_ls["LA"]
        lc_x, lc_y = p_ls["LC"]
        lb_x, lb_y = p_ls.get("LB", p_ls["LC"])
        self.place(c, vs2tm2, la_x, la_y)
        self.place(c, vs2tm2, lc_x, lc_y)
        self.place(c, vs2tm2, lb_x, lb_y)
        self._via12(c, vs12, h_ms["sx"], h_ms["sy"])
        self._m2_jog(c, la_x, la_y, h_ms["sx"], h_ms["sy"])
        # LC/LB to gnd bus via M2→M1
        self._via12(c, vs12, lc_x, y_gnd_bus)
        self._m2_jog(c, lc_x, lc_y, lc_x, y_gnd_bus)
        self._via12(c, vs12, lb_x, y_gnd_bus)
        self._m2_jog(c, lb_x, lb_y, lb_x, y_gnd_bus)
        self.box_m1(c, min(lc_x, lb_x, h_ms["sx"]) - 0.5, y_gnd_bus - 0.4,
                    max(lc_x, lb_x, h_ms["sx"]) + 0.5, y_gnd_bus + 0.4)
        net_src = (h_ms["sx"], h_ms["sy"])

        # --- MIM helpers: PLUS=TM1 via M2, MINUS=M5 via M2, TIE=M1 gnd ---
        def connect_mim(pins, plus_xy, minus_xy, tie_gnd=True):
            px, py = pins["PLUS"]
            mx, my = pins["MINUS"]
            tx, ty = pins["TIE"]
            self.place(c, vs2tm1, px, py)
            self.place(c, vs25, mx, my)
            if plus_xy:
                self._m2_jog(c, px, py, plus_xy[0], plus_xy[1])
            if minus_xy:
                self._m2_jog(c, mx, my, minus_xy[0], minus_xy[1])
            if tie_gnd:
                # M1 shield already TIE; strap south to gnd bus
                self.box_m1(c, tx - 0.4, y_gnd_bus - 0.4, tx + 0.4, ty + 0.4)

        # Cg: PLUS=rf_in, MINUS=gate
        net_rfin_m = (p_cg["PLUS"][0], p_cg["PLUS"][1])
        connect_mim(p_cg, None, net_gate)
        # Cex: PLUS=gate, MINUS=src
        connect_mim(p_cx, net_gate, net_src)
        # Cout: PLUS=drain, MINUS=att_in
        net_att = (p_co["MINUS"][0], p_co["MINUS"][1])
        connect_mim(p_co, (h_mc["dx"], h_mc["dy"]), None)
        self.place(c, vs25, net_att[0], net_att[1])

        # --- attenuator R: top=att_in, bot=n6/n12/n24 ---
        for (bb_t, bb_b), (top_xy) in (
            ((rs6_t, rs6_b), net_att),
            ((rs12_t, rs12_b), net_att),
            ((rs24_t, rs24_b), net_att),
        ):
            xt, yt = r_cent(bb_t)
            self._via12(c, vs12, xt, yt)
            self._m2_jog(c, xt, yt, top_xy[0], top_xy[1])
        n6 = r_cent(rs6_b)
        n12 = r_cent(rs12_b)
        n24 = r_cent(rs24_b)
        for nx, ny in (n6, n12, n24):
            self._via12(c, vs12, nx, ny)
        # rbleed: top att_in, bot gnd
        xt, yt = r_cent(rbl_t)
        xb, yb = r_cent(rbl_b)
        self._via12(c, vs12, xt, yt)
        self._m2_jog(c, xt, yt, net_att[0], net_att[1])
        self._via12(c, vs12, xb, yb)
        self.box_m1(c, xb - 0.4, y_gnd_bus - 0.4, xb + 0.4, yb + 0.4)

        # Switch map (pairs): p00 att_in→mid00→rf_out; p01 n6; p10 n12; p11 n24
        # sws order: i=0..7 as placed (2-col). Assign:
        # 0,1 = p00a/b; 2,3 = p01a/b; 4,5 = p10a/b; 6,7 = p11a/b
        def tie_sd(h_a, h_b):
            self._m2_jog(c, h_a["dx"], h_a["dy"], h_b["sx"], h_b["sy"])

        # p00a: S=att_in D=mid00; p00b: S=mid00 D=rf_out
        self._m2_jog(c, sws[0][1]["sx"], sws[0][1]["sy"],
                     net_att[0], net_att[1])
        tie_sd(sws[0][1], sws[1][1])
        net_rfout = (sws[1][1]["dx"], sws[1][1]["dy"])
        self._via12(c, vs12, net_rfout[0], net_rfout[1])
        # p01: S=n6
        self._m2_jog(c, sws[2][1]["sx"], sws[2][1]["sy"], n6[0], n6[1])
        tie_sd(sws[2][1], sws[3][1])
        self._m2_jog(c, sws[3][1]["dx"], sws[3][1]["dy"],
                     net_rfout[0], net_rfout[1])
        # p10: S=n12
        self._m2_jog(c, sws[4][1]["sx"], sws[4][1]["sy"], n12[0], n12[1])
        tie_sd(sws[4][1], sws[5][1])
        self._m2_jog(c, sws[5][1]["dx"], sws[5][1]["dy"],
                     net_rfout[0], net_rfout[1])
        # p11: S=n24
        self._m2_jog(c, sws[6][1]["sx"], sws[6][1]["sy"], n24[0], n24[1])
        tie_sd(sws[6][1], sws[7][1])
        self._m2_jog(c, sws[7][1]["dx"], sws[7][1]["dy"],
                     net_rfout[0], net_rfout[1])

        # Gate decode: g0b→p00a,p10a; g0→p01a,p11a; g1b→p00b,p01b; g1→p10b,p11b
        # inv0: in=g0 out=g0b; inv1: in=g1 out=g1b
        # Connect inv drains together (out) and gates together (in)
        self._m2_jog(c, h_i0n["dx"], h_i0n["dy"], h_i0p["dx"], h_i0p["dy"])
        self._m2_jog(c, h_i1n["dx"], h_i1n["dy"], h_i1p["dx"], h_i1p["dy"])
        self._m2_jog(c, h_i0n["gx"], h_i0n["gy"], h_i0p["gx"], h_i0p["gy"])
        self._m2_jog(c, h_i1n["gx"], h_i1n["gy"], h_i1p["gx"], h_i1p["gy"])
        # inv sources: n→gnd, p→vr_ana2
        self.box_m1(c, h_i0n["sx"] - 0.4, y_gnd_bus - 0.4,
                    h_i0n["sx"] + 0.4, h_i0n["sy"] + 0.4)
        self.box_m1(c, h_i1n["sx"] - 0.4, y_gnd_bus - 0.4,
                    h_i1n["sx"] + 0.4, h_i1n["sy"] + 0.4)
        self._via12(c, vs12, h_i0p["sx"], h_i0p["sy"])
        self._via12(c, vs12, h_i1p["sx"], h_i1p["sy"])
        self._m2_jog(c, h_i0p["sx"], h_i0p["sy"], net_vr[0], net_vr[1])
        self._m2_jog(c, h_i1p["sx"], h_i1p["sy"], net_vr[0], net_vr[1])
        net_g0 = (h_i0n["gx"], h_i0n["gy"])
        net_g0b = (h_i0n["dx"], h_i0n["dy"])
        net_g1 = (h_i1n["gx"], h_i1n["gy"])
        net_g1b = (h_i1n["dx"], h_i1n["dy"])
        # switch gates
        for idx, net in (
            (0, net_g0b), (4, net_g0b), (2, net_g0), (6, net_g0),
            (1, net_g1b), (3, net_g1b), (5, net_g1), (7, net_g1),
        ):
            h = sws[idx][1]
            self._m2_jog(c, h["gx"], h["gy"], net[0], net[1])
        # rout_dc: top rf_out, bot gnd
        xt, yt = r_cent(rout_t)
        xb, yb = r_cent(rout_b)
        self._via12(c, vs12, xt, yt)
        self._m2_jog(c, xt, yt, net_rfout[0], net_rfout[1])
        self._via12(c, vs12, xb, yb)
        self.box_m1(c, xb - 0.4, y_gnd_bus - 0.4, xb + 0.4, yb + 0.4)

        # Core bbox before ring
        bbs = [bb_ms, bb_mc, bb_ref, bb_rl, bb_rb, bb_cg, bb_cx, bb_co, bb_ls]
        bbs += [s[0] for s in sws]
        bbs += [bb_i0n, bb_i0p, bb_i1n, bb_i1p, bb_rs6, bb_rs12, bb_rs24,
                bb_rbl, bb_rout, bb_tie]
        core_l = min(b.left for b in bbs) - 2.0
        core_b = min(y_gnd_bus - 2.0, min(b.bottom for b in bbs) - 2.0)
        core_r = max(b.right for b in bbs) + 2.0
        core_t = max(b.top for b in bbs) + 2.0

        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=True)

        # Face pins + join to nets (Via12 inside ring)
        cx = q(0.5 * (fr["ox0"] + fr["ox1"]))
        cy = q(0.5 * (fr["oy0"] + fr["oy1"]))
        pins = {
            "rf_in": (fr["pin_w"], cy - 30.0, fr["ix0"] + 2.0, cy - 30.0,
                      net_rfin_m),
            "iref": (fr["pin_w"], cy, fr["ix0"] + 2.0, cy, net_iref),
            "vcas": (fr["pin_w"], cy + 30.0, fr["ix0"] + 2.0, cy + 30.0,
                     net_vcas),
            "rf_out": (fr["pin_e"], cy - 30.0, fr["ix1"] - 2.0, cy - 30.0,
                       net_rfout),
            "g0": (fr["pin_e"], cy, fr["ix1"] - 2.0, cy, net_g0),
            "g1": (fr["pin_e"], cy + 30.0, fr["ix1"] - 2.0, cy + 30.0,
                   net_g1),
            "vr_ana2": (cx, fr["pin_n"], cx, fr["iy1"] - 2.0, net_vr),
            "gnd": (cx, fr["pin_s"], cx, fr["iy0"] + 2.0, (cx, y_gnd_bus)),
        }
        for name, (px, py, vx, vy, net) in pins.items():
            self.face_pin_m2(c, vs12, name, px, py, via_x=vx, via_y=vy)
            if name == "rf_in":
                # PLUS is TM1 — via already at net; M2 from face via to PLUS
                self.place(c, vs2tm1, net[0], net[1])
                self._m2_jog(c, vx, vy, net[0], net[1])
            elif name == "gnd":
                self.box_m1(c, vx - 0.4, fr["oy0"] + 0.5, vx + 0.4, y_gnd_bus + 0.4)
                self.box_m1(c, min(fr["ox0"], net[0]) , y_gnd_bus - 0.4,
                            max(fr["ox1"], net[0]), y_gnd_bus + 0.4)
            else:
                self._m2_jog(c, vx, vy, net[0], net[1])

        # Extra gnd drops from ms/ref sources
        self.box_m1(c, h_ms["sx"] - 0.4, y_gnd_bus - 0.4,
                    h_ms["sx"] + 0.4, h_ms["sy"] + 0.4)
        self.box_m1(c, h_ref["sx"] - 0.4, y_gnd_bus - 0.4,
                    h_ref["sx"] + 0.4, h_ref["sy"] + 0.4)

        gds = os.path.join(self._out, f"{CELL}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = c.bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        spice = self._spice()
        open(os.path.join(self._out, f"{CELL}.spice"), "w").write(spice)
        self.say(f"faces={self.faces}")
        return gds, area, bb

    def _spice(self) -> str:
        """LVS reference: PDK devices; Ls as inductor3 (LA LC LB); rfcmim."""
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        rl = rppd_l(RLOAD, 2.0)
        rb = rhigh_l(RBIAS, 0.5)
        lines = [
            f"* {CELL} P3.8 leaf [SCH build_lna.py]",
            f".subckt {CELL} " + " ".join(PORTS),
            f"Xms cas gate src gnd sg13_lv_nmos w={W_IN:g}u l={L_MOS:g}u ng={NG} m=1",
            f"Xmc drain vcas cas gnd sg13_lv_nmos w={W_CAS:g}u l={L_MOS:g}u ng={NG} m=1",
            f"Xmref vbias vbias gnd gnd sg13_lv_nmos w={W_REF:g}u l={L_MOS:g}u ng={NG_REF} m=1",
            f"Rr_iref_tie iref vbias gnd rppd w=2.0u l=0.50u ps=0u b=0 m=1",
            f"Rrbias vbias gate gnd rhigh w=0.5u l={rb:g}u ps=0u b=0 m=1",
            f"Rrload vr_ana2 drain gnd rppd w=2.0u l={rl:g}u ps=0u b=0 m=1",
            # inductor3 pins LA LC LB (CT tied gnd) [PDK extract]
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
        ]
        return "\n".join(lines)


def main() -> int:
    b = LnaLeaf()
    gds, area, bb = b.build()
    text = (
        f"# P3.8 rx_lna layout build\n\n"
        f"| Item | Value | Tag |\n"
        f"|---|---|---|\n"
        f"| gds | `{gds}` | GDS |\n"
        f"| area | {area:.4f} mm² | GDS |\n"
        f"| bbox | {bb} | GDS |\n"
        f"| faces | {b.faces} | GDS |\n"
        f"| method | LeafBase p+ ring, M2 pins, pcells | |\n"
        f"| Ls | inductor3 nr_r=4 d=60u (sch 8.2n) | HAND/SCH |\n"
        f"| caps | rfcmim Cg/Cout 20p Cex 3.3p | SCH |\n"
    )
    open(os.path.join(OUT, "summary_build_rx_lna.txt"), "w").write(text)
    open(os.path.join(HERE, "build_log_rx_lna.txt"), "w").write(
        "\n".join(b.log) + "\n")
    print(text, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
