#!/usr/bin/env python3
"""pll_rr_ota — rail-to-rail OTA [join rule / M2 faces / p+ ring].

20 x ng=1. NMOS row under a PMOS row; partners that share a drain sit
on one X so the drain tie is a vertical. Cross-column nets meet on M3
above the devices (M2 risers stay on private X). Supplies are M1.
Face pins are M2.

Ports: inp inn out ibn ibp vdd gnd.

Variants (Miller, decisions 2026-12-11):
  pll_rr_ota_ra  Cccm 5 pF series, out–inp (M5=inp, TM1=out), b=1
  pll_rr_ota_db  Ccdm 10 pF, out–gnd (M5=gnd, TM1=out), b=3

Dummy output mirrors match step-2 rr_ota("db", ..., b=3): only mpa1o,
mnc2o, mnb1o and mpd2o scale (w ×3, l and ng unchanged). Replica stays b=1.

cmim density 1.5 fF/µm². Side = sqrt(C_fF/1.5): 5 pF → 57.735 µm,
10 pF → 81.650 µm. PDK Cmax on one cmim is 8 pF; the 10 pF device is
drawn with Calculate=C so w/l stay at 81.650 µm (the w&l callback
clamps C to 8 pF). Spice uses those w/l and model cap_cmim.
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from build_pll_cp_mir import Route, metal_gap, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402

CELL = "pll_rr_ota"
PORTS = ["inp", "inn", "out", "ibn", "ibp", "vdd", "gnd"]
EXPECT_NG = ",".join(["1"] * 20)
MIM_FF = 1.5  # fF/µm² [PDK]
# PDK cmim Cmax is 8 pF (side 73.03 µm). 5 pF is under that.
# 10 pF is over it; w/l are forced (see module doc).
CCM_FF = 5000.0
CDM_FF = 10000.0
PORT_SIG = ("ibn", "ibp", "inp", "inn", "out")

# Stacked pairs. Drain nets match except the two bias columns.
COLS = [
    ("mbn", 2, 1.0, "ibn", "ibn", "gnd", "mbp", 4, 1.0, "ibp", "ibp", "vdd"),
    ("mtn", 2, 1.0, "tn", "ibn", "gnd", "mtp", 4, 1.0, "tp", "ibp", "vdd"),
    ("mn1", 4, 0.5, "a1", "inp", "tn", "mpa1", 2, 1.0, "a1", "a1", "vdd"),
    ("mn2", 4, 0.5, "a2", "inn", "tn", "mpa2", 2, 1.0, "a2", "a2", "vdd"),
    ("mnc2", 1, 1.0, "c2", "c2", "gnd", "mpa2o", 2, 1.0, "c2", "a2", "vdd"),
    ("mnc2o", 1, 1.0, "out", "c2", "gnd", "mpa1o", 2, 1.0, "out", "a1", "vdd"),
    ("mnb1", 1, 1.0, "b1", "b1", "gnd", "mp1", 8, 0.5, "b1", "inp", "tp"),
    ("mnb1o", 1, 1.0, "out", "b1", "gnd", "mpd2o", 2, 1.0, "out", "d2", "vdd"),
    ("mnb2", 1, 1.0, "b2", "b2", "gnd", "mp2", 8, 0.5, "b2", "inn", "tp"),
    ("mnb2o", 1, 1.0, "d2", "b2", "gnd", "mpd2", 2, 1.0, "d2", "d2", "vdd"),
]
# Step-2 ninth run: dummy mirror gain b=3 on the four output devices only.
DB_OUT_W = {"mpa1o": 6.0, "mnc2o": 3.0, "mnb1o": 3.0, "mpd2o": 6.0}


def cols_scaled(scale):
    """Copy COLS, replacing widths named in scale. l and ng stay put."""
    if not scale:
        return list(COLS)
    out = []
    for spec in COLS:
        spec = list(spec)
        if spec[0] in scale:
            spec[1] = scale[spec[0]]
        if spec[6] in scale:
            spec[7] = scale[spec[6]]
        out.append(tuple(spec))
    return out


SIGS = ["tn", "tp", "a1", "a2", "b1", "b2", "c2", "d2",
        "ibn", "ibp", "inp", "inn", "out"]

# ng=1 devices are ~2 um wide. East gate sits near ox+4, so the
# PMOS drain riser is at ox+8 and the next column's west riser at
# ox+12 (pitch 18). Was pitch 34.
X0 = 14.0
PITCH = 18.0
Y_N = 16.0
Y_P = Y_N + 14.0         # clear of the W=4 NMOS (~5 um tall)
X_EDGE = 6.0             # M3 port via, inside the cell


def check_space(route, gap=0.25, what="M2"):
    items = []
    for net, rects in route.nets.items():
        items.extend((net, r) for r in rects)
    for net, rects in route.blocks.items():
        items.extend((net, r) for r in rects)
    bad = []
    for i, (n1, r1) in enumerate(items):
        for n2, r2 in items[i + 1:]:
            if n1 == n2:
                continue
            g = metal_gap(r1, r2)
            if g < gap:
                bad.append(f"  {n1} vs {n2} gap={g:.3f} {r1} {r2}")
                if len(bad) >= 10:
                    break
        if len(bad) >= 10:
            break
    if bad:
        raise RuntimeError(what + " spacing\n" + "\n".join(bad))


def mim_side_ff(c_ff: float) -> float:
    return math.sqrt(c_ff / MIM_FF)


def _wl_um(text) -> float:
    s = str(text).strip().lower().replace("u", "")
    return float(s)


def _mim_draw(ly, cid, trans):
    """Drawn MIM (layer 36) width and length in microns. LVS measures this."""
    mim = ly.layer(36, 0)
    best = None
    for s in ly.cell(cid).shapes(mim).each():
        if not s.is_box():
            continue
        b = s.bbox().transformed(trans).to_dtype(ly.dbu)
        area = b.width() * b.height()
        if best is None or area > best[0]:
            best = (area, b.width(), b.height())
    if best is None:
        raise RuntimeError("cmim has no MIM draw")
    return best[1], best[2]


class B(LeafBase):
    """Transistor OTA. Subclasses set cell_name, miller, and cols."""

    cell_name = CELL
    sch_leaf = CELL
    b_out = 1
    # ("series", fF) out–inp, or ("gnd", fF) out–gnd. None = transistors only.
    miller = None
    cols = COLS

    def __init__(self):
        super().__init__()
        self.m1r = Route()
        self.rt2 = Route()
        self.rt3 = Route()
        self.tracks = {}
        self.cap_spice = ""
        self.cap_wl = None

    def add_m1(self, net, x0, y0, x1, y1):
        self.m1r.add(net, x0, y0, x1, y1)
        self.box_m1(self._c, x0, y0, x1, y1)

    def m1_h(self, net, x0, x1, y, hw=0.18):
        self.add_m1(net, min(x0, x1), y - hw, max(x0, x1), y + hw)

    def m1_v(self, net, x, y0, y1, hw=0.18):
        self.add_m1(net, x - hw, min(y0, y1), x + hw, max(y0, y1))

    def _m1_block(self, net, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self.m1r.blocks.setdefault(net, []).append(r)

    def _gate(self, c, h, side):
        uniq = {}
        for g in h["gates"]:
            uniq[round(0.5 * (g.left + g.right), 3)] = g
        gates = [uniq[k] for k in sorted(uniq)]
        if len(gates) != 1:
            raise RuntimeError(f"{h['name']} gates={len(gates)}")
        gx, gy = self._gate_off_activ(
            c, gates, h["at"], h["al"], h["ar"], side)
        gx, gy = q(gx), q(gy)
        self._via12(c, self._vs12, gx, gy)
        h["gx"], h["gy"] = gx, gy
        y0 = h["at"] + 0.08
        put = self.m1r.add if h["ngate"] in ("vdd", "gnd") else self._m1_block
        put(h["ngate"], gx - 0.34, gy - 0.34, gx + 0.34, gy + 0.34)
        put(h["ngate"], gx - 0.30, y0 + 0.05, gx + 0.30, y0 + 0.80)

    def _place(self, c, kind, name, w, l, x, y, nd, ngate, ns, side):
        cid = self.pcell(kind, {
            "w": f"{w:g}u", "l": f"{l:g}u", "ng": 1, "m": 1,
            "guardRingType": "none",
        })
        _bb, trans = self.place(c, cid, x, y)
        if kind == "nmos":
            h = self._nmos_hooks(c, self._vs12, cid, trans)
        else:
            h = self._pmos_hooks(c, self._vs12, cid, trans)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        h.update({
            "name": name, "kind": kind, "w": w, "l": l, "x": x, "y": y,
            "nd": nd, "ngate": ngate, "ns": ns,
            "cid": cid, "trans": trans,
        })
        cols = self.m1_cols(cid, trans)
        dr, sr = self._route_mos_sd(c, cols, True)
        for col in dr:
            self._m1_block(nd, col.left, col.bottom, col.right, col.top)
        sup = ns in ("vdd", "gnd")
        for col in sr:
            (self.m1r.add if sup else self._m1_block)(
                ns, col.left, col.bottom, col.right, col.top)
        e = 0.34
        self._m1_block(nd, h["dx"] - e, h["dy"] - e, h["dx"] + e, h["dy"] + e)
        if sup:
            self.m1r.add(ns, h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)
            if kind == "nmos":
                self.m1r.add(ns, h["sx"] - 0.08, h["sy"] - 0.25,
                             h["sx"] + 0.08, h["ab"] + 0.08)
            else:
                self.m1r.add(ns, h["sx"] - 0.08, h["at"] - 0.08,
                             h["sx"] + 0.08, h["sy"] + 0.25)
        else:
            self._m1_block(ns, h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)
        self._gate(c, h, side)
        self.say(
            f"  {name:6} {nd:5} {ngate:5} {ns:4} "
            f"dx={h['dx']:.2f} dy={h['dy']:.2f} "
            f"sx={h['sx']:.2f} sy={h['sy']:.2f} "
            f"gx={h['gx']:.2f} gy={h['gy']:.2f}")
        return h

    def via23(self, net, x, y, m2_net=True):
        e = 0.42
        self.box_m2(self._c, x - e, y - e, x + e, y + e)
        self.box_m3(self._c, x - e, y - e, x + e, y + e)
        self.place(self._c, self._vs23, x, y)
        self.rt3.add(net, x - e, y - e, x + e, y + e)
        if m2_net:
            self.rt2.via(net, x, y, e=e)
        else:
            self.rt2.via(net, x, y, e=e, connect=False)
        self._vias.append((q(x), q(y)))

    def rise(self, net, x, y0):
        """M2 riser up to this net's M3 track, then a Via2."""
        y1 = self.tracks[net]
        if y1 < y0 + 0.8:
            raise RuntimeError(f"{net} track {y1} <= riser {y0}")
        self.rt2.v(net, x, y0, y1, hw=0.26)
        self.via23(net, x, y1)
        self._m3x.setdefault(net, []).append(q(x))

    def build(self, ring=True):
        self.ring = ring
        c = self.ly.create_cell(self.cell_name)
        self._c = c
        self._vias = []
        self._m3x = {}
        self._vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._vs5 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        dev = {}
        for i, spec in enumerate(self.cols):
            x = q(X0 + i * PITCH)
            nn, nw, nl, nd, ng, ns, pn, pw, pl, pd, pg, ps = spec
            dev[nn] = self._place(
                c, "nmos", nn, nw, nl, x, Y_N, nd, ng, ns, "west")
            dev[pn] = self._place(
                c, "pmos", pn, pw, pl, x, Y_P, pd, pg, ps, "east")
        self._supplies(c, dev)
        self._signals(dev)
        self._finish(c, dev)
        self.m1r.check()
        check_space(self.rt2, 0.25, "M2")
        self.rt3.check()
        self.rt2.paint(self, c)
        for rects in self.rt3.nets.values():
            for x0, y0, x1, y1 in rects:
                self.box_m3(c, x0, y0, x1, y1)
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def _supplies(self, c, dev):
        gnd_s = [h for h in dev.values()
                 if h["kind"] == "nmos" and h["ns"] == "gnd"]
        vdd_s = [h for h in dev.values()
                 if h["kind"] == "pmos" and h["ns"] == "vdd"]
        y_gnd = q(min(h["sy"] for h in gnd_s) - 2.4)
        x0 = min(h["sx"] for h in gnd_s)
        x1 = max(h["sx"] for h in gnd_s)
        self.m1_h("gnd", x0, x1, y_gnd, hw=0.18)
        for h in gnd_s:
            self.m1_v("gnd", h["sx"], h["sy"], y_gnd, hw=0.16)
        self._y_gnd = y_gnd
        self._gnd_x = q(gnd_s[0]["sx"])

        # N-well over the whole PMOS row, clear of the NMOS.
        xs = [h["x"] for h in dev.values() if h["kind"] == "pmos"]
        nw_x0 = min(xs) - 1.2
        nw_x1 = max(xs) + 8.0
        nw_y0 = Y_P - 0.55
        nw_y1 = Y_P + 8.0 + 0.8
        c.shapes(self.nw).insert(pya.DBox(nw_x0, nw_y0, nw_x1, nw_y1))
        tx, ty = q(max(xs) + 5.5), q(Y_P + 3.0)
        self._nw_vin_tap(c, tx - 0.5, ty - 0.45, tx + 0.5, ty + 0.45)
        self.m1r.add("vdd", tx - 0.25, ty - 0.25, tx + 0.25, ty + 0.25)
        self._tap = (tx, ty)
        self.say(f"  gnd bar y={y_gnd:.2f} tap=({tx:.2f},{ty:.2f})")

    def _signals(self, dev):
        tops = [h["sy"] for h in dev.values() if h["kind"] == "pmos"]
        y0 = q(max(tops) + 3.4)
        for i, name in enumerate(SIGS):
            self.tracks[name] = q(y0 + i * 1.75)
        self._y_rail = q(self.tracks[SIGS[-1]] + 3.2)
        self.say(f"  tracks {self.tracks['tn']:.2f}..{self.tracks['out']:.2f} "
                 f"rail={self._y_rail:.2f}")

        pairs = []
        for spec in self.cols:
            pairs.append((dev[spec[0]], dev[spec[6]]))
        for n, p in pairs:
            self._column(n, p)
        for h in dev.values():
            self._source(h)

        for name in SIGS:
            xs = self._m3x.get(name, [])
            if name in PORT_SIG:
                xs = xs + [X_EDGE]
                self.via23(name, X_EDGE, self.tracks[name], m2_net=False)
            if len(xs) < 2:
                if name in PORT_SIG:
                    raise RuntimeError(f"{name} M3 vias {xs}")
                continue
            self.rt3.h(name, min(xs), max(xs), self.tracks[name], hw=0.32)

    def _column(self, n, p):
        ox = n["x"]
        if n["nd"] == p["nd"]:
            net = n["nd"]
            # Strap and via pad the same width (0.52). A 0.34 via on a
            # 0.48 strap leaves a 0.10 tab; M2.b notches anything under 0.21.
            self.rt2.v(net, n["dx"], n["dy"], p["dy"], hw=0.26)
            self.rt2.via(net, n["dx"], n["dy"], e=0.26)
            self.rt2.via(net, p["dx"], p["dy"], e=0.26)
            yj = q(0.5 * (n["dy"] + p["dy"]))
            # Rise west of the drain via. Via pad reaches dx-0.26; the
            # riser (hw 0.26) must stay >= 0.21 clear of that edge.
            # dx-1.15 puts the riser right edge at dx-0.89 (gap 0.63).
            rx = q(n["dx"] - 1.15)
            self.rt2.h(net, rx, n["dx"], yj, hw=0.26)
            self.rise(net, rx, yj)
            self._diode_n(n)
            self._diode_p(p, yj)
        else:
            # West of the gate contact, below the gate via, so the jog
            # does not run through the gate riser or the PMOS drain strap.
            yjn = q(n["gy"] - 1.35)
            sp_n = q(ox - 6.0)
            self.rt2.v(n["nd"], n["dx"], yjn, n["dy"], hw=0.20)
            self.rt2.via(n["nd"], n["dx"], n["dy"])
            self.rt2.h(n["nd"], sp_n, n["dx"], yjn, hw=0.20)
            self.rise(n["nd"], sp_n, yjn)
            sp_p = q(ox + 8.0)
            yjp = q(p["dy"] - 2.0)
            self.rt2.v(p["nd"], p["dx"], yjp, p["dy"], hw=0.24)
            self.rt2.via(p["nd"], p["dx"], p["dy"])
            self.rt2.h(p["nd"], p["dx"], sp_p, yjp, hw=0.22)
            self.rise(p["nd"], sp_p, yjp)
            self._diode_n(n)
            self._diode_p(p, yjp)
        if n["ngate"] != n["nd"]:
            self.rt2.via(n["ngate"], n["gx"], n["gy"])
            self.rise(n["ngate"], n["gx"], n["gy"])
        if p["ngate"] != p["nd"]:
            self.rt2.via(p["ngate"], p["gx"], p["gy"])
            self.rise(p["ngate"], p["gx"], p["gy"])

    def _diode_n(self, h):
        if h["ngate"] != h["nd"]:
            return
        net = h["nd"]
        self.rt2.via(net, h["gx"], h["gy"])
        self.rt2.h(net, h["gx"], h["dx"], h["gy"], hw=0.12)
        self.rt2.v(net, h["dx"], h["gy"], h["dy"], hw=0.16)

    def _diode_p(self, h, y_join):
        if h["ngate"] != h["nd"]:
            return
        net = h["nd"]
        self.rt2.via(net, h["gx"], h["gy"])
        self.rt2.v(net, h["gx"], h["gy"], y_join, hw=0.24)
        self.rt2.h(net, h["gx"], h["dx"], y_join, hw=0.24)

    def _source(self, h):
        net = h["ns"]
        if net in ("vdd", "gnd"):
            self.rt2.via(net, h["sx"], h["sy"], connect=False)
            return
        self.rt2.via(net, h["sx"], h["sy"])
        if h["kind"] == "nmos":
            sp = q(h["x"] - 6.0)
            self.rt2.h(net, h["sx"], sp, h["sy"], hw=0.20)
            self.rise(net, sp, h["sy"])
        else:
            self.rise(net, h["sx"], h["sy"])

    def _miller_cap(self, c, core_l, core_b, core_r, core_t):
        """East cmim. Series: M5=inp, TM1=out. To-gnd: M5=gnd, TM1=out.

        Bottom plate leaves through the M1–M5 stack (its M2 is the net;
        no second Via12 on that stack). Top plate drops to M2 east of M5,
        clear by >= 3 µm, then up to that net's M3 track.
        """
        if not self.miller:
            return core_l, core_b, core_r, core_t
        kind, c_ff = self.miller
        side = mim_side_ff(c_ff)
        # w&l callback clamps C to 8 pF. Force w/l when the target is over that.
        calc = "C" if c_ff > 8000.0 else "w&l"
        c_txt = f"{c_ff / 1000.0:.0f}p" if c_ff >= 1000.0 else f"{c_ff:.0f}f"
        cid = self.pcell("cmim", {
            "w": f"{side:.3f}u", "l": f"{side:.3f}u",
            "C": c_txt, "Calculate": calc,
            "guardRingType": "none",
        })
        pd = self.ly.cell(cid).pcell_parameters_by_name()
        # Spice w/l must match the extracted MIM draw (layer 36), which is
        # what KLayout measures. The w&l callback can leave the parameter
        # at the requested side while the drawn plate is 0.065 µm smaller
        # (5 pF: param 57.735, draw 57.67).
        w_um = _wl_um(pd["w"])
        l_um = _wl_um(pd["l"])
        self.cap_wl = (w_um, l_um)
        if kind == "series":
            bot, top = "inp", "out"
            spice_name = "Cccm"
        elif kind == "gnd":
            bot, top = "gnd", "out"
            spice_name = "Ccdm"
        else:
            raise RuntimeError(f"miller kind {kind}")
        self.cap_spice = (
            f"{spice_name} {top} {bot} cap_cmim "
            f"w={w_um:.3f}u l={l_um:.3f}u m=1\n"
        )
        self.say(
            f"  miller {spice_name} {top}-{bot} {c_ff / 1000.0:.0f} pF "
            f"side={side:.3f} draw={w_um:.3f}x{l_um:.3f} calc={calc}")

        # M5 of the pcell starts 0.6 µm left/below the cell origin [probe].
        origin_x = q(core_r + 8.0 + 0.6)
        origin_y = q(core_b + 10.0 + 0.6)
        _bb, trans = self.place(c, cid, origin_x, origin_y)
        dw, dl = _mim_draw(self.ly, cid, trans)
        # Two decimals, matching the extracted `57.67u` / `81.65u` text.
        self.cap_wl = (dw, dl)
        self.cap_spice = (
            f"{spice_name} {top} {bot} cap_cmim "
            f"w={dw:.2f}u l={dl:.2f}u m=1\n"
        )
        self.say(
            f"  miller {spice_name} {top}-{bot} {c_ff / 1000.0:.0f} pF "
            f"request={side:.3f} param={w_um:.3f} draw={dw:.3f}x{dl:.3f}")
        m5, tm = self._cmim_plates(cid, trans)
        if m5.left < core_r + 4.0:
            raise RuntimeError(
                f"cmim M5 left {m5.left:.2f} too close to core {core_r:.2f}")

        # Bottom plate: M1–M5 stack south of M5. Stack M2 is `bot`.
        mx = 0.5 * (m5.left + m5.right)
        y_vs = m5.bottom - 1.5
        bb_vs, _ = self.place(c, self._vs5, mx, y_vs)
        self.box_m5(
            c, min(bb_vs.left, m5.left),
            min(bb_vs.bottom, m5.bottom) - 0.2,
            max(bb_vs.right, m5.right), m5.bottom + 0.3)
        self.box_m1(
            c, bb_vs.left - 0.15, bb_vs.bottom - 0.30,
            bb_vs.right + 0.15, bb_vs.top + 0.15)
        if bot == "gnd":
            # Strap on the existing gnd bar. No Via12: the stack already
            # ties M5 to M1, and M1 is the leaf gnd net.
            self.m1_v("gnd", mx, y_vs, self._y_gnd, hw=0.40)
            self.m1_h("gnd", self._gnd_x1, mx, self._y_gnd, hw=0.22)
            self.m1r.add(
                "gnd", bb_vs.left - 0.15, bb_vs.bottom - 0.30,
                bb_vs.right + 0.15, bb_vs.top + 0.15)
        else:
            self._m1_block(
                bot, bb_vs.left - 0.20, bb_vs.bottom - 0.40,
                bb_vs.right + 0.20, bb_vs.top + 0.20)
            # Overlap the stack's M2 and rise to the M3 track.
            self.rt2.v(bot, mx, y_vs, self.tracks[bot], hw=0.26)
            self.rt2.via(bot, mx, y_vs, e=0.70)
            self.via23(bot, mx, self.tracks[bot])
            xs = self._m3x.get(bot, [])
            if not xs:
                raise RuntimeError(f"{bot} has no M3 track")
            self.rt3.h(bot, min(xs), mx, self.tracks[bot], hw=0.32)
            self._m3x[bot].append(q(mx))

        # Top plate: TM1 east of M5, then M2 up to the track.
        drop_x = q(m5.right + 4.0)
        drop_y = q(min(self.tracks[top], tm.top - 2.0))
        if drop_y < m5.bottom - 1.0:
            drop_y = q(0.5 * (m5.bottom + m5.top))
        cx = 0.5 * (tm.left + tm.right)
        cy = 0.5 * (tm.bottom + tm.top)
        # Land the drop on the track Y when that Y is clear of M5;
        # otherwise park it beside the plate and jog on M2.
        y_m2 = self.tracks[top]
        self._tm1_drop_outside_m5(
            c, self._vs12, m5, (cx, cy), (drop_x, drop_y), y_m2)
        self._m1_block(top, drop_x - 0.50, y_m2 - 0.50, drop_x + 0.50, y_m2 + 0.50)
        self.rt2.via(top, drop_x, y_m2, e=0.45)
        self.via23(top, drop_x, self.tracks[top])
        xs = self._m3x.get(top, [])
        if not xs:
            raise RuntimeError(f"{top} has no M3 track")
        self.rt3.h(top, min(xs), drop_x, self.tracks[top], hw=0.32)
        self._m3x[top].append(q(drop_x))

        core_r = q(max(core_r, drop_x + 2.0, m5.right + 1.0))
        core_b = q(min(core_b, bb_vs.bottom - 1.0, m5.bottom - 1.0))
        core_t = q(max(core_t, m5.top + 1.0, tm.top + 1.0, y_m2 + 1.0))
        self.say(
            f"  miller box m5=({m5.left:.2f},{m5.bottom:.2f})-"
            f"({m5.right:.2f},{m5.top:.2f}) drop=({drop_x:.2f},{drop_y:.2f})")
        return core_l, core_b, core_r, core_t

    def _finish(self, c, dev):
        # vdd rail above the M3 tracks. PMOS source M1 rises to it.
        tx, ty = self._tap
        self.m1_v("vdd", tx, ty, self._y_rail, hw=0.18)
        xs = []
        for h in dev.values():
            if h["kind"] == "pmos" and h["ns"] == "vdd":
                self.m1_v("vdd", h["sx"], h["sy"], self._y_rail, hw=0.16)
                xs.append(h["sx"])
        xs.append(tx)
        self._gnd_x1 = q(max(
            h["sx"] for h in dev.values()
            if h["kind"] == "nmos" and h["ns"] == "gnd"))
        self.m1_h("vdd", min(xs), max(xs), self._y_rail, hw=0.22)
        x_vdd = q(0.5 * (min(xs) + max(xs)))

        core_l = q(min(X_EDGE - 2.0, X0 - 6.0))
        core_r = q(X0 + (len(self.cols) - 1) * PITCH + 8.0)
        core_b = q(self._y_gnd - 2.0)
        core_t = q(self._y_rail + 2.0)
        core_l, core_b, core_r, core_t = self._miller_cap(
            c, core_l, core_b, core_r, core_t)
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=self.ring)
        ox0, oy0, ox1, oy1 = fr["ox0"], fr["oy0"], fr["ox1"], fr["oy1"]
        ix0, iy0, ix1, iy1 = fr["ix0"], fr["iy0"], fr["ix1"], fr["iy1"]
        pin_w, pin_n, pin_s = fr["pin_w"], fr["pin_n"], fr["pin_s"]
        for rect in fr["gnd_rects"]:
            self.m1r.add("gnd", *rect)
        self.m1_v("gnd", self._gnd_x, oy0 + 0.35, self._y_gnd + 0.3, hw=0.16)
        for name in PORT_SIG:
            y = self.tracks[name]
            self.rt2.blocks.setdefault(name, []).append(
                (q(pin_w - 0.36), q(y - 0.30), q(X_EDGE + 0.5), q(y + 0.30)))
            self.box_m2(c, pin_w - 0.36, y - 0.30, X_EDGE, y + 0.30)
            self.pin_m2(c, pin_w, y, name)
            self.faces[name] = (pin_w, y)

        self._via12(c, self._vs12, x_vdd, self._y_rail)
        self.m1r.add("vdd", x_vdd - 0.34, self._y_rail - 0.34,
                     x_vdd + 0.34, self._y_rail + 0.34)
        self.rt2.v("vdd", x_vdd, self._y_rail, pin_n, hw=0.30)
        self.rt2.via("vdd", x_vdd, self._y_rail)
        self.pin_m2(c, x_vdd, pin_n, "vdd")
        self.faces["vdd"] = (x_vdd, pin_n)

        gnd_via_y = q(oy0 - 0.75) if self.ring else pin_s
        self._via12(c, self._vs12, self._gnd_x, gnd_via_y)
        self.m1_v("gnd", self._gnd_x, pin_s, iy0 - 0.05, hw=0.22)
        self.m1r.add("gnd", self._gnd_x - 0.34, gnd_via_y - 0.34,
                     self._gnd_x + 0.34, gnd_via_y + 0.34)
        self.rt2.v("gnd", self._gnd_x, gnd_via_y, pin_s, hw=0.30)
        self.rt2.via("gnd", self._gnd_x, gnd_via_y)
        self.pin_m2(c, self._gnd_x, pin_s, "gnd")
        self.faces["gnd"] = (self._gnd_x, pin_s)
        self.say(f"faces={self.faces}")
        self.say(f"ring outer=({ox0:.2f},{oy0:.2f})-({ox1:.2f},{oy1:.2f})")


class Bra(B):
    """Replica OTA: 5 pF Miller from out to inp."""

    cell_name = "pll_rr_ota_ra"
    miller = ("series", CCM_FF)


class Bdb(B):
    """Dummy OTA: b=3 output mirrors, 10 pF from out to gnd.

    Layout matched step-2 b=3 (mpa1o/mpd2o w=6, mnc2o/mnb1o w=3).
    """

    cell_name = "pll_rr_ota_db"
    sch_leaf = "pll_rr_ota_db"
    b_out = 3
    miller = ("gnd", CDM_FF)
    cols = cols_scaled(DB_OUT_W)


def _sch_path(b):
    return os.path.abspath(os.path.join(
        HERE, "..", "..", "sch", "netlists", f"{b.sch_leaf}.spice"))


def _write_spice(b):
    name = b.cell_name
    sch = _sch_path(b)
    body = open(sch).read()
    if ".ends" not in body:
        raise RuntimeError(f"no .ends in {sch}")
    if f".subckt {name} " not in body:
        body = body.replace(
            f".subckt {CELL} ", f".subckt {name} ", 1)
    if b.cap_spice:
        body = body.replace(".ends", b.cap_spice + ".ends", 1)
    path = os.path.join(OUT, f"{name}.spice")
    open(path, "w").write(body)
    return path


def build_one(cls, prove):
    b = cls()
    cid = b.build()
    _write_spice(b)
    gds, area, bb = b.write_cell(b.cell_name, cid)
    open(os.path.join(OUT, f"summary_build_{b.cell_name}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n"
        f"cap={b.cap_spice.strip()}\n"
        f"b_out={b.b_out}\n"
        f"layout_matched_step2_b={b.b_out}\n")
    open(os.path.join(HERE, f"build_log_{b.cell_name}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    if not prove:
        print("SKIP_PROVE", b.cell_name, flush=True)
        return 0
    return subprocess.call(
        [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
         "--cell", b.cell_name, "--expect-ng", EXPECT_NG])


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "plain"
    prove = not os.environ.get("SKIP_PROVE")
    table = {"plain": B, "ra": Bra, "db": Bdb}
    if which == "all":
        rc = 0
        for key in ("plain", "ra", "db"):
            rc = build_one(table[key], prove) or rc
        return rc
    if which not in table:
        raise SystemExit(f"usage: build_pll_rr_ota.py [plain|ra|db|all]")
    return build_one(table[which], prove)


if __name__ == "__main__":
    raise SystemExit(main())
