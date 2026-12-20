#!/usr/bin/env python3
"""P3.8d — LNA leaf split: bias / core / attenuator + M2/M3 join [GDS].

Each leaf: M2 face pins, own p+ ring, compacted toward ≤0.18 mm² joined.
Parent uses M2/M3 only (no signal M1).

Run inside container:
  python3 -u build_rx_lna_leaves.py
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

W_IN, W_CAS, NG = 150.0, 150.0, 30
W_REF, NG_REF = 7.5, 1
W_SW, NG_SW = 80.0, 16
L_MOS = 0.13
RLOAD, RBIAS = 280.0, 5000.0
# P3.9h PMOS load. Replica is 112u / 1100u, about 1/10.
# A scaled cascode stack sinks the replica. There is no rrep.
# The pcell rejects a finger wider than 10 um and a device wider than
# 1000 um, and then draws the 0.15 um minimum. The 1100u load is two
# 550u / 55 devices. The 112u replica uses 14 fingers of 8 um.
W_LOAD, NG_LOAD, L_LOAD = 1100.0, 110, 0.5
W_LOAD_HALF, NG_LOAD_HALF = 550.0, 55
W_REP, NG_REP = 112.0, 11
NG_REP_DRAW = 14
W_STK, NG_STK = 14.5, 2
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


class _RouteLeaf(LeafBase):
    """Shared M2-V / M3-H routing helpers (unique X/Y per net)."""

    def _init_route(self):
        self._net_track = {}
        self._vert_x = {}
        self._reserved_x = []
        self._track_base = 20.0
        self.m3 = self.ly.layer(30, 0)
        if not hasattr(self, "tm1") or self.tm1 is None:
            self.tm1 = self.ly.layer(126, 0)
        if not hasattr(self, "m5") or self.m5 is None:
            self.m5 = self.ly.layer(67, 0)

    def box_m3(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m3).insert(pya.DBox(x0, y0, x1, y1))

    def box_m4(self, cell, x0, y0, x1, y1):
        cell.shapes(self.m4).insert(pya.DBox(x0, y0, x1, y1))

    def _via2_array(self, c, x, y, cols=4, rows=3, pitch=0.42):
        """Via2 grid. One cut is 9 ohm [DS extract contact via2 9000]."""
        via2 = self.ly.layer(29, 0)
        # The route via origin sits about 0.21 um off the pad centre. Leaving
        # it beside the grid opens a 0.02 um gap and fails V2.b.
        doomed_i = []
        for inst in c.each_inst():
            disp = inst.dtrans.disp
            if abs(disp.x - x) < 0.40 and abs(disp.y - y) < 0.40:
                doomed_i.append(inst)
        for inst in doomed_i:
            c.erase(inst)
        doomed_s = []
        for s in c.shapes(via2).each():
            if not (s.is_box() or s.is_polygon()):
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            cx = 0.5 * (b.left + b.right)
            cy = 0.5 * (b.bottom + b.top)
            if abs(cx - x) < 0.40 and abs(cy - y) < 0.40:
                doomed_s.append(s)
        for s in doomed_s:
            c.shapes(via2).erase(s)
        x0 = q(x - 0.5 * (cols - 1) * pitch)
        y0 = q(y - 0.5 * (rows - 1) * pitch)
        for i in range(cols):
            for j in range(rows):
                vx = q(x0 + i * pitch)
                vy = q(y0 + j * pitch)
                c.shapes(via2).insert(
                    pya.DBox(vx - 0.095, vy - 0.095, vx + 0.095, vy + 0.095))
        hx = q(0.5 * (cols - 1) * pitch + 0.22)
        hy = q(0.5 * (rows - 1) * pitch + 0.22)
        self.box_m2(c, x - hx, y - hy, x + hx, y + hy)
        self.box_m3(c, x - hx, y - hy, x + hx, y + hy)

    def _via1_row(self, c, x0, x1, y, pitch=0.42):
        """Via1 row on a drain or resistor bar. One cut is 9 ohm."""
        via1 = self.ly.layer(19, 0)
        x = q(x0)
        while x <= x1 + 1e-6:
            c.shapes(via1).insert(
                pya.DBox(x - 0.095, y - 0.095, x + 0.095, y + 0.095))
            x = q(x + pitch)
        self.box_m1(c, x0 - 0.22, y - 0.22, x1 + 0.22, y + 0.22)
        self.box_m2(c, x0 - 0.22, y - 0.22, x1 + 0.22, y + 0.22)

    def _strap(self, c, layer_box, pts, w: float) -> None:
        """Manhattan strap through pts, width w [P3.8m]."""
        h = 0.5 * w
        clean = [(q(x), q(y)) for x, y in pts]
        for (x0, y0), (x1, y1) in zip(clean, clean[1:]):
            if abs(x0 - x1) < 0.05 and abs(y0 - y1) < 0.05:
                continue
            if abs(x0 - x1) >= 0.05 and abs(y0 - y1) >= 0.05:
                raise RuntimeError(f"strap not manhattan {x0,y0}->{x1,y1}")
            layer_box(
                c,
                min(x0, x1) - h, min(y0, y1) - h,
                max(x0, x1) + h, max(y0, y1) + h,
            )

    def _strap_m4(self, c, pts, w: float) -> None:
        self._strap(c, self.box_m4, pts, w)

    def _strap_tm1(self, c, pts, w: float) -> None:
        def _box(cell, x0, y0, x1, y1):
            cell.shapes(self.tm1).insert(pya.DBox(
                min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
        self._strap(c, _box, pts, w)

    def _m2(self, c, x0, y0, x1, y1, w=0.5):
        h = 0.5 * w
        self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m2(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def _m1(self, c, x0, y0, x1, y1, w=0.5):
        h = 0.5 * w
        self.box_m1(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
        self.box_m1(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)

    def _track(self, key: str) -> float:
        # 3.0 µm pitch keeps Via2 stacks ≥ V2.b (0.22 µm) [P3.8f]
        # _track_dir: -1 south (default), +1 north (core: avoid gnd ring) [P3.8g]
        if key not in self._net_track:
            d = int(getattr(self, "_track_dir", -1))
            self._net_track[key] = q(
                self._track_base + d * 3.0 * len(self._net_track))
        return self._net_track[key]

    def _forbid_vert_x_range(self, x0: float, x1: float) -> None:
        """Block vertical M2/Via2 columns inside [x0, x1] (tile footprint) [P3.8j]."""
        if not hasattr(self, "_forbidden_x_ranges"):
            self._forbidden_x_ranges = []
        lo, hi = (float(x0), float(x1)) if x0 <= x1 else (float(x1), float(x0))
        self._forbidden_x_ranges.append((lo, hi))

    def _in_forbidden_x(self, x: float) -> bool:
        for lo, hi in getattr(self, "_forbidden_x_ranges", []):
            if lo - 0.05 <= float(x) <= hi + 0.05:
                return True
        return False

    def _alloc_vert_x(self, net_key: str, x_hint: float) -> float:
        """Vertical M2/Via2 column; ≥2 µm from other nets + same-net snap.

        Same-net hints previously ignored each other and placed Via2 0.25 µm
        apart → V2.b. Snap nearby same-net hints to one column. Separation
        is vs other nets only — vs-all offset the drain column off the rload
        terminal and let a long vertical short both ends [P3.8g].
        Forbidden ranges (tile interiors) push columns to corridors [P3.8j].
        """
        key = (net_key, round(float(x_hint), 1))
        if key in self._vert_x:
            return self._vert_x[key]
        pitch = float(getattr(self, "_vert_pitch", 2.0))
        same = [v for k, v in self._vert_x.items() if k[0] == net_key]
        for v in same:
            if abs(float(x_hint) - v) < pitch and not self._in_forbidden_x(v):
                self._vert_x[key] = v
                return v
        others = [v for k, v in self._vert_x.items() if k[0] != net_key]
        reserved = list(getattr(self, "_reserved_x", []))
        deltas = [0.0]
        for step in range(1, 40):
            deltas.extend((pitch * step, -pitch * step))
        for d in deltas:
            cand = q(x_hint + d)
            if self._in_forbidden_x(cand):
                continue
            # Own escape/hint may be in _reserved_x; still allow it [P3.8j]
            on_hint = abs(cand - float(x_hint)) < 0.1
            if all(abs(cand - u) >= pitch for u in others) and \
                    (on_hint or all(abs(cand - u) >= pitch for u in reserved)):
                self._vert_x[key] = cand
                return cand
        # Prefer just outside the first forbidden range west edge
        forbids = list(getattr(self, "_forbidden_x_ranges", []))
        if forbids:
            cand = q(forbids[0][0] - pitch)
            if not self._in_forbidden_x(cand):
                self._vert_x[key] = cand
                return cand
        base = max(others + reserved + [float(x_hint)], default=float(x_hint))
        cand = q(base + pitch)
        self._vert_x[key] = cand
        return cand

    def _reserve_x(self, *xs: float) -> None:
        """Keep via columns clear of other nets' vertical M2 [P3.8f]."""
        if not hasattr(self, "_reserved_x"):
            self._reserved_x = []
        for x in xs:
            self._reserved_x.append(q(x))

    def _route(self, c, vs23, x0, y0, x1, y1, net_key: str, w: float = 0.5,
               ty: float | None = None, w_m2: float | None = None,
               pad_m2: bool = True):
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        if abs(x0 - x1) < 0.05 and abs(y0 - y1) < 0.05:
            return
        # West pin columns are 3 um apart. A 3 um M2 vertical shorts the
        # neighbour pin, so RF feeds widen M3 only [P3.8m].
        h = 0.5 * w
        h2 = 0.5 * (w if w_m2 is None else w_m2)
        # A 2.4 um drain riser that extends below the hook lands on the
        # vcas gate strap. The via pad already covers the endpoint.
        ext = h2 if pad_m2 else 0.0
        if abs(x0 - x1) < 0.05:
            self.box_m2(c, x0 - h2, min(y0, y1) - ext, x0 + h2, max(y0, y1) + ext)
            return
        if abs(y0 - y1) < 0.05:
            # M2 horizontal across a corridor shorts other nets' M2 verticals
            # (vr hub M2 crossed rf_in/vcas columns) — use M3 + Via2 [P3.8k]
            for x in (x0, x1):
                self.box_m2(c, x - max(h2, 0.40), y0 - max(h2, 0.40),
                            x + max(h2, 0.40), y0 + max(h2, 0.40))
                self.place(c, vs23, x, y0)
            self.box_m3(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
            return
        if ty is None:
            ty = self._track(net_key)
        else:
            ty = q(ty)
        xs = []
        for x, y in ((x0, y0), (x1, y1)):
            xv = self._alloc_vert_x(net_key, x)
            if abs(xv - x) >= 0.05:
                self.box_m2(c, min(x, xv) - h2, y - h2, max(x, xv) + h2, y + h2)
            self.box_m2(c, xv - h2, min(y, ty) - ext, xv + h2, max(y, ty) + ext)
            self.place(c, vs23, xv, ty)
            xs.append(xv)
        self.box_m3(c, min(xs) - h, ty - h, max(xs) + h, ty + h)

    def _r_terms(self, cid, t):
        boxes = []
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                boxes.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
        if len(boxes) < 2:
            raise RuntimeError("resistor terminals")
        boxes.sort(key=lambda b: b.bottom)
        return boxes[0], boxes[-1]

    @staticmethod
    def _m1_col_box(col, y0, y1, min_w=0.20):
        """M1 stub with enforced min width (M1.b) [P3.8e]."""
        cx = 0.5 * (col.left + col.right)
        half = max(0.5 * min_w, 0.5 * (col.right - col.left))
        return cx - half, y0, cx + half, y1

    def _nmos_hooks(self, c, vs12, cid, t):
        """Like LeafBase but S/D M1 stubs meet M1.b (≥0.20 µm) [P3.8e]."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sstub = ab - 1.20
        for col in sr:
            x0, y0, x1, y1 = self._m1_col_box(col, y_sstub, col.bottom + 0.05)
            self.box_m1(c, x0, y0, x1, y1)
        x0, _, x1, _ = self._m1_col_box(sr[0], 0, 0)
        x0b, _, x1b, _ = self._m1_col_box(sr[-1], 0, 0)
        s_lo, s_hi = min(x0, x0b), max(x1, x1b)
        self.box_m1(c, s_lo, y_sstub, s_hi, y_sstub + 0.40)
        sx = 0.5 * (s_lo + s_hi)
        sy = y_sstub + 0.20
        self._via12(c, vs12, sx, sy)
        # Bridge via pad to outer finger stubs (0.07 µm neck → M1.b) [P3.8e]
        self.box_m1(c, s_lo - 0.05, sy - 0.35, s_hi + 0.05, sy + 0.35)
        y_dstub = at + 1.20
        for col in dr:
            x0, y0, x1, y1 = self._m1_col_box(col, col.top - 0.05, y_dstub + 0.40)
            self.box_m1(c, x0, y0, x1, y1)
        x0, _, x1, _ = self._m1_col_box(dr[0], 0, 0)
        x0b, _, x1b, _ = self._m1_col_box(dr[-1], 0, 0)
        d_lo, d_hi = min(x0, x0b), max(x1, x1b)
        self.box_m1(c, d_lo, y_dstub, d_hi, y_dstub + 0.40)
        dx = 0.5 * (d_lo + d_hi)
        dy = y_dstub + 0.20
        self._via12(c, vs12, dx, dy)
        self.box_m1(c, d_lo - 0.05, dy - 0.35, d_hi + 0.05, dy + 0.35)
        return {
            "sx": sx, "sy": sy,
            "dx": dx, "dy": dy,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": self.poly_gates(cid, t),
        }

    def _pmos_hooks(self, c, vs12, cid, t):
        """PMOS hooks with M1.b-safe stubs + via bridge [P3.8e]."""
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sstub = at + 1.20
        for col in sr:
            x0, y0, x1, y1 = self._m1_col_box(col, col.top - 0.05, y_sstub + 0.40)
            self.box_m1(c, x0, y0, x1, y1)
        x0, _, x1, _ = self._m1_col_box(sr[0], 0, 0)
        x0b, _, x1b, _ = self._m1_col_box(sr[-1], 0, 0)
        s_lo, s_hi = min(x0, x0b), max(x1, x1b)
        self.box_m1(c, s_lo, y_sstub, s_hi, y_sstub + 0.40)
        sx = 0.5 * (s_lo + s_hi)
        sy = y_sstub + 0.20
        self._via12(c, vs12, sx, sy)
        self.box_m1(c, s_lo - 0.05, sy - 0.35, s_hi + 0.05, sy + 0.35)
        y_dstub = ab - 1.20
        for col in dr:
            x0, y0, x1, y1 = self._m1_col_box(col, y_dstub, col.bottom + 0.05)
            self.box_m1(c, x0, y0, x1, y1)
        x0, _, x1, _ = self._m1_col_box(dr[0], 0, 0)
        x0b, _, x1b, _ = self._m1_col_box(dr[-1], 0, 0)
        d_lo, d_hi = min(x0, x0b), max(x1, x1b)
        self.box_m1(c, d_lo, y_dstub, d_hi, y_dstub + 0.40)
        dx = 0.5 * (d_lo + d_hi)
        dy = y_dstub + 0.20
        self._via12(c, vs12, dx, dy)
        self.box_m1(c, d_lo - 0.05, dy - 0.35, d_hi + 0.05, dy + 0.35)
        return {
            "sx": sx, "sy": sy,
            "dx": dx, "dy": dy,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": self.poly_gates(cid, t),
        }

    def _write(self, cell_name: str, c, area_note: str = "") -> tuple[str, float]:
        gds = os.path.join(OUT, f"{cell_name}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = c.bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        pins_path = os.path.join(OUT, f"{cell_name}_pins.txt")
        with open(pins_path, "w") as fh:
            for name, (x, y) in sorted(self.faces.items()):
                fh.write(f"{name} {x:.3f} {y:.3f}\n")
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2 {area_note}")
        return gds, area

    @staticmethod
    def _load_pins(cell_name: str) -> dict[str, tuple[float, float]]:
        out = {}
        with open(os.path.join(OUT, f"{cell_name}_pins.txt")) as fh:
            for line in fh:
                name, xs, ys = line.split()
                out[name] = (float(xs), float(ys))
        return out


class BiasLeaf(_RouteLeaf):
    """Replica bias: mref + rbias(vbias→gate) + rtie. Ports match SCH."""

    PORTS = ["iref", "vbias", "gate", "gnd"]

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell("rx_lna_bias")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        mref = self.pcell("nmos", {
            "w": f"{W_REF:g}u", "l": f"{L_MOS:g}u", "ng": NG_REF, "m": 1, **nog})
        # w=2.6u l=10u → R≈5 kΩ with ≥10 µm terminal gap (l≈1.9u vias short) [LVS]
        rbias = self.pcell("rhigh", {
            "R": f"{RBIAS:g}", "w": "2.6u", "l": "10.0u",
            "b": 0, "Calculate": "R", **nog})
        # l=5u w=20u → R≈65 Ω with terminal separation (l=0.5u shorted vias) [LVS]
        rtie = self.pcell("rppd", {
            "R": "65", "w": "20.0u", "l": "5.0u", "b": 0, "Calculate": "R", **nog})

        # Spread devices: mref, rbias east (vertical), rtie west
        bb_m, t_m = self.place(c, mref, 40.0, 30.0)
        bb_rb, t_rb = self.place(c, rbias, bb_m.right + 20.0, 30.0)
        bb_tie, t_tie = self.place(c, rtie, bb_m.left - 30.0, 30.0)
        h = self._nmos_hooks(c, vs12, mref, t_m)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        gx, gy = self._gate_off_activ(
            c, h["gates"], h["at"], h["al"], h["ar"], "west")
        self._via12(c, vs12, gx, gy)
        gx, gy = q(gx), q(gy)

        rb_b, rb_t = self._r_terms(rbias, t_rb)
        tie_b, tie_t = self._r_terms(rtie, t_tie)

        def rc(bb):
            return q(0.5 * (bb.left + bb.right)), q(0.5 * (bb.bottom + bb.top))

        y_g = q(min(bb_m.bottom, bb_rb.bottom, bb_tie.bottom) - 6.0)
        xb, yb = rc(rb_b)
        xt, yt = rc(rb_t)
        xib, yib = rc(tie_b)
        xit, yit = rc(tie_t)

        def m2_hv(x0, y0, x1, y1):
            """Thin L-route on M2 (never a filled bbox — that shorts R ends)."""
            self.box_m2(c, x0 - 0.2, min(y0, y1) - 0.2, x0 + 0.2, max(y0, y1) + 0.2)
            self.box_m2(c, min(x0, x1) - 0.2, y1 - 0.2, max(x0, x1) + 0.2, y1 + 0.2)

        # diode drain+gate = vbias
        self._via12(c, vs12, h["dx"], h["dy"])
        m2_hv(h["dx"], h["dy"], gx, gy)
        # rbias bot → vbias: stay EAST of the device — never drop M2 through
        # the south source stub (that merged source↔drain on M2) [LVS]
        self._via12(c, vs12, xb, yb)
        x_east = q(max(h["dx"] + 4.0, min(xb, h["dx"]) + 4.0, bb_m.right + 2.0))
        m2_hv(h["dx"], h["dy"], x_east, h["dy"])
        m2_hv(x_east, h["dy"], x_east, yb)
        m2_hv(x_east, yb, xb, yb)
        # rbias top → gate: go ABOVE resistor
        self._via12(c, vs12, xt, yt)
        y_gt = q(yt + 3.0)
        m2_hv(xt, yt, xt, y_gt)
        # tie top → vbias (jog west at drain Y only; keep north of source)
        self._via12(c, vs12, xit, yit)
        x_jog = q(xit - 4.0)
        m2_hv(xit, yit, x_jog, yit)
        m2_hv(x_jog, yit, x_jog, h["dy"])
        m2_hv(x_jog, h["dy"], h["dx"], h["dy"])

        # Local p+ tap south of source stub → merge bulk/$1 into gnd [LVS]
        # Gap ≥ 2.5 µm from activ so tap M1 does not hit S/D stubs.
        tap_x, tap_y = self._nmos_ptap_strip(c, bb_m, gap=2.8, w=0.8)
        self.box_m1(c, min(h["sx"], tap_x) - 0.2, tap_y - 0.2,
                    max(h["sx"], tap_x) + 0.2, tap_y + 0.2)
        self.box_m1(c, h["sx"] - 0.2, min(h["sy"], tap_y) - 0.2,
                    h["sx"] + 0.2, max(h["sy"], tap_y) + 0.2)

        bbs = [bb_m, bb_rb, bb_tie]
        core_l = min(b.left for b in bbs) - 4.0
        core_b = min(y_g - 2.0, tap_y - 2.0, min(b.bottom for b in bbs) - 4.0)
        core_r = max(b.right for b in bbs) + 4.0
        core_t = max(b.top for b in bbs) + 6.0
        # No frame lip/ring: lip M1 shorted gnd↔vbias at face pins [LVS]
        # Own p+ ring deferred to parent join (share_neighbour_rings).
        pin_w = q(core_l - 2.0)
        pin_e = q(core_r + 2.0)
        pin_n = q(core_t + 2.0)
        pin_s = q(core_b - 2.0)
        cx = q(0.5 * (core_l + core_r))
        cy = q(0.5 * (core_b + core_t))

        # gate pin (M2 only)
        self.box_m2(c, xt - 0.25, y_gt - 0.25, xt + 0.25, pin_n + 0.25)
        self.box_m2(c, min(cx, xt) - 0.25, pin_n - 0.25,
                    max(cx, xt) + 0.25, pin_n + 0.25)
        # vbias pin (M2 only) → drain
        self.box_m2(c, pin_e - 0.25, min(cy, h["dy"]) - 0.25,
                    pin_e + 0.25, max(cy, h["dy"]) + 0.25)
        self.box_m2(c, min(pin_e, h["dx"]) - 0.25, h["dy"] - 0.25,
                    max(pin_e, h["dx"]) + 0.25, h["dy"] + 0.25)
        # iref: M1 to tie bot + via+M2 pin
        self.box_m1(c, xib - 0.2, yib - 0.2, xib + 0.2, cy + 0.2)
        self._via12(c, vs12, xib, cy)
        self.box_m2(c, pin_w - 0.25, cy - 0.25, xib + 0.25, cy + 0.25)
        # gnd: source Via12 already from hooks (south stub); M2 south to pin.
        # Path stays south of activ — clear of drain/vbias M2 to the north.
        self.box_m2(c, h["sx"] - 0.25, pin_s - 0.25, h["sx"] + 0.25, h["sy"] + 0.25)

        self.pin_m2(c, pin_w, cy, "iref")
        self.faces["iref"] = (pin_w, cy)
        self.pin_m2(c, pin_e, cy, "vbias")
        self.faces["vbias"] = (pin_e, cy)
        self.pin_m2(c, cx, pin_n, "gate")
        self.faces["gate"] = (cx, pin_n)
        self.pin_m2(c, h["sx"], pin_s, "gnd")
        self.faces["gnd"] = (h["sx"], pin_s)

        spice = self._spice_bias()
        open(os.path.join(OUT, "rx_lna_bias.spice"), "w").write(spice)
        return self._write("rx_lna_bias", c)

    def _spice_bias(self) -> str:
        # KLayout wants M/R primitives (X-subckt left schematic empty).
        # netgen path maps M→X and R→X in _for_netgen [P3.8e].
        return (
            "* rx_lna_bias replica bias leaf P3.8e\n"
            ".subckt rx_lna_bias iref vbias gate gnd\n"
            f"Mmref vbias vbias gnd gnd sg13_lv_nmos "
            f"w={W_REF:g}u l={L_MOS:g}u m=1\n"
            "Rrbias vbias gate gnd rhigh w=2.6u l=10.0u ps=0u b=0 m=1\n"
            "Rr_iref_tie iref vbias gnd rppd w=20.0u l=5.0u ps=0u b=0 m=1\n"
            ".ends\n"
        )


class AttLeaf(_RouteLeaf):
    """Attenuator tiled from R+2SW unit pattern [P3.8h]. M2-only signals."""

    PORTS = ["att_in", "rf_out", "g0", "g1", "vr_ana2", "gnd"]

    # rppd l≥10 µm (Via12 on-pad); w = 260*l/R [unit-cell prove]
    RPPD = {
        "rs6": (RS6, 3.17, 10.0),
        "rs12": (RS12, 1.0, max(10.0, rppd_l(RS12, 1.0))),
        "rs24": (RS24, 1.0, max(10.0, rppd_l(RS24, 1.0))),
    }
    # rhigh l≥10 µm
    RBL_W, RBL_L = 0.65, 10.0
    ROUT_W, ROUT_L = 0.5, max(10.0, rhigh_l(ROUT_DC))

    def _m2_strip(self, c, pts, w=0.60):
        """Axis-aligned M2 only. Diagonal spans become an L-bend (never a
        filled bbox — that shorts every net under the rectangle) [P3.8h]."""
        h = 0.5 * w
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if abs(x0 - x1) >= 0.05 and abs(y0 - y1) >= 0.05:
                self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
                self.box_m2(c, min(x0, x1) - h, y1 - h, max(x0, x1) + h, y1 + h)
            else:
                self.box_m2(c, min(x0, x1) - h, min(y0, y1) - h,
                            max(x0, x1) + h, max(y0, y1) + h)

    def _gate_via(self, c, vs12, h, side):
        gx, gy = self._gate_off_activ(
            c, h["gates"], h["at"], h["al"], h["ar"], side)
        gx2 = q(h["al"] - 6.0) if side == "west" else q(h["ar"] + 6.0)
        self.box_m1(c, min(gx, gx2) - 0.40, gy - 0.40,
                    max(gx, gx2) + 0.40, gy + 0.40)
        self._via12(c, vs12, gx2, gy)
        self.box_m2(c, gx2 - 0.50, gy - 0.50, gx2 + 0.50, gy + 0.50)
        h["gx"], h["gy"] = q(gx2), q(gy)

    def _place_sw(self, c, vs12, sw, x, y, gate_side):
        bb, t = self.place(c, sw, x, y)
        h = self._nmos_hooks(c, vs12, sw, t)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        self._gate_via(c, vs12, h, gate_side)
        for vx, vy in ((h["sx"], h["sy"]), (h["dx"], h["dy"])):
            self.box_m2(c, vx - 0.50, vy - 0.50, vx + 0.50, vy + 0.50)
        return bb, h

    def _r_onpad(self, c, vs12, cid, t):
        bot, top = self._r_terms(cid, t)

        def rc(b):
            return q(0.5 * (b.left + b.right)), q(0.5 * (b.bottom + b.top))

        xt, yt = rc(top)
        xb, yb = rc(bot)
        self._via12(c, vs12, xt, yt)
        self._via12(c, vs12, xb, yb)
        self.box_m2(c, xt - 0.50, yt - 0.50, xt + 0.50, yt + 0.50)
        self.box_m2(c, xb - 0.50, yb - 0.50, xb + 0.50, yb + 0.50)
        return (xb, yb), (xt, yt)

    def build(self):
        self._out = OUT
        self._init_route()
        c = self.ly.create_cell("rx_lna_att")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        sw = self.pcell("nmos", {
            "w": f"{W_SW:g}u", "l": f"{L_MOS:g}u", "ng": NG_SW, "m": 1, **nog})
        invn = self.pcell("nmos", {
            "w": "0.5u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})
        invp = self.pcell("pmos", {
            "w": "1.0u", "l": f"{L_MOS:g}u", "ng": 1, "m": 1, **nog})

        def mk_rppd(key):
            ohms, w, l = self.RPPD[key]
            return self.pcell("rppd", {
                "R": f"{ohms:g}", "w": f"{w:g}u", "l": f"{l:g}u",
                "b": 0, "Calculate": "R", **nog})

        rs6, rs12, rs24 = mk_rppd("rs6"), mk_rppd("rs12"), mk_rppd("rs24")
        rbleed = self.pcell("rhigh", {
            "R": f"{RBLEED:g}", "w": f"{self.RBL_W:g}u", "l": f"{self.RBL_L:g}u",
            "b": 0, "Calculate": "R", **nog})
        rout = self.pcell("rhigh", {
            "R": f"{ROUT_DC:g}", "w": f"{self.ROUT_W:g}u",
            "l": f"{self.ROUT_L:g}u", "b": 0, "Calculate": "R", **nog})

        # Compact tile: 4 rows × (R west + SW_a + SW_b); invs east [P3.8h]
        # Aim ≈0.035–0.04 mm².
        x_r, x_a, x_b = 40.0, 100.0, 165.0
        y_rows = [50.0, 90.0, 130.0, 170.0]
        bbs = []
        # Row0: direct path (no R) sw0/sw1
        bb0a, h0a = self._place_sw(c, vs12, sw, x_a, y_rows[0], "west")
        bb0b, h0b = self._place_sw(c, vs12, sw, x_b, y_rows[0], "east")
        bbs += [bb0a, bb0b]
        # Rows 1–3: R + SW pair
        taps = []
        for yi, (rp, key) in enumerate(
            ((rs6, "rs6"), (rs12, "rs12"), (rs24, "rs24")), start=1
        ):
            bb_r, t_r = self.place(c, rp, x_r, y_rows[yi])
            bb_a, ha = self._place_sw(c, vs12, sw, x_a, y_rows[yi], "west")
            bb_b, hb = self._place_sw(c, vs12, sw, x_b, y_rows[yi], "east")
            rb, rt = self._r_onpad(c, vs12, rp, t_r)
            bbs += [bb_r, bb_a, bb_b]
            taps.append((rb, rt, ha, hb, bb_r))

        # mid joins (local M2) for each pair
        pairs = [(h0a, h0b)] + [(t[2], t[3]) for t in taps]
        for ha, hb in pairs:
            mid_y = q(0.5 * (ha["dy"] + hb["sy"]))
            self._m2_strip(c, [
                (ha["dx"], ha["dy"]), (ha["dx"], mid_y),
                (hb["sx"], mid_y), (hb["sx"], hb["sy"]),
            ])

        # ntap: R bot → SW_a source
        for rb, rt, ha, hb, _ in taps:
            x_jog = q(rb[0] - 4.0)
            w_nt = max(0.70, abs(rb[1] - ha["sy"]) + 0.10)
            self._m2_strip(c, [
                rb, (x_jog, rb[1]), (x_jog, ha["sy"]), (ha["sx"], ha["sy"]),
            ], w=w_nt)

        # att_in spine WEST of west pin / gate corridors [P3.8h bisect]
        all_ga = [h0a] + [t[2] for t in taps]
        y_gate_max = max(h["gy"] for h in all_ga + [h0b] + [t[3] for t in taps])
        att_pts = [t[1] for t in taps]
        y_att = q(max(max(p[1] for p in att_pts), y_gate_max) + 5.0)
        core_l_tmp = min(b.left for b in bbs) - 4.0
        pin_w_tmp = q(core_l_tmp - 2.0)
        spine_x = q(pin_w_tmp - 3.0)
        for px, py in att_pts:
            # west jog below terminal, then up at spine (never cross ga) [P3.8h]
            y_jog = q(py - 2.0)
            self._m2_strip(c, [
                (px, py), (px, y_jog), (spine_x, y_jog), (spine_x, y_att),
            ])
        # sw0 source → att: south then west to spine (below gates)
        self._m2_strip(c, [
            (h0a["sx"], h0a["sy"]), (spine_x, h0a["sy"]), (spine_x, y_att),
        ])
        net_att = (spine_x, y_att)

        # bleed / rout / invs packed east of SW_b [P3.8h area]
        x_aux = 210.0
        bb_rbl, t_rbl = self.place(c, rbleed, x_aux, y_rows[0])
        bb_rout, t_rout = self.place(c, rout, x_aux, y_rows[2])
        bbs += [bb_rbl, bb_rout]
        rbl_b, rbl_t = self._r_onpad(c, vs12, rbleed, t_rbl)
        rout_b, rout_t = self._r_onpad(c, vs12, rout, t_rout)
        self._m2_strip(c, [rbl_t, (rbl_t[0], y_att), (spine_x, y_att)])

        # rf_out bus east of SW_b, above all gates [P3.8h]
        y_rf = q(max(max(h["dy"] for h in ([h0b] + [t[3] for t in taps])),
                     y_gate_max) + 8.0)
        rf_x = q(x_b + 25.0)
        for hb in [h0b] + [t[3] for t in taps]:
            self._m2_strip(c, [
                (hb["dx"], hb["dy"]), (hb["dx"], y_rf), (rf_x, y_rf),
            ], w=0.60)
        self._m2_strip(c, [rout_t, (rout_t[0], y_rf), (rf_x, y_rf)])
        net_rf = (rf_x, y_rf)

        x_inv = 250.0
        bb_i0n, t_i0n = self.place(c, invn, x_inv, y_rows[0])
        bb_i0p, t_i0p = self.place(c, invp, x_inv + 35.0, y_rows[0])
        bb_i1n, t_i1n = self.place(c, invn, x_inv, y_rows[1])
        bb_i1p, t_i1p = self.place(c, invp, x_inv + 35.0, y_rows[1])
        bbs += [bb_i0n, bb_i0p, bb_i1n, bb_i1p]
        h_i0n = self._nmos_hooks(c, vs12, invn, t_i0n)
        h_i0p = self._pmos_hooks(c, vs12, invp, t_i0p)
        h_i1n = self._nmos_hooks(c, vs12, invn, t_i1n)
        h_i1p = self._pmos_hooks(c, vs12, invp, t_i1p)
        for h in (h_i0n, h_i0p, h_i1n, h_i1p):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                if k in h:
                    h[k] = q(h[k])
        for h, side in (
            (h_i0n, "west"), (h_i0p, "east"),
            (h_i1n, "west"), (h_i1p, "east"),
        ):
            self._gate_via(c, vs12, h, side)
            # Do NOT flood activ with M1 — that shorts S|D|G [P3.8h].

        # Inv local: drain tie, gate tie; nmos src→gnd via ptap later
        self._m2_strip(c, [
            (h_i0n["dx"], h_i0n["dy"]), (h_i0p["dx"], h_i0p["dy"])])
        self._m2_strip(c, [
            (h_i1n["dx"], h_i1n["dy"]), (h_i1p["dx"], h_i1p["dy"])])
        self._m2_strip(c, [
            (h_i0n["gx"], h_i0n["gy"]), (h_i0p["gx"], h_i0p["gy"])])
        self._m2_strip(c, [
            (h_i1n["gx"], h_i1n["gy"]), (h_i1p["gx"], h_i1p["gy"])])
        # vr: pmos sources
        self._m2_strip(c, [
            (h_i0p["sx"], h_i0p["sy"]), (h_i1p["sx"], h_i1p["sy"])])
        net_vr = (h_i0p["sx"], h_i0p["sy"])
        net_g0 = (h_i0n["gx"], h_i0n["gy"])
        net_g0b = (h_i0n["dx"], h_i0n["dy"])
        net_g1 = (h_i1n["gx"], h_i1n["gy"])
        net_g1b = (h_i1n["dx"], h_i1n["dy"])

        # Gate feeds to switches (unique Y buses west of inv / east of SW)
        gate_map = [
            (h0a, net_g0b, "g0b"), (h0b, net_g1b, "g1b"),
            (taps[0][2], net_g0, "g0"), (taps[0][3], net_g1b, "g1b"),
            (taps[1][2], net_g0b, "g0b"), (taps[1][3], net_g1, "g1"),
            (taps[2][2], net_g0, "g0"), (taps[2][3], net_g1, "g1"),
        ]
        # Dedicated bus Y per gate net above the tile
        ymax = max(b.top for b in bbs)
        bus_y = {
            "g0": q(ymax + 3.0), "g0b": q(ymax + 6.0),
            "g1": q(ymax + 9.0), "g1b": q(ymax + 12.0),
        }
        for hh, net, key in gate_map:
            by = bus_y[key]
            self._m2_strip(c, [
                (hh["gx"], hh["gy"]), (hh["gx"], by),
                (net[0], by), (net[0], net[1]),
            ], w=0.50)

        # gnd: one ptap under all SW rows + R bottoms of bleed/rout
        ab_min = min(
            h0a["ab"], h0b["ab"],
            *(t[2]["ab"] for t in taps), *(t[3]["ab"] for t in taps))
        tap_y = q(ab_min - 3.4)
        tap_x0 = q(x_a - 5.0)
        tap_x1 = q(x_b + 30.0)
        self.ptap_bar(c, tap_x0, tap_y - 0.4, tap_x1, tap_y + 0.4)
        tap_cx = q(0.5 * (tap_x0 + tap_x1))
        self._via12(c, vs12, tap_cx, tap_y)
        self.box_m2(c, tap_cx - 0.50, tap_y - 0.50, tap_cx + 0.50, tap_y + 0.50)
        # bleed/rout bottoms → gnd M2 (not M1 through anything)
        for bb_pt in (rbl_b, rout_b):
            self._m2_strip(c, [bb_pt, (bb_pt[0], tap_y), (tap_cx, tap_y)])
        # inv nmos sources → gnd
        for h in (h_i0n, h_i1n):
            self._m2_strip(c, [
                (h["sx"], h["sy"]), (h["sx"], tap_y), (tap_cx, tap_y)])

        # Face pins (no p+ ring — BiasLeaf / unit pattern) [P3.8h]
        core_l = min(b.left for b in bbs) - 4.0
        core_b = min(tap_y - 4.0, min(b.bottom for b in bbs) - 4.0)
        core_r = max(b.right for b in bbs) + 4.0
        core_t = max(ymax + 26.0, max(b.top for b in bbs) + 4.0)
        pin_w, pin_e = q(core_l - 2.0), q(core_r + 2.0)
        pin_n, pin_s = q(core_t + 2.0), q(core_b - 2.0)
        cy = q(0.5 * (core_b + core_t))

        # Face pins via north buses (never diagonal fill) [P3.8h]
        y_pin = {
            "att_in": q(ymax + 15.0),
            "g0": q(ymax + 18.0),
            "g1": q(ymax + 21.0),
            "rf_out": q(ymax + 15.0),
            "vr_ana2": q(ymax + 24.0),
        }

        def face_w(name, py, nx, ny):
            by = y_pin[name]
            self._m2_strip(c, [(nx, ny), (nx, by), (pin_w, by)], w=0.60)
            self.pin_m2(c, pin_w, by, name)
            self.faces[name] = (pin_w, by)

        def face_e(name, nx, ny):
            by = y_pin[name]
            self._m2_strip(c, [(nx, ny), (nx, by), (pin_e, by)], w=0.60)
            self.pin_m2(c, pin_e, by, name)
            self.faces[name] = (pin_e, by)

        face_w("att_in", cy - 20.0, net_att[0], net_att[1])
        face_w("g0", cy, net_g0[0], net_g0[1])
        face_w("g1", cy + 20.0, net_g1[0], net_g1[1])
        face_e("rf_out", net_rf[0], net_rf[1])
        self._m2_strip(c, [
            (net_vr[0], net_vr[1]), (net_vr[0], y_pin["vr_ana2"]),
            (q(0.5 * (pin_w + pin_e)), y_pin["vr_ana2"]),
        ], w=0.60)
        self.pin_m2(c, q(0.5 * (pin_w + pin_e)), y_pin["vr_ana2"], "vr_ana2")
        self.faces["vr_ana2"] = (q(0.5 * (pin_w + pin_e)), y_pin["vr_ana2"])
        self._m2_strip(c, [(tap_cx, tap_y), (tap_cx, pin_s)])
        self.pin_m2(c, tap_cx, pin_s, "gnd")
        self.faces["gnd"] = (tap_cx, pin_s)

        open(os.path.join(OUT, "rx_lna_att.spice"), "w").write(self._spice_att())
        return self._write("rx_lna_att", c)

    def _spice_att(self) -> str:
        r6 = self.RPPD["rs6"]
        r12 = self.RPPD["rs12"]
        r24 = self.RPPD["rs24"]
        lines = [
            "* rx_lna_att — tiled R+SW unit [P3.8h]",
            ".subckt rx_lna_att att_in rf_out g0 g1 vr_ana2 gnd",
            f"Rrs6 att_in n6 gnd rppd w={r6[1]:g}u l={r6[2]:g}u "
            f"ps=0u b=0 m=1",
            f"Rrs12 att_in n12 gnd rppd w={r12[1]:g}u l={r12[2]:g}u "
            f"ps=0u b=0 m=1",
            f"Rrs24 att_in n24 gnd rppd w={r24[1]:g}u l={r24[2]:g}u "
            f"ps=0u b=0 m=1",
            f"Rrbleed att_in gnd gnd rhigh w={self.RBL_W:g}u "
            f"l={self.RBL_L:g}u ps=0u b=0 m=1",
            f"Rrout_dc rf_out gnd gnd rhigh w={self.ROUT_W:g}u "
            f"l={self.ROUT_L:g}u ps=0u b=0 m=1",
            "Minv0n g0b g0 gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1 m=1",
            "Minv0p g0b g0 vr_ana2 vr_ana2 sg13_lv_pmos w=1.0u l=0.13u ng=1 m=1",
            "Minv1n g1b g1 gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1 m=1",
            "Minv1p g1b g1 vr_ana2 vr_ana2 sg13_lv_pmos w=1.0u l=0.13u ng=1 m=1",
        ]
        for i, (gate, src, drain) in enumerate((
            ("g0b", "att_in", "mid00"), ("g1b", "mid00", "rf_out"),
            ("g0", "n6", "mid01"), ("g1b", "mid01", "rf_out"),
            ("g0b", "n12", "mid10"), ("g1", "mid10", "rf_out"),
            ("g0", "n24", "mid11"), ("g1", "mid11", "rf_out"),
        )):
            lines.append(
                f"Msw{i} {drain} {gate} {src} gnd sg13_lv_nmos "
                f"w={W_SW:g}u l={L_MOS:g}u ng={NG_SW} m=1"
            )
        lines += [".ends", ""]
        return "\n".join(lines)


class CoreLeaf(_RouteLeaf):
    """Cascode core + Ls + MIMs + rload. Ports: rf_in, att_in, gate, vcas, vr, gnd."""

    def _gate_comb(self, c, gates, at, hook_x):
        """Poly contacts in the gaps between the drain M1 stubs, tied on M2.

        Drain stubs are 0.20 um wide and rise through the gate strap, so a
        contact on a fixed pitch lands 0.04 um from a stub (M1.b). Source
        M1 stops at the activ top; the contact M1 starts 0.19 um above it.
        """
        y0 = q(at + 0.08)
        y1 = q(at + 0.55)
        yc = q(0.5 * (y0 + y1))
        via1 = self.ly.layer(19, 0)
        stubs = []
        probe = q(at + 0.40)
        for s in c.shapes(self.m1).each():
            if not (s.is_box() or s.is_polygon()):
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.bottom < probe < b.top and b.height() > 1.0 and b.width() < 0.40:
                stubs.append(b)
        stubs.sort(key=lambda b: b.left)
        xs = []
        for a, b in zip(stubs, stubs[1:]):
            gap_l = q(a.right + 0.19)
            gap_r = q(b.left - 0.19)
            if gap_r - gap_l < 0.22:
                continue
            x = q(0.5 * (gap_l + gap_r))
            # Hook contact already sits beside the array.
            if abs(x - hook_x) < 0.45:
                continue
            xs.append((x, gap_l, gap_r))
        # Drain via bridge starts near at+1.05. Keep 0.18 um M1 space.
        y_m1_0 = q(at + 0.19)
        y_m1_1 = q(at + 0.78)
        for x, gap_l, gap_r in xs:
            c.shapes(self.cont).insert(
                pya.DBox(x - 0.08, yc - 0.08, x + 0.08, yc + 0.08))
            self.box_m1(c, gap_l, y_m1_0, gap_r, y_m1_1)
            c.shapes(via1).insert(
                pya.DBox(x - 0.095, yc - 0.095, x + 0.095, yc + 0.095))
            self.box_m2(c, x - 0.20, yc - 0.22, x + 0.20, yc + 0.22)
        x_lo = q(min(gates[0].left, hook_x) - 0.10)
        x_hi = q(max(gates[-1].right, hook_x) + 0.10)
        # The tie bar is drawn after routing. A source or cascode M2 column
        # that crosses the strap would otherwise short the gate [P3.8n].
        if not hasattr(self, "_gate_combs"):
            self._gate_combs = []
        self._gate_combs.append((c, yc, x_lo, x_hi))
        print(f"gate comb {len(xs)} contacts stubs {len(stubs)} "
              f"y {yc:.2f}", flush=True)

    def _gate_comb_source(self, c, gates, ab, hook_x, hook_y):
        """Contact each finger on the source end, south of the source strap.

        Metal above M1 is drawn after routing. The cascode-node column and
        the source column cross this row, and an early M2 pad shorted vcas
        to both nets.
        """
        # Source strap occupies about ab-3.7 to ab-0.75. The hook pad ends
        # near ab-6.2. The contact row sits below that pad.
        yc = q(ab - 7.7)
        xs = []
        for g in gates:
            x = q(0.5 * (g.left + g.right))
            xs.append(x)
            half = q(0.5 * (g.right - g.left))
            # The stem keeps the finger width. A 0.30 um stem over Activ
            # extracted W 101.7 um and L 0.1285 um, and KLayout LVS failed.
            # The 0.30 um landing stays south of Activ and encloses Cont.
            c.shapes(self.ly.layer(5, 0)).insert(
                pya.DBox(x - half, yc + 0.10, x + half, ab + 0.05))
            c.shapes(self.ly.layer(5, 0)).insert(
                pya.DBox(x - 0.15, yc - 0.20, x + 0.15, yc + 0.20))
            c.shapes(self.cont).insert(
                pya.DBox(x - 0.08, yc - 0.08, x + 0.08, yc + 0.08))
            self.box_m1(c, x - 0.15, yc - 0.16, x + 0.15, yc + 0.16)
        if xs:
            # South finger ends are separate poly. The north ends already
            # share a poly bar. Tie the south ends so the gate mesh is not
            # the finger poly run.
            c.shapes(self.ly.layer(5, 0)).insert(pya.DBox(
                min(xs) - 0.15, yc - 0.20, max(xs) + 0.15, yc + 0.12))
        if not hasattr(self, "_gate_source_combs"):
            self._gate_source_combs = []
        self._gate_source_combs.append((c, xs, yc, hook_x, hook_y))
        print(f"gate source comb {len(xs)} contacts y {yc:.2f}", flush=True)

    def _m2_boxes(self, c):
        boxes = []
        it = c.begin_shapes_rec(self.m2)
        while not it.at_end():
            s = it.shape()
            if s.is_box() or s.is_polygon() or s.is_path():
                boxes.append(s.bbox().transformed(it.trans()).to_dtype(self.ly.dbu))
            it.next()
        return boxes

    def _m2_clear(self, boxes, x0, y0, x1, y1, gap=0.21):
        for b in boxes:
            if b.right <= x0 - gap or b.left >= x1 + gap:
                continue
            if b.top <= y0 - gap or b.bottom >= y1 + gap:
                continue
            return False
        return True

    def _jog_m2_across_comb(self, c, yc, xs, hook_x):
        """Open a source-gate contact row under an M2 column.

        The cascode columns at X 75.0 and X 77.0 covered four south gate
        contacts. The column is cut clear of those pads. The two pieces
        reconnect on an M3 detour outside the finger field. An M3 bridge
        on the column shorted the gate tie, and an M4 bridge shorted the
        M4 plate at Y 46.7.
        """
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        doomed = []
        for s in c.shapes(self.m2).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.height() < 2.0 or b.width() > 1.2:
                continue
            if not (b.bottom < yc - 0.40 and b.top > yc + 0.40):
                continue
            if not any(b.left < x + 0.20 and b.right > x - 0.20 for x in xs):
                continue
            doomed.append((s, b))
        for s, b in doomed:
            cx = q(0.5 * (b.left + b.right))
            # Via2 pads stay 0.21 um outside the gate-pad clearance box.
            y_lo = q(yc - 0.72)
            y_hi = q(yc + 0.78)
            # The cascode source comb sits just above the input drain strap.
            # The default lower jog landed on that strap and shorted gate
            # to the cascode node.
            if 47.0 < yc < 48.0:
                y_lo = 45.55
            c.shapes(self.m2).erase(s)
            # Keep each piece under its Via2 and 0.21 um off the gate pad.
            if b.bottom < y_lo - 0.05:
                self.box_m2(c, b.left, b.bottom, b.right, q(y_lo + 0.25))
            if b.top > y_hi + 0.05:
                self.box_m2(c, b.left, q(y_hi - 0.25), b.right, b.top)
            self.box_m2(c, cx - 0.30, y_lo - 0.30, cx + 0.30, y_lo + 0.30)
            self.box_m2(c, cx - 0.30, y_hi - 0.30, cx + 0.30, y_hi + 0.30)
            # The cascode source rise continues above this comb. Joining it
            # back to the gate column below the comb shorts gate to the
            # cascode node.
            if 47.0 < yc < 48.0 and b.top > 53.5:
                print(f"cut gate column x {cx:.2f} off cascode source rise",
                      flush=True)
                continue
            self.place(c, vs23, cx, y_lo)
            self.place(c, vs23, cx, y_hi)
            # The finished comb reaches the gate hook. A jog that ends
            # inside that comb shorts the crossing column to the gate.
            comb_l = q(min(list(xs) + [hook_x]) - 0.40)
            comb_r = q(max(list(xs) + [hook_x]) + 0.40)
            if cx < 76.2:
                side = q(min(cx - 6.40, comb_l - 1.40))
            else:
                side = q(max(cx + 7.20, comb_r + 1.40))
            h = 0.20
            self.box_m3(c, min(cx, side) - h, y_lo - h,
                        max(cx, side) + h, y_lo + h)
            self.box_m3(c, side - h, min(y_lo, y_hi) - h,
                        side + h, max(y_lo, y_hi) + h)
            self.box_m3(c, min(cx, side) - h, y_hi - h,
                        max(cx, side) + h, y_hi + h)
            print(f"jog M2 column x {cx:.2f} across gate comb y {yc:.2f}",
                  flush=True)

    def _bypass_m2_column(self, c, x0, x1, yc, y_jog, side):
        """Cut M2 columns that cross yc and reconnect them on M3 at y_jog."""
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        y_lo = q(yc - 0.85)
        y_hi = q(yc + 0.85)
        doomed = []
        for s in c.shapes(self.m2).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.height() < 2.0 or b.width() > 1.2:
                continue
            if b.bottom < y_lo and b.top > y_hi and b.right > x0 and b.left < x1:
                doomed.append((s, b))
        for s, b in doomed:
            cx = q(0.5 * (b.left + b.right))
            c.shapes(self.m2).erase(s)
            if b.bottom < y_lo - 0.05:
                self.box_m2(c, b.left, b.bottom, b.right, q(y_lo + 0.25))
            if b.top > y_hi + 0.05:
                self.box_m2(c, b.left, q(y_hi - 0.25), b.right, b.top)
            self.place(c, vs23, cx, y_lo)
            self.place(c, vs23, cx, y_hi)
            h = 0.20
            self.box_m3(c, min(cx, side) - h, y_lo - h, max(cx, side) + h, y_lo + h)
            self.box_m3(c, side - h, min(y_lo, y_jog) - h, side + h, max(y_lo, y_jog) + h)
            self.box_m3(c, min(cx, side) - h, y_jog - h, max(cx, side) + h, y_jog + h)
            self.box_m3(c, side - h, min(y_jog, y_hi) - h, side + h, max(y_jog, y_hi) + h)
            self.box_m3(c, min(cx, side) - h, y_hi - h, max(cx, side) + h, y_hi + h)
            print(f"bypass M2 column x {cx:.2f} across y {yc:.2f}", flush=True)

    def _finish_gate_source_combs(self):
        """Tie source-end gate contacts on M3, skipping fingers over foreign M2."""
        via1 = self.ly.layer(19, 0)
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        for c, xs, yc, hook_x, hook_y in getattr(self, "_gate_source_combs", []):
            boxes = self._m2_boxes(c)
            tied = []
            for x in xs:
                pad = (x - 0.145, yc - 0.145, x + 0.145, yc + 0.145)
                if not self._m2_clear(boxes, *pad):
                    continue
                c.shapes(via1).insert(
                    pya.DBox(x - 0.095, yc - 0.095, x + 0.095, yc + 0.095))
                self.box_m2(c, *pad)
                self.place(c, vs23, x, yc)
                tied.append(x)
                boxes.append(pya.DBox(*pad))
            if not tied:
                raise RuntimeError("source gate comb has no clear finger")
            # The gate route already drops M2 on the hook x. Only a column
            # beside that drop is a blockage.
            y_lo = q(min(hook_y, yc) - 0.22)
            y_hi = q(max(hook_y, yc) - 0.55)
            beside = [b for b in boxes if b.right < hook_x - 0.30 or b.left > hook_x + 0.30]
            if not self._m2_clear(beside, hook_x - 0.22, y_lo, hook_x + 0.22, y_hi):
                raise RuntimeError(f"source gate hook blocked at x {hook_x}")
            self.box_m2(c, hook_x - 0.22, min(hook_y, yc) - 0.22,
                        hook_x + 0.22, max(hook_y, yc) + 0.22)
            self.place(c, vs23, hook_x, yc)
            x_lo = q(min(tied + [hook_x]))
            x_hi = q(max(tied + [hook_x]))
            self.box_m3(c, x_lo - 0.20, yc - 0.20, x_hi + 0.20, yc + 0.20)
            print(f"gate source tie y {yc:.2f} fingers {len(tied)}/{len(xs)}",
                  flush=True)

    def _cut_m4(self, c, x0, y0, x1, y1):
        """Open a window in Metal4 drawn on this cell."""
        region = pya.Region()
        doomed = []
        for s in c.shapes(self.m4).each():
            if s.is_box() or s.is_polygon() or s.is_path():
                region.insert(s.polygon)
                doomed.append(s)
        for s in doomed:
            c.shapes(self.m4).erase(s)
        region -= pya.Region(pya.DBox(x0, y0, x1, y1).to_itype(self.ly.dbu))
        region.merge()
        for poly in region.each():
            c.shapes(self.m4).insert(poly)

    def _cut_m5(self, c, x0, y0, x1, y1):
        """Open a window in Metal5 drawn on this cell."""
        region = pya.Region()
        doomed = []
        for s in c.shapes(self.m5).each():
            if s.is_box() or s.is_polygon() or s.is_path():
                region.insert(s.polygon)
                doomed.append(s)
        for s in doomed:
            c.shapes(self.m5).erase(s)
        region -= pya.Region(pya.DBox(x0, y0, x1, y1).to_itype(self.ly.dbu))
        region.merge()
        for poly in region.each():
            c.shapes(self.m5).insert(poly)

    def _strap_cascode_m5(self, c, y_lo, y_hi):
        """Join the cascode buses on Metal5, inside the finger field.

        The west Metal2 and Metal3 bridges sit outside the resistance
        mesh. The mesh keeps only the 0.5 um column, 21 ohm. The vcas
        Metal4 plate covers this field, so the strap rises to Metal5
        through windows in that plate.
        """
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        # The 2 by 2 stack pad ends 0.16 um from the Metal2 column at
        # x 75.0, and the lower pad ends 0.175 um from the gate Metal3 tie.
        # One Via2 cut is 9 ohm. Stacks sit in the gaps beside the cascode
        # columns at x 75.25 and x 77.25. The Metal2 bar overlaps those
        # columns and the hook, so the hook does not climb one Via2.
        # The column at x 77.25 is the source rise. A bar past x 76.74
        # leaves under 0.21 um to that column and shorted cas to src.
        xs = (72.20, 73.30, 76.30)
        y_lo = y_lo - 0.10
        for x in xs:
            for y in (y_lo, y_hi):
                self._cut_m4(c, x - 1.15, y - 1.15, x + 1.15, y + 1.15)
                self.place(c, vs25, x, y)
        self.box_m5(c, xs[0] - 0.80, y_lo - 0.80, xs[-1] + 0.80, y_hi + 0.80)
        self.box_m2(c, xs[0] - 0.40, y_lo - 0.30, 76.74, y_lo + 0.31)
        self.box_m2(c, xs[0] - 0.40, y_hi - 0.30, 76.74, y_hi + 0.30)
        # Each strap climbed through one Via1 and one Via2, 9 ohm each.
        # A Via1 row lands the Metal1 strap on the Metal2 bar. Skip the
        # hook cut at x 75.25; a cut 0.11 um beside it fails V1.a.
        via1 = self.ly.layer(19, 0)
        for yv in (46.55, 54.18):
            x = 72.00
            while x <= 76.40 + 1e-6:
                if abs(x - 75.25) >= 0.36:
                    c.shapes(via1).insert(
                        pya.DBox(x - 0.095, yv - 0.095, x + 0.095, yv + 0.095))
                x = q(x + 0.42)
        print(f"cascode M5 strap y {y_lo:.2f}..{y_hi:.2f} stacks {len(xs)}",
              flush=True)

    def _finish_gate_combs(self):
        """Tie each gate comb on M2, jogging on M3 around foreign M2 columns."""
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        for c, yc, x_lo, x_hi in getattr(self, "_gate_combs", []):
            yb0, yb1 = q(yc - 0.40), q(yc + 0.40)
            cuts = []
            for s in c.shapes(self.m2).each():
                if not (s.is_box() or s.is_polygon()):
                    continue
                b = s.bbox().to_dtype(self.ly.dbu)
                if b.height() < 2.0 or b.width() > 1.6:
                    continue
                if b.bottom < yb0 and b.top > yb1 and b.right > x_lo and b.left < x_hi:
                    cuts.append((q(b.left - 0.22), q(b.right + 0.22)))
            cuts.sort()
            # Drop contact pads that sit inside a cut. The poly strap still
            # ties those fingers to the hook contact.
            doomed = []
            for s in c.shapes(self.m2).each():
                if not s.is_box():
                    continue
                b = s.bbox().to_dtype(self.ly.dbu)
                if b.height() > 0.8 or b.width() > 0.8:
                    continue
                if b.bottom < yb0 - 0.05 or b.top > yb1 + 0.05:
                    continue
                if any(b.right > a and b.left < d for a, d in cuts):
                    doomed.append(s)
            for s in doomed:
                c.shapes(self.m2).erase(s)
            segs = []
            cursor = x_lo
            for a, d in cuts:
                if a - cursor >= 0.40:
                    segs.append((cursor, min(a, x_hi)))
                cursor = max(cursor, d)
            if x_hi - cursor >= 0.40:
                segs.append((cursor, x_hi))
            for a, d in segs:
                self.box_m2(c, a, yb0, d, yb1)
            for (a0, a1), (b0, b1) in zip(segs, segs[1:]):
                xa = q(a1 - 0.30)
                xb = q(b0 + 0.30)
                self.box_m2(c, xa - 0.22, yc - 0.22, xa + 0.22, yc + 0.22)
                self.box_m2(c, xb - 0.22, yc - 0.22, xb + 0.22, yc + 0.22)
                self.place(c, vs23, xa, yc)
                self.place(c, vs23, xb, yc)
                self.box_m3(c, xa - 0.20, yc - 0.20, xb + 0.20, yc + 0.20)
            print(f"gate comb tie y {yc:.2f} segs {len(segs)} cuts {len(cuts)}",
                  flush=True)

    PORTS = ["rf_in", "att_in", "gate", "vcas", "vr_ana2", "gnd", "vbias"]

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

    def _write_lvs_gds(self, gds_in: str, gds_out: str, pads) -> None:
        ly = pya.Layout()
        ly.read(gds_in)
        top = ly.top_cell()
        for inst in list(top.each_inst()):
            if "inductor3" in (inst.cell.name or ""):
                top.erase(inst)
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

    def build(self):
        self._out = OUT
        self._init_route()
        self._ls_pads = None
        self._gate_combs = []
        c = self.ly.create_cell("rx_lna_core")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23w = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 4, "vn_rows": 2,
        })
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 6, "vn_rows": 3,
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
        # Multi-cut stacks: one TopVia1 is 2.2 ohm, and vn_* does not
        # array TopVia1. vt1_* does [P3.8m].
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 8, "vn_rows": 4,
        })
        vs5tm1 = self.pcell("via_stack", {
            "b_layer": "Metal5", "t_layer": "TopMetal1",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 4, "vt1_rows": 2,
        })
        vs2tm1w = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 8, "vn_rows": 4,
            "vt1_columns": 4, "vt1_rows": 2,
        })
        nog = {"guardRingType": "none"}
        ms = self.pcell("nmos", {
            "w": f"{W_IN:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        mc = self.pcell("nmos", {
            "w": f"{W_CAS:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        # PMOS current-source load and its replica. The old 10 um rppd
        # sat in this slot; the 40-finger load is wider, so the MIM row
        # moves east [P3.9g].
        mload = self.pcell("pmos", {
            "w": f"{W_LOAD_HALF:g}u", "l": f"{L_LOAD:g}u",
            "ng": NG_LOAD_HALF, "m": 1, **nog})
        mload2 = self.pcell("pmos", {
            "w": f"{W_LOAD_HALF:g}u", "l": f"{L_LOAD:g}u",
            "ng": NG_LOAD_HALF, "m": 1, **nog})
        mrep = self.pcell("pmos", {
            "w": f"{W_REP:g}u", "l": f"{L_LOAD:g}u", "ng": NG_REP_DRAW, "m": 1,
            **nog})
        ms_r = self.pcell("nmos", {
            "w": f"{W_STK:g}u", "l": f"{L_MOS:g}u", "ng": NG_STK, "m": 1,
            **nog})
        mc_r = self.pcell("nmos", {
            "w": f"{W_STK:g}u", "l": f"{L_MOS:g}u", "ng": NG_STK, "m": 1,
            **nog})
        ntap = self.pcell("ntap1", {"w": "1u", "l": "1u"})

        y0 = 40.0
        bb_ms, t_ms = self.place(c, ms, 70.0, y0)
        bb_mc, t_mc = self.place(c, mc, 70.0, bb_ms.top + 10.0)
        h_ms = self._nmos_hooks(c, vs12, ms, t_ms)
        h_mc = self._nmos_hooks(c, vs12, mc, t_mc)
        for h in (h_ms, h_mc):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
        gx_ms, gy_ms = self._gate_off_activ(
            c, h_ms["gates"], h_ms["at"], h_ms["al"], h_ms["ar"], "west")
        gx_mc, gy_mc = self._gate_off_activ(
            c, h_mc["gates"], h_mc["at"], h_mc["al"], h_mc["ar"], "east")
        for gx, gy in ((gx_ms, gy_ms), (gx_mc, gy_mc)):
            self._via12(c, vs12, gx, gy)
        gx_ms, gy_ms, gx_mc, gy_mc = map(q, (gx_ms, gy_ms, gx_mc, gy_mc))
        # One poly contact is 15 ohm. A row of contacts on the gate strap
        # brings the gate hook under 2 ohm [P3.8n].
        self._gate_comb(c, h_ms["gates"], h_ms["at"], gx_ms)
        self._gate_comb(c, h_mc["gates"], h_mc["at"], gx_mc)
        # Second contact on the source end of each finger. The poly drops
        # under the source strap; the contact sits south of that strap.
        self._gate_comb_source(c, h_ms["gates"], h_ms["ab"], gx_ms, gy_ms)
        self._gate_comb_source(c, h_mc["gates"], h_mc["ab"], gx_mc, gy_mc)

        # Cascode "cas": thin _route with S/D X reserved (filled bbox and
        # east/west M2 jogs both made $22 or gnd shorts) [P3.8f].
        self._via12(c, vs12, h_ms["dx"], h_ms["dy"])
        self._via12(c, vs12, h_mc["sx"], h_mc["sy"])
        self._reserve_x(h_ms["dx"], h_ms["sx"], h_mc["dx"], h_mc["sx"])
        self._route(
            c, vs23, h_ms["dx"], h_ms["dy"], h_mc["sx"], h_mc["sy"], "cas")
        # The 0.5 um cas column and its two jog Via2 cuts extract 40 ohm
        # from the input drain hook to the cascode source hook. The M2
        # strap at y 45.3 is the input gate comb, and the stack at
        # 67.5,45.48 is the gate rise to TM1. The bypass stays west of
        # that stack and lands on the two cas hooks.
        cas_x = 62.00
        y_lo = q(h_ms["dy"] + 0.40)
        print(
            f"cas bypass hooks drain {h_ms['dx']:.2f},{h_ms['dy']:.2f} "
            f"source {h_mc['sx']:.2f},{h_mc['sy']:.2f}",
            flush=True)
        self.box_m2(
            c, cas_x - 0.45, h_mc["sy"] - 0.32,
            h_mc["sx"] + 0.30, h_mc["sy"] + 0.32)
        self._via2_array(c, cas_x, h_mc["sy"], 2, 2)
        self.box_m2(
            c, cas_x - 0.45, y_lo - 0.30,
            h_ms["dx"] + 0.30, y_lo + 0.30)
        # The lower strap sits above the gate stack, so it meets the drain
        # hook on only 0.24 um. A tab on the hook joins the full strap.
        self.box_m2(
            c, h_ms["dx"] - 0.34, h_ms["dy"] - 0.10,
            h_ms["dx"] + 0.34, y_lo + 0.30)
        self._via2_array(c, cas_x, y_lo, 2, 2)
        for dx, dy in ((-0.21, -0.21), (-0.21, 0.21), (0.21, -0.21), (0.21, 0.21)):
            self.place(c, vs23, cas_x + dx, h_mc["sy"] + dy)
            self.place(c, vs23, cas_x + dx, y_lo + dy)
        self.box_m2(c, cas_x - 0.55, h_mc["sy"] - 0.55, cas_x + 0.55, h_mc["sy"] + 0.55)
        self.box_m3(c, cas_x - 0.55, h_mc["sy"] - 0.55, cas_x + 0.55, h_mc["sy"] + 0.55)
        self.box_m2(c, cas_x - 0.55, y_lo - 0.55, cas_x + 0.55, y_lo + 0.55)
        self.box_m3(c, cas_x - 0.55, y_lo - 0.55, cas_x + 0.55, y_lo + 0.55)
        self.box_m3(
            c, cas_x - 1.20, y_lo - 0.55,
            cas_x + 1.20, h_mc["sy"] + 0.55)
        # Magic joins this M3 bypass to the cascode net. The resistance
        # extract drops it, and the mesh that remains is 24.9 ohm from the
        # input drain to the cascode source. A Metal2 bridge on the same
        # straps stays in that extract. The gate stack starts at x 67.25.
        self.box_m2(
            c, cas_x - 0.90, y_lo - 0.30,
            cas_x + 1.40, h_mc["sy"] + 0.32)

        # The legal load is 10 um tall. At the old 16 um offset its source
        # strap landed on the Cout track. 32 um puts the drain strap above
        # that track and the source strap below the MIM minus drops.
        bb_ml, t_ml = self.place(c, mload, 84.0, bb_mc.top + 32.0)
        bb_ml2, t_ml2 = self.place(c, mload2, bb_ml.right + 8.0, bb_mc.top + 32.0)
        bb_mr, t_mr = self.place(c, mrep, bb_ml2.right + 8.0, bb_mc.top + 32.0)
        # Replica sink: input-stack copy under the replica PMOS, east of
        # the load. Sources return to the ground ring.
        bb_msr, t_msr = self.place(c, ms_r, bb_mr.right + 10.0, bb_mc.top + 4.0)
        bb_mcr, t_mcr = self.place(c, mc_r, bb_mr.right + 10.0, bb_msr.top + 8.0)
        h_msr = self._nmos_hooks(c, vs12, ms_r, t_msr)
        h_mcr = self._nmos_hooks(c, vs12, mc_r, t_mcr)
        for h in (h_msr, h_mcr):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
        bb_rr = bb_msr + bb_mcr
        h_ml = self._pmos_hooks(c, vs12, mload, t_ml)
        h_ml2 = self._pmos_hooks(c, vs12, mload2, t_ml2)
        h_mr = self._pmos_hooks(c, vs12, mrep, t_mr)
        for h in (h_ml, h_ml2, h_mr):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
        gx_ml, gy_ml = self._gate_off_activ(
            c, h_ml["gates"], h_ml["at"], h_ml["al"], h_ml["ar"], "west")
        gx_ml2, gy_ml2 = self._gate_off_activ(
            c, h_ml2["gates"], h_ml2["at"], h_ml2["al"], h_ml2["ar"], "west")
        gx_mr, gy_mr = self._gate_off_activ(
            c, h_mr["gates"], h_mr["at"], h_mr["al"], h_mr["ar"], "west")
        self._via12(c, vs12, gx_ml, gy_ml)
        self._via12(c, vs12, gx_ml2, gy_ml2)
        self._via12(c, vs12, gx_mr, gy_mr)
        gx_ml, gy_ml, gx_ml2, gy_ml2, gx_mr, gy_mr = map(
            q, (gx_ml, gy_ml, gx_ml2, gy_ml2, gx_mr, gy_mr))
        # Nwell taps sit east of each PMOS and return to the source, which
        # is vr_ana2. The tap must not land on the p+ ring.
        bb_tl, t_tl = self.place(c, ntap, bb_ml.right + 2.4, bb_ml.bottom)
        bb_tl2, t_tl2 = self.place(c, ntap, bb_ml2.right + 2.4, bb_ml2.bottom)
        bb_tr, t_tr = self.place(c, ntap, bb_mr.right + 2.4, bb_mr.bottom)
        tx_l = q(0.5 * (bb_tl.left + bb_tl.right))
        ty_l = q(0.5 * (bb_tl.bottom + bb_tl.top))
        tx_l2 = q(0.5 * (bb_tl2.left + bb_tl2.right))
        ty_l2 = q(0.5 * (bb_tl2.bottom + bb_tl2.top))
        tx_r = q(0.5 * (bb_tr.left + bb_tr.right))
        ty_r = q(0.5 * (bb_tr.bottom + bb_tr.top))
        self._via12(c, vs12, tx_l, ty_l)
        self._via12(c, vs12, tx_l2, ty_l2)
        self._via12(c, vs12, tx_r, ty_r)
        nwell = self.ly.layer(31, 0)
        for bb, tap in ((bb_ml, bb_tl), (bb_ml2, bb_tl2), (bb_mr, bb_tr)):
            c.shapes(nwell).insert(pya.DBox(
                bb.left - 0.4, min(bb.bottom, tap.bottom) - 0.4,
                tap.right + 0.4, max(bb.top, tap.top) + 0.4))
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        w_cv, l_cv = mim_wl(20.0)
        cg = self.pcell("rfcmim", {"w": w_cg, "l": l_cg, "wfeed": "5.0u"})
        cout = self.pcell("rfcmim", {"w": w_co, "l": l_co, "wfeed": "5.0u"})
        cex = self.pcell("rfcmim", {"w": w_cx, "l": l_cx, "wfeed": "5.0u"})
        cvcas = self.pcell("rfcmim", {"w": w_cv, "l": l_cv, "wfeed": "5.0u"})
        cvrep = self.pcell("rfcmim", {"w": w_cv, "l": l_cv, "wfeed": "5.0u"})
        x_mim = max(bb_rr.right, bb_tr.right, bb_tl.right) + 16.0
        bb_cg, t_cg = self.place(c, cg, x_mim, y0)
        bb_cx, t_cx = self.place(c, cex, x_mim, bb_cg.top + 10.0)
        # Local cascode-gate bypass stays east of Ccg. Its gnd drop must not
        # cross the Ccg minus column [P3.8n].
        bb_cv, t_cv = self.place(c, cvcas, bb_cg.right + 16.0, y0)
        # Cout sits east of that bypass, next to the cascode drain row and
        # the east att_in pin [P3.9c].
        # 24 um gap keeps the Cout plus drop off the Cvcas minus column.
        bb_co, t_co = self.place(c, cout, bb_cv.right + 24.0, y0 + 8.0)
        bb_cvr, t_cvr = self.place(c, cvrep, bb_co.right + 16.0, y0)
        p_cg = self._mim_pins(cg, t_cg)
        p_cx = self._mim_pins(cex, t_cx)
        p_co = self._mim_pins(cout, t_co)
        p_cv = self._mim_pins(cvcas, t_cv)
        p_cvr = self._mim_pins(cvrep, t_cvr)

        ls = self.pcell("inductor3", {
            "w": "2u", "s": "2.1u", "d": "60u", "nr_r": 4, "guardRingType": "none",
        })
        loc = self.ly.cell(ls).bbox().to_dtype(self.ly.dbu)
        x_ls = bb_ms.left - loc.width() - 16.0 - loc.left
        y_ls = bb_ms.bottom - loc.bottom
        bb_ls, t_ls = self.place(c, ls, x_ls, y_ls)
        la = lc = lb = None
        for lyr in self.ly.cell(ls).layout().layer_indexes():
            for s in self.ly.cell(ls).shapes(lyr).each():
                if s.is_text() and s.text.string in ("LA", "LC", "LB"):
                    xy = self._text_xy(t_ls, s.text)
                    if s.text.string == "LA":
                        la = xy
                    elif s.text.string == "LC":
                        lc = xy
                    else:
                        lb = xy
        if not la or not lc:
            la = (q(bb_ls.left + 10.0), q(bb_ls.bottom + 2.0))
            lc = (q(bb_ls.right - 10.0), q(bb_ls.bottom + 2.0))
        self._ls_pads = (la, lc)
        self._ls_lb = lb
        # LA/LB are TM1 underpass ends; LC is the TM2 terminal.
        # Land M2-TM1 on LA/LB and M2-TM2 on the LC pad only. A full
        # M2-TM2 stack on LA walks TM2 across the spiral and shorts src|gnd.

        def rc(bb):
            return q(0.5 * (bb.left + bb.right)), q(0.5 * (bb.bottom + bb.top))

        y_g = q(min(bb_ms.bottom, bb_ls.bottom) - 6.0)
        self._track_base = y_g - 4.0

        self._via12(c, vs12, h_mc["dx"], h_mc["dy"])
        # Cascode drain to the PMOS load drain. The load drain hook is the
        # south stub from _pmos_hooks.
        xd, yd = h_ml["dx"], h_ml["dy"]
        drain_ty = q(0.5 * (h_mc["dy"] + yd))
        self._route(
            c, vs23, h_mc["dx"], h_mc["dy"], xd, yd, "drain", ty=drain_ty,
            w=2.4, w_m2=2.4, pad_m2=False)
        self._via2_array(c, h_mc["dx"], drain_ty, 3, 3)
        self._via2_array(c, xd, drain_ty, 3, 3)
        self._via1_row(c, h_mc["dx"] - 4.2, h_mc["dx"] + 1.2, h_mc["dy"])
        # Both load halves share drain, source and gate.
        self.box_m2(c, min(h_ml["dx"], h_ml2["dx"]) - 0.25, h_ml["dy"] - 0.25,
                    max(h_ml["dx"], h_ml2["dx"]) + 0.25, h_ml["dy"] + 0.25)
        self.box_m2(c, h_ml2["dx"] - 0.25, min(h_ml["dy"], h_ml2["dy"]) - 0.25,
                    h_ml2["dx"] + 0.25, max(h_ml["dy"], h_ml2["dy"]) + 0.25)
        # Load and replica sources, and the nwell taps, are vr_ana2.
        self.box_m2(c, h_ml["sx"] - 0.3, h_ml["sy"] - 0.3,
                    h_mr["sx"] + 0.3, h_ml["sy"] + 0.3)
        self.box_m2(c, h_ml2["sx"] - 0.3, min(h_ml["sy"], h_ml2["sy"]) - 0.3,
                    h_ml2["sx"] + 0.3, max(h_ml["sy"], h_ml2["sy"]) + 0.3)
        # The replica is shorter than the load, so its source hook sits
        # below the load source strap.
        self.box_m2(c, h_mr["sx"] - 0.3, min(h_ml["sy"], h_mr["sy"]) - 0.3,
                    h_mr["sx"] + 0.3, max(h_ml["sy"], h_mr["sy"]) + 0.3)
        for tx, ty, hx, hy in (
                (tx_l, ty_l, h_ml["sx"], h_ml["sy"]),
                (tx_l2, ty_l2, h_ml2["sx"], h_ml2["sy"]),
                (tx_r, ty_r, h_mr["sx"], h_mr["sy"])):
            self.box_m2(c, tx - 0.25, min(ty, hy) - 0.25,
                        tx + 0.25, max(ty, hy) + 0.25)
            self.box_m2(c, min(tx, hx) - 0.25, hy - 0.25,
                        max(tx, hx) + 0.25, hy + 0.25)
        net_vr = (h_ml["sx"], h_ml["sy"])
        # Load gates sit on vgld. The replica diode stays on vrep.
        # Both straps stay south of the load drain riser.
        y_vrep = 73.2
        y_vgld = 70.0
        self.box_m2(c, gx_ml - 0.25, min(gy_ml, y_vgld) - 0.25,
                    gx_ml + 0.25, max(gy_ml, y_vgld) + 0.25)
        self.box_m2(c, gx_ml2 - 0.25, min(gy_ml2, y_vgld) - 0.25,
                    gx_ml2 + 0.25, max(gy_ml2, y_vgld) + 0.25)
        self.box_m2(c, min(gx_ml, gx_ml2) - 0.25, y_vgld - 0.25,
                    max(gx_ml, gx_ml2) + 0.25, y_vgld + 0.25)
        self.box_m2(c, gx_mr - 0.25, min(gy_mr, y_vrep) - 0.25,
                    gx_mr + 0.25, max(gy_mr, y_vrep) + 0.25)
        self.box_m2(c, h_mr["dx"] - 0.25, min(h_mr["dy"], y_vrep) - 0.25,
                    h_mr["dx"] + 0.25, max(h_mr["dy"], y_vrep) + 0.25)
        self.box_m2(c, min(h_mr["dx"], gx_mr) - 0.25, y_vrep - 0.25,
                    max(h_mr["dx"], gx_mr) + 0.25, y_vrep + 0.25)
        # Load-gate drops run from the gate down to y 70 and cross the
        # replica strap at y 73.2. Open that strap and bridge it on Metal3.
        for gx in (gx_ml, gx_ml2):
            doomed = []
            pieces = []
            for s in c.shapes(self.m2).each():
                if not s.is_box():
                    continue
                b = s.bbox().to_dtype(self.ly.dbu)
                if b.height() > 1.2 or b.width() < 4.0:
                    continue
                if not (b.bottom - 0.05 <= y_vrep <= b.top + 0.05):
                    continue
                if not (b.left < gx - 0.40 and b.right > gx + 0.40):
                    continue
                doomed.append(s)
                pieces.append((b.left, b.bottom, b.right, b.top))
            for s in doomed:
                c.shapes(self.m2).erase(s)
            for x0, y0, x1, y1 in pieces:
                self.box_m2(c, x0, y0, q(gx - 0.46), y1)
                self.box_m2(c, q(gx + 0.46), y0, x1, y1)
                self.place(c, vs23, q(gx - 1.3), y_vrep)
                self.place(c, vs23, q(gx + 1.3), y_vrep)
                self.box_m3(c, q(gx - 1.5), y_vrep - 0.22,
                            q(gx + 1.5), y_vrep + 0.22)
        # Gate drops cross the drain strap and the source strap. Open a
        # gap in those straps and bridge each gap on Metal3, clear of the
        # gate column.
        vs23g = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        gate_xs = (gx_ml, gx_ml2, gx_mr)
        strap_ys = (h_ml["dy"], h_ml["sy"], h_ml2["sy"], h_mr["sy"])
        for gx in gate_xs:
            for sy in strap_ys:
                doomed = []
                pieces = []
                for s in c.shapes(self.m2).each():
                    if not s.is_box():
                        continue
                    b = s.bbox().to_dtype(self.ly.dbu)
                    if b.height() > 1.2 or b.width() < 4.0:
                        continue
                    if not (b.bottom - 0.05 <= sy <= b.top + 0.05):
                        continue
                    if not (b.left < gx - 0.40 and b.right > gx + 0.40):
                        continue
                    doomed.append(s)
                    pieces.append((b.left, b.bottom, b.right, b.top))
                for s in doomed:
                    c.shapes(self.m2).erase(s)
                for x0, y0, x1, y1 in pieces:
                    self.box_m2(c, x0, y0, q(gx - 0.46), y1)
                    self.box_m2(c, q(gx + 0.46), y0, x1, y1)
                    self.box_m2(c, q(gx - 1.6), sy - 0.3, q(gx - 0.46), sy + 0.3)
                    self.box_m2(c, q(gx + 0.46), sy - 0.3, q(gx + 1.6), sy + 0.3)
                    yb = q(sy - 1.6)
                    self.place(c, vs23g, q(gx - 1.3), sy)
                    self.place(c, vs23g, q(gx + 1.3), sy)
                    # The load-drain strap is the LNA output node. A 0.4 um
                    # Metal3 bridge and one Via2 on each side measured 37.5 ohm
                    # between the two drain islands. Widen that bridge and add
                    # a second cut. The wide Metal3 bar below ends 2.9 um under
                    # the bridge, so the extra width stays on the south side.
                    drain_bridge = abs(sy - h_ml["dy"]) < 0.2 or abs(sy - h_ml2["dy"]) < 0.2
                    if drain_bridge:
                        self.place(c, vs23g, q(gx - 1.3), q(sy - 0.42))
                        self.place(c, vs23g, q(gx + 1.3), q(sy - 0.42))
                        yb = q(sy - 2.4)
                        self.box_m3(c, q(gx - 1.5), yb - 0.7, q(gx + 1.5), yb + 0.7)
                        self.box_m3(c, q(gx - 1.5), yb - 0.7, q(gx - 1.1), sy + 0.3)
                        self.box_m3(c, q(gx + 1.1), yb - 0.7, q(gx + 1.5), sy + 0.3)
                        self.box_m2(c, q(gx - 1.7), q(sy - 0.72), q(gx - 0.9), q(sy + 0.3))
                        self.box_m2(c, q(gx + 0.9), q(sy - 0.72), q(gx + 1.7), q(sy + 0.3))
                    else:
                        self.box_m3(c, q(gx - 1.5), yb - 0.2, q(gx + 1.5), yb + 0.2)
                        self.box_m3(c, q(gx - 1.5), yb - 0.2, q(gx - 1.1), sy + 0.2)
                        self.box_m3(c, q(gx + 1.1), yb - 0.2, q(gx + 1.5), sy + 0.2)
                    print(f"bridge strap y {sy:.2f} around gate x {gx:.2f}",
                          flush=True)
        # vrep leaves the replica gate/drain and lands on the cascode
        # replica drain. The input replica gate follows the main gate.
        # The replica stack gate hooks sit about 2.6 um west of the
        # stack. A vrep riser there shorted both stack gates to vrep.
        # The replica source strap ends near x 200.7. A riser at
        # bb_rr.left-8 crossed that strap and shorted vrep to vr_ana2.
        x_vw = q(bb_rr.left - 4.0)
        y_vh = y_vrep
        self.box_m2(c, min(gx_mr, x_vw) - 0.25, y_vrep - 0.25,
                    max(gx_mr, x_vw) + 0.25, y_vrep + 0.25)
        self.box_m2(c, x_vw - 0.25, min(y_vrep, h_mcr["dy"]) - 0.25,
                    x_vw + 0.25, max(y_vrep, h_mcr["dy"]) + 0.25)
        self.box_m2(c, min(x_vw, h_mcr["dx"]) - 0.25, h_mcr["dy"] - 0.25,
                    max(x_vw, h_mcr["dx"]) + 0.25, h_mcr["dy"] + 0.25)
        self.box_m2(c, h_mcr["sx"] - 0.25, min(h_mcr["sy"], h_msr["dy"]) - 0.25,
                    h_mcr["sx"] + 0.25, max(h_mcr["sy"], h_msr["dy"]) + 0.25)
        self.box_m2(c, min(h_mcr["sx"], h_msr["dx"]) - 0.25, h_msr["dy"] - 0.25,
                    max(h_mcr["sx"], h_msr["dx"]) + 0.25, h_msr["dy"] + 0.25)
        self.box_m2(c, h_msr["sx"] - 0.25, y_g - 0.25,
                    h_msr["sx"] + 0.25, h_msr["sy"] + 0.25)
        self._via12(c, vs12, h_msr["sx"], y_g)
        self._m1(c, h_msr["sx"], y_g, h_msr["sx"], y_g - 12.0)
        gx_msr, gy_msr = self._gate_off_activ(
            c, h_msr["gates"], h_msr["at"], h_msr["al"], h_msr["ar"], "west")
        gx_mcr, gy_mcr = self._gate_off_activ(
            c, h_mcr["gates"], h_mcr["at"], h_mcr["al"], h_mcr["ar"], "west")
        self._via12(c, vs12, gx_msr, gy_msr)
        self._via12(c, vs12, gx_mcr, gy_mcr)
        # Stack gates leave east, rise above the Metal5 strap, then cross
        # on Metal4. A Metal2 or Metal3 drop crossed the vcas plate and
        # the supply straps.
        vs24s = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 2, "vn_rows": 2,
        })
        # Gate rises east of the vcas escape. A shared column shorted
        # the two stack gates where the gate riser crossed the vcas strap.
        # The wider load moved the stack east of the old risers. Both
        # risers now sit east of the stack gate hooks and west of the
        # Metal2 column at x 229.4.
        x_vcas_m4 = q(bb_rr.right + 2.4)
        x_gate_m4 = q(x_vcas_m4 + 2.6)
        y_gate_via = 90.0
        y_vcas_via = 93.0
        y_gate_trk = 42.5
        y_vcas_trk = 64.0
        self.box_m2(c, min(gx_msr, x_gate_m4) - 0.25, gy_msr - 0.25,
                    max(gx_msr, x_gate_m4) + 0.25, gy_msr + 0.25)
        self.box_m2(c, x_gate_m4 - 0.25, min(gy_msr, y_gate_via) - 0.25,
                    x_gate_m4 + 0.25, max(gy_msr, y_gate_via) + 0.25)
        self.place(c, vs24s, x_gate_m4, y_gate_via)
        self.box_m4(c, x_gate_m4 - 0.30, min(y_gate_via, y_gate_trk) - 0.30,
                    x_gate_m4 + 0.30, max(y_gate_via, y_gate_trk) + 0.30)
        self.box_m4(c, min(x_gate_m4, gx_ms) - 0.30, y_gate_trk - 0.30,
                    max(x_gate_m4, gx_ms) + 0.30, y_gate_trk + 0.30)
        self.box_m4(c, gx_ms - 0.30, min(y_gate_trk, gy_ms) - 0.30,
                    gx_ms + 0.30, max(y_gate_trk, gy_ms) + 0.30)
        self.box_m2(c, min(gx_mcr, x_vcas_m4) - 0.25, gy_mcr - 0.25,
                    max(gx_mcr, x_vcas_m4) + 0.25, gy_mcr + 0.25)
        self.box_m2(c, x_vcas_m4 - 0.25, min(gy_mcr, y_vcas_via) - 0.25,
                    x_vcas_m4 + 0.25, max(gy_mcr, y_vcas_via) + 0.25)
        self.place(c, vs24s, x_vcas_m4, y_vcas_via)
        self.box_m4(c, x_vcas_m4 - 0.30, min(y_vcas_via, y_vcas_trk) - 0.30,
                    x_vcas_m4 + 0.30, max(y_vcas_via, y_vcas_trk) + 0.30)
        self.box_m4(c, min(x_vcas_m4, 92.0) - 0.30, y_vcas_trk - 0.30,
                    max(x_vcas_m4, 92.0) + 0.30, y_vcas_trk + 0.30)
        self.box_m4(c, 92.0 - 0.30, min(y_vcas_trk, gy_mc) - 0.30,
                    92.0 + 0.30, max(y_vcas_trk, gy_mc) + 0.30)
        self.box_m4(c, min(92.0, gx_mc) - 0.30, gy_mc - 0.30,
                    max(92.0, gx_mc) + 0.30, gy_mc + 0.30)
        self.box_m2(c, min(92.0, gx_mc) - 0.25, gy_mc - 0.25,
                    max(92.0, gx_mc) + 0.25, gy_mc + 0.25)
        self.place(c, vs24s, 92.0, gy_mc)
        net_gate = (gx_ms, gy_ms)
        net_vcas = (gx_mc, gy_mc)

        self._via12(c, vs12, h_ms["sx"], h_ms["sy"])
        # Src M2 stops at the MOS hook. Ls terminals are tied below [P3.8l].
        x_src_tap = q(max(la[0], h_ms["al"]) + 4.0)
        if x_src_tap > h_ms["sx"] - 2.0:
            x_src_tap = q(h_ms["sx"] - 4.0)
        self._reserve_x(x_src_tap, la[0], lc[0])
        self._route(
            c, vs23, x_src_tap, h_ms["sy"], h_ms["sx"], h_ms["sy"], "src")
        net_src = (h_ms["sx"], h_ms["sy"])

        # Fab Ls: LA→src, LC and LB→gnd. Escape south of the coil so the
        # src strap does not cross the LC/LB terminal columns [P3.8l].
        self.place(c, vs2tm1, la[0], la[1])
        self.place(c, vs2tm2, lc[0], lc[1])
        y_esc = q(bb_ls.bottom - 3.0)
        self._m2(c, la[0], la[1], la[0], y_esc)
        # M3 crosses the LC/LB gnd drops; M2 there would short src|gnd.
        self.place(c, vs23, la[0], y_esc)
        self.place(c, vs23, h_ms["sx"], y_esc)
        self.box_m3(c, min(la[0], h_ms["sx"]) - 0.25, y_esc - 0.25,
                    max(la[0], h_ms["sx"]) + 0.25, y_esc + 0.25)
        self._m2(c, h_ms["sx"], y_esc, h_ms["sx"], h_ms["sy"])
        y_gnd = q(y_g)
        self._m2(c, lc[0], lc[1], lc[0], y_gnd)
        self._via12(c, vs12, lc[0], y_gnd)
        self._m1(c, lc[0], y_gnd, lc[0], y_g)
        if self._ls_lb:
            self.place(c, vs2tm1, self._ls_lb[0], self._ls_lb[1])
            self._m2(c, self._ls_lb[0], self._ls_lb[1], self._ls_lb[0], y_gnd)
            self._via12(c, vs12, self._ls_lb[0], y_gnd)
            self._m1(c, self._ls_lb[0], y_gnd, self._ls_lb[0], y_g)

        def mim_m5_bbox(cid, t):
            boxes = []
            for s in self.ly.cell(cid).shapes(self.m5).each():
                if s.is_box() or s.is_polygon() or s.is_path():
                    boxes.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
            if not boxes:
                raise RuntimeError("rfcmim Metal5 missing")
            bb = boxes[0]
            for b in boxes[1:]:
                bb = bb + b
            return bb

        def tm1_seg(x0, y0, x1, y1, half=0.90):
            c.shapes(self.tm1).insert(pya.DBox(
                min(x0, x1) - half, min(y0, y1) - half,
                max(x0, x1) + half, max(y0, y1) + half))

        def mim_route(cid, t, pins, plus_xy, minus_xy, plus_net, minus_net,
                      drop_extra: float, minus_ty: float | None = None,
                      plus_ty: float | None = None, wide_plus: bool = False,
                      route_w: float = 0.5, route_via=None,
                      w_m2: float | None = None, pad_m2: bool = True):
            """Top plate on TM1; M2↔TM1 via outside M5 — never through plate.

            Stacked MIMs previously shared PLUS x; a vertical M2 on that column
            shorted rf_in|gate (and cascaded into $22) [P3.8f / LVS].
            minus_ty/plus_ty: optional mid-height M3 tracks so long drops do
            not use the southern gnd-ring channel [P3.8g].
            """
            px, py = pins["PLUS"]
            mx, my = pins["MINUS"]
            tx, ty_pin = pins["TIE"]
            m5 = mim_m5_bbox(cid, t)
            drop_x = q(m5.left - 4.0 + drop_extra)
            drop_y = q(py)
            tm1_half = 2.10 if wide_plus else 0.90
            tm1_seg(px, py, drop_x, py, half=tm1_half)
            if abs(drop_y - py) >= 0.05:
                tm1_seg(drop_x, py, drop_x, drop_y, half=tm1_half)
            self.place(c, vs2tm1w if wide_plus else vs2tm1, drop_x, drop_y)
            self._reserve_x(drop_x, px, mx)
            self.place(c, vs25, mx, my)
            plus_conn = (drop_x, drop_y)
            via = vs23 if route_via is None else route_via
            if plus_xy:
                drop_w = w_m2 if w_m2 is not None else (
                    0.5 if route_w > 0.5 else None)
                self._route(
                    c, via, plus_conn[0], plus_conn[1],
                    plus_xy[0], plus_xy[1], plus_net, w=route_w, ty=plus_ty,
                    w_m2=drop_w, pad_m2=pad_m2)
            if minus_xy:
                self._route(
                    c, vs23, mx, my, minus_xy[0], minus_xy[1], minus_net,
                    ty=minus_ty)
            self._m1(c, tx, y_g, tx, ty_pin)
            return plus_conn

        # Unique TM1 drop X per MIM so vertical M2 cannot stack [P3.8f]
        net_rfin = mim_route(
            cg, t_cg, p_cg, None, net_gate, "rfin", "gate", drop_extra=0.0,
            wide_plus=True)
        # Mid track between mos source and Ccex — southern _track sits in the
        # gnd-ring lip and extracted as src|gnd [P3.8g bisect].
        src_ty = q(0.5 * (net_src[1] + p_cx["MINUS"][1]))
        mim_route(
            cex, t_cx, p_cx, net_gate, net_src, "gate", "src",
            drop_extra=-4.0, minus_ty=src_ty, wide_plus=True, route_w=2.5,
            route_via=vs23)
        net_att = p_co["MINUS"]
        cout_ty = q(0.5 * (h_mc["dy"] + p_co["PLUS"][1]))
        cout_plus = mim_route(
            cout, t_co, p_co, (h_mc["dx"], h_mc["dy"]), None,
            "drain", "att", drop_extra=0.0, plus_ty=cout_ty,
            wide_plus=True, route_w=6.0, w_m2=2.4, pad_m2=False)
        # The 6 um M3 feed met each M2 column on one Via2 cut [P3.9c].
        self._via2_array(c, h_mc["dx"], cout_ty, 3, 3)
        self._via2_array(c, cout_plus[0], cout_ty, 4, 3)
        # MINUS of the bypass returns to the south gnd bar. PLUS is tied
        # later on M4 so the west 0.5 um column is not the RF path [P3.8n].
        mim_route(
            cvcas, t_cv, p_cv, None, (p_cv["MINUS"][0], y_g),
            "vcas", "gnd", drop_extra=0.0, wide_plus=True)
        # MINUS drop ends on M2 above the south gnd bar. Via and M1
        # close the bypass return [P3.8n LVS $17].
        self._via12(c, vs12, p_cv["MINUS"][0], y_g)
        self._m1(c, p_cv["MINUS"][0], y_g, p_cv["MINUS"][0], y_g - 12.0)
        # cvrep holds vrep. Land on the west riser. A route onto the
        # resistor terminal column drops south and shorts the gnd pad.
        mim_route(
            cvrep, t_cvr, p_cvr, (x_vw, y_vh), (p_cvr["MINUS"][0], y_g),
            "vrep", "gnd", drop_extra=0.0)
        self._via12(c, vs12, p_cvr["MINUS"][0], y_g)
        self._m1(c, p_cvr["MINUS"][0], y_g, p_cvr["MINUS"][0], y_g - 12.0)

        srv = self._place_servo(
            c, vs12, vs23, y_g, y_vgld, y_vrep, x_vw, h_ml, gx_ml2,
            # Existing Metal2 columns reach y 241. The servo starts above
            # the previous core top so its bars do not cross those columns.
            max(252.0, max(bb_ml.top, bb_cvr.top, bb_cv.top, bb_rr.top) + 16.0))
        # The servo landing redraws the replica strap across the load-gate
        # columns. Open it again and bridge on Metal3.
        for gx in (gx_ml, gx_ml2):
            doomed = []
            pieces = []
            for s in c.shapes(self.m2).each():
                if not s.is_box():
                    continue
                b = s.bbox().to_dtype(self.ly.dbu)
                if b.height() > 1.2 or b.width() < 4.0:
                    continue
                if not (b.bottom - 0.05 <= y_vrep <= b.top + 0.05):
                    continue
                if not (b.left < gx - 0.40 and b.right > gx + 0.40):
                    continue
                doomed.append(s)
                pieces.append((b.left, b.bottom, b.right, b.top))
            for s in doomed:
                c.shapes(self.m2).erase(s)
            for x0, y0, x1, y1 in pieces:
                self.box_m2(c, x0, y0, q(gx - 0.46), y1)
                self.box_m2(c, q(gx + 0.46), y0, x1, y1)
                self.place(c, vs23, q(gx - 1.3), y_vrep)
                self.place(c, vs23, q(gx + 1.3), y_vrep)
                self.box_m3(c, q(gx - 1.5), y_vrep - 0.22,
                            q(gx + 1.5), y_vrep + 0.22)
        bbs = [bb_ms, bb_mc, bb_ml, bb_ml2, bb_mr, bb_rr, bb_cg, bb_cx, bb_co, bb_cv,
               bb_cvr, bb_ls, srv["bbox"]]
        core_l = min(b.left for b in bbs) - 2.0
        core_b = min(y_g - 2.0, min(b.bottom for b in bbs) - 2.0)
        core_r = max(b.right for b in bbs) + 2.0
        core_t = max(b.top for b in bbs) + 2.0
        # Room for the TM1 vr strap east and north of the MIM stack [P3.8m]
        x_e_vr = q(max(b.right for b in bbs) + 20.0)
        y_n_vr = q(max(b.top for b in bbs) + 10.0)
        y_s_vr = 34.0
        core_r = max(core_r, x_e_vr + 6.0)
        core_t = max(core_t, y_n_vr + 6.0)
        core_b = min(core_b, y_s_vr - 6.0)
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=True)
        cx = q(0.5 * (fr["ox0"] + fr["ox1"]))
        cy = q(0.5 * (fr["oy0"] + fr["oy1"]))
        pin_map = {
            "rf_in": (fr["pin_w"], cy - 20.0, fr["ix0"] + 2.0, cy - 20.0, net_rfin),
            "gate": (fr["pin_w"], cy + 10.0, fr["ix0"] + 5.0, cy + 10.0, net_gate),
            "vcas": (fr["pin_w"], cy + 30.0, fr["ix0"] + 8.0, cy + 30.0, net_vcas),
            "att_in": (fr["pin_e"], cy, fr["ix1"] - 2.0, cy, net_att),
            "vr_ana2": (cx - 8.0, fr["pin_n"], cx - 8.0, fr["iy1"] - 2.0, net_vr),
            "gnd": (cx + 8.0, fr["pin_s"], cx + 8.0, fr["iy0"] + 2.0, (cx + 8.0, y_g)),
            "vbias": (fr["pin_w"], cy - 40.0, fr["ix0"] + 2.0, cy - 40.0, srv["vbias"]),
        }
        for name, (px, py, vx, vy, net) in pin_map.items():
            self.face_pin_m2(c, vs12, name, px, py, via_x=vx, via_y=vy)
            if name == "gnd":
                self._m1(c, vx, fr["oy0"] + 0.5, vx, y_g)
                self._m1(c, vx, y_g, net[0], y_g)
            elif name == "vr_ana2":
                # Track above rload — southern drop on the terminal column
                # shorts drain|vr through both rppd pads [P3.8g].
                # Track above rload — southern drop on the terminal column
                # shorts drain|vr through both rppd pads [P3.8g].
                self._route(
                    c, vs23, vx, vy, net[0], net[1], name,
                    ty=q(net[1] + 4.0))
            elif name == "vbias":
                # Servo tail gate. Stay on the pin height, then east on M3
                # so the drop does not cross the gate and vcas feeds.
                # Rise on the west edge. A Metal3 run at the pin height
                # crosses the servo escape columns at x 12..28.
                self._via2_on_m2_core(c, vs23, vx, vy)
                x_vb = q(fr["ix0"] - 2.0)
                self.box_m3(c, min(vx, x_vb) - 0.25, vy - 0.25,
                            max(vx, x_vb) + 0.25, vy + 0.25)
                # Cross above the servo escape tracks, then drop on the gate.
                y_vb = q(max(srv["bbox"].top + 50.0,
                             getattr(self, "_srv_escape_top", 0.0) + 6.0))
                self.box_m3(c, x_vb - 0.25, min(vy, y_vb) - 0.25,
                            x_vb + 0.25, max(vy, y_vb) + 0.25)
                self.box_m3(c, min(x_vb, srv["vbias"][0]) - 0.25, y_vb - 0.25,
                            max(x_vb, srv["vbias"][0]) + 0.25, y_vb + 0.25)
                self.place(c, vs23, srv["vbias"][0], y_vb)
                self.box_m2(c, srv["vbias"][0] - 0.25,
                            min(y_vb, srv["vbias"][1]) - 0.25,
                            srv["vbias"][0] + 0.25,
                            max(y_vb, srv["vbias"][1]) + 0.25)
            elif name in ("rf_in", "vcas"):
                # The M4 leave below replaces this feed. The old 0.5 um M2
                # vertical crosses the gate-strap M2 bars and shorts gate
                # to vcas [P3.8n].
                pass
            elif name == "att_in":
                # Wide strap from the east pin to the Cout minus plate.
                # The default south track added a long drop and extracted
                # 23 ohm. Stay on the pin height, then down to the plate.
                self._route(
                    c, vs23, vx, vy, net[0], net[1], name, w=6.0, ty=vy)
                # Each end of the 6 um strap was one Via2 cut. Two cuts
                # are the 20.69 ohm extract; the drawn strap is under 1 ohm.
                self._via2_array(c, vx, vy, 4, 3)
                self._via2_array(c, net[0], vy, 4, 3)
            else:
                self._route(c, vs23, vx, vy, net[0], net[1], name)

        # Low-R feeds [P3.8m]. vr_ana2 and gate on TM1 (18 mohm/sq).
        # Cex-to-source and the LA strap on M4 (88 mohm/sq, 8 um).
        vx_vr = pin_map["vr_ana2"][2]
        vy_vr = pin_map["vr_ana2"][3]
        self.place(c, vs2tm1w, net_vr[0], net_vr[1])
        self.place(c, vs2tm1w, vx_vr, vy_vr)
        self._strap_tm1(c, [
            net_vr, (net_vr[0], y_s_vr), (x_e_vr, y_s_vr),
            (x_e_vr, y_n_vr), (vx_vr, y_n_vr), (vx_vr, vy_vr),
        ], 8.0)
        # The supply grid is drawn after the frame pins, on TopMetal only.
        # A Metal2 rise from the source hook to a top bar shorted vr_ana2.

        # Array sits beside the source hook so it does not collide with
        # the finger vias already on that hook [P3.8m].
        x_sv = q(h_ms["sx"] + 3.4)
        self.box_m2(c, h_ms["sx"] - 0.4, h_ms["sy"] - 0.4, x_sv + 2.0, h_ms["sy"] + 0.4)
        self.place(c, vs24, x_sv, h_ms["sy"])
        # Source strap M1 is under 1 um tall. A south landing takes the
        # Cex return off the single hook via [P3.8m].
        self.box_m1(
            c, h_ms["al"] + 0.2, h_ms["sy"] - 2.8,
            h_ms["ar"] - 0.2, h_ms["sy"] + 0.15)
        yv = h_ms["sy"] - 2.4
        while yv <= h_ms["sy"] - 0.4:
            xv = h_ms["al"] + 0.55
            while xv <= h_ms["ar"] - 0.55:
                self._via12(c, vs12, q(xv), q(yv))
                xv += 0.62
            yv += 0.62
        self.box_m2(
            c, h_ms["al"] + 0.15, h_ms["sy"] - 2.7,
            h_ms["ar"] - 0.15, h_ms["sy"] + 0.25)
        # Stack sits south of the via grid. On the grid it failed V2.a/V2.b.
        y_src4 = q(h_ms["sy"] - 4.4)
        x_src4 = q(0.5 * (h_ms["al"] + h_ms["ar"]))
        self.box_m2(c, x_src4 - 1.9, y_src4 - 0.8, x_src4 + 1.9, h_ms["sy"] - 2.6)
        self.place(c, vs24, x_src4, y_src4)
        mx, my = p_cx["MINUS"]
        # Width 10 stays below the gate stack. Width 12 shorted gate|source.
        # Width 8 left the Cex plate about 3.5 ohm from the source mesh [P3.8m].
        self._strap_m4(c, [
            (h_ms["sx"], y_src4), (mx, y_src4), (mx, my),
        ], 10.0)
        self._strap_m4(c, [
            (la[0], la[1]), (la[0], y_src4),
            (h_ms["sx"], y_src4),
        ], 10.0)

        self.place(c, vs2tm1w, gx_ms, gy_ms)
        self.place(c, vs5tm1, p_cg["MINUS"][0], p_cg["MINUS"][1])
        y_gap = q(0.5 * (bb_cg.top + bb_cx.bottom))
        # Drop to Ccg MINUS in the gap west of Cvcas. A strap on the
        # MINUS y east of Ccg crosses the bypass PLUS [P3.8n LVS].
        x_cg_e = q(0.5 * (bb_cg.right + bb_cv.left))
        self._strap_tm1(c, [
            (gx_ms, gy_ms), (gx_ms, y_gap), (x_cg_e, y_gap),
            (x_cg_e, p_cg["MINUS"][1]),
            (p_cg["MINUS"][0], p_cg["MINUS"][1]),
        ], 4.0)
        self._strap_tm1(c, [
            (gx_ms, y_gap), (p_cx["PLUS"][0], y_gap),
            (p_cx["PLUS"][0], p_cx["PLUS"][1]),
        ], 4.0)
        # Bias gate pin to the MOS gate hook, clear of the vr TM1 column.
        gvx = pin_map["gate"][2]
        gvy = pin_map["gate"][3]
        self.place(c, vs2tm1w, gvx, gvy)
        # The shorter core drops the gate pin into the inductor TM1.
        # Take the strap north of that metal, then down to the hook.
        y_gate_tm1 = q(max(gvy, 172.0))
        self._strap_tm1(c, [
            (gvx, gvy), (gvx, y_gate_tm1), (gx_ms, y_gate_tm1), (gx_ms, gy_ms),
        ], 6.0)
        # Magic named the gate node on poly and skipped resistance extract.
        # A TM1 label on the gate strap makes the net a metal node [P3.8n].
        c.shapes(self.tm1txt).insert(pya.DText("gate", pya.DTrans(gx_ms, gvy)))

        # rf_in and vcas leave the pin on M4. Pin columns are 3 um apart,
        # so the pin stack is 6x3 (2.34 um). M4 then runs to the MIM and
        # the cascode gate. The earlier M3 leave added two Via2 hops and
        # extracted at 5.6 ohm on rf_in [P3.8n].
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 8, "vn_rows": 4,
        })
        vs24pin = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 6, "vn_rows": 3,
        })
        vs45 = self.pcell("via_stack", {
            "b_layer": "Metal4", "t_layer": "Metal5",
            "vn_columns": 8, "vn_rows": 4,
        })
        def leave_west(vx, vy, land_x, straps, tag, width):
            """M4 from the pin via, then a private M4 corridor.

            rf_in and vcas use separate land X so the straps do not touch.
            The rf_in horizontal stays at Y 78, south of the vr Via3 grid
            at Y 89..92 [P3.8n].
            """
            land_x = q(land_x)
            land_y = q(vy - 6.0)
            # Pin columns are 3 um apart. A 2.6 um M4 pad on vcas overlaps
            # the gate-pin M2-TM1 stack and shorts gate to vcas [P3.8n].
            self.place(c, vs24pin, vx, vy)
            self._strap_m4(c, [(vx, vy), (land_x, vy), (land_x, land_y)], width)
            for pts, net_x, net_y, strap_w in straps:
                path = [(q(x), q(y)) for x, y in pts]
                self._strap_m4(c, path, strap_w if strap_w else width)
                ax, ay = path[-1]
                self.place(c, vs24, ax, ay)
                # 3 um M2 jumper. A filled pad crossed the gate column
                # at X 95.65 and the cascode column at X 75 [P3.8n].
                if abs(ax - net_x) >= 0.05:
                    self._m2(c, ax, ay, net_x, ay, w=3.0)
                if abs(ay - net_y) >= 0.05:
                    self._m2(c, net_x, ay, net_x, net_y, w=3.0)
                print(f"M4 feed {tag} {land_x:.2f},{land_y:.2f} -> "
                      f"{ax:.2f},{ay:.2f} net {net_x:.2f},{net_y:.2f}",
                      flush=True)

        # rf_in corridor X = -70. vcas corridor X = -48. The vcas M4
        # vertical occupies the full height, so rf_in crosses it on M5.
        rf_y = pin_map["rf_in"][3]
        rf_land_y = q(net_rfin[1] + 8.0)
        rf_xover = -66.0
        leave_west(
            pin_map["rf_in"][2], rf_y, -70.0,
            [
                ([(-70.0, q(rf_y - 6.0)), (-70.0, 78.0), (rf_xover, 78.0)],
                 rf_xover, 78.0, 12.0),
                ([(net_rfin[0], 78.0), (net_rfin[0], rf_land_y)],
                 net_rfin[0], rf_land_y, 6.0),
            ],
            "rf_in", 12.0)
        self.place(c, vs45, rf_xover, 78.0)
        self.place(c, vs45, net_rfin[0], 78.0)
        # The 12 um strap sits at Y 78. The plate also covered the vr
        # Metal2-to-TM1 stack on the PMOS source and shorted rf_in to
        # vr_ana2. The window keeps the plate joined above and below.
        c.shapes(self.m5).insert(pya.DBox(
            rf_xover - 2.0, 72.0, net_rfin[0] + 2.0, 84.0))
        self._cut_m5(
            c, h_ml["sx"] - 2.8, h_ml["sy"] - 1.8,
            h_ml["sx"] + 2.8, h_ml["sy"] + 1.8)
        # Close the riser onto the MIM plus drop. The 6 um riser stops
        # 8 um north of the drop so the stack misses the drop Via2.
        self._m2(c, net_rfin[0], rf_land_y, net_rfin[0], net_rfin[1], w=3.0)
        vc_y = pin_map["vcas"][3]
        vc_land_y = q(gy_mc - 8.0)
        cv_land_y = q(p_cv["PLUS"][1] + 8.0)
        # Cascode hook stays south of the Cex M4 riser at X 151..161.
        # Bypass plus is reached above the Cex plate, then down its east side.
        leave_west(
            pin_map["vcas"][2], vc_y, -48.0,
            [
                ([(-48.0, q(vc_y - 6.0)), (-48.0, vc_land_y), (gx_mc, vc_land_y)],
                 gx_mc, gy_mc, 12.0),
                ([(-48.0, q(vc_y - 6.0)), (-48.0, q(bb_cx.top + 8.0)),
                  (p_cv["PLUS"][0], q(bb_cx.top + 8.0)), (p_cv["PLUS"][0], cv_land_y)],
                 p_cv["PLUS"][0], p_cv["PLUS"][1], 10.0),
            ],
            "vcas", 12.0)
        # Upper cascode bus centre. The lower bus centre is y_lo.
        self._strap_cascode_m5(c, y_lo, q(h_mc["sy"]))

        # Wide M2/M3 so the path Magic already meshes is a few ohms even
        # before the upper straps are counted [P3.8m]. Riser west side is
        # free of other M2. vr feed M3 sits above the rload terminal.
        # Stop the drain riser below the servo. Running it to y_n_vr
        # carried drain through the servo after the core grew north.
        self.box_m2(c, 54.50, 92.39, 65.71, 150.0)
        self.box_m3(c, 54.50, 90.40, 88.25, 94.90)
        # The riser stops on Metal2 and the drain hub is Metal3. Without
        # this via the sense resistor never reaches the drain.
        self.place(c, vs23, 60.10, 93.60)
        # Drain hub stays 2.5 um M3. Cout plus and minus use the 6 um routes.
        self.box_m3(c, 87.70, 93.40, 138.30, 95.90)
        # Load drain Metal2 sits at y 91.36, below this hub. Tie them.
        self.box_m3(c, 118.00, 91.11, 122.00, 95.90)
        self.place(c, vs23, 120.00, 91.36)
        for _c, xs, yc, hx, _hy in getattr(self, "_gate_source_combs", []):
            self._jog_m2_across_comb(c, yc, xs, hx)
        # The gate feed crosses the cascode gate comb and the drain strap.
        # Cut the column and bypass it in the gap above the cascode source.
        self._bypass_m2_column(
            c, h_mc["al"], h_mc["ar"], gy_mc, 57.40, q(gx_mc + 2.4))
        self._finish_gate_source_combs()
        self._finish_gate_combs()
        # The gate feed column was drawn down into the input source mesh.
        # Keep the gate comb and stop the column above that mesh.
        mesh = pya.DBox(
            h_ms["al"] - 0.2, h_ms["sy"] - 3.0,
            h_ms["ar"] + 0.2, h_ms["sy"] + 0.6)
        trim_y = q(mesh.top + 0.30)
        doomed = []
        redraw = []
        for s in c.shapes(self.m2).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.height() < 2.0 or b.width() > 1.2:
                continue
            if b.bottom >= trim_y or b.top < gy_ms - 0.4:
                continue
            if b.right < mesh.left or b.left > mesh.right:
                continue
            doomed.append(s)
            redraw.append((b.left, trim_y, b.right, b.top))
        for s in doomed:
            c.shapes(self.m2).erase(s)
        for box in redraw:
            self.box_m2(c, *box)
            print(f"trim gate feed off source mesh x {box[0]:.2f}..{box[2]:.2f}",
                  flush=True)
        # The cascode-drain column continued into the vr strap above the
        # PMOS source and shorted drain to vr_ana2. Stop it on the drain
        # track.
        drain_top = q(drain_ty + 1.2)
        doomed = []
        redraw = []
        for s in c.shapes(self.m2).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.width() < 1.5 or b.height() < 4.0:
                continue
            if abs(0.5 * (b.left + b.right) - h_mc["dx"]) > 0.4:
                continue
            if b.bottom > h_mc["dy"] + 0.4 or b.top < h_ml["sy"]:
                continue
            doomed.append(s)
            redraw.append((b.left, b.bottom, b.right, drain_top))
        for s in doomed:
            c.shapes(self.m2).erase(s)
        for box in redraw:
            self.box_m2(c, *box)
            print(f"trim drain column y {box[1]:.2f}..{box[3]:.2f}", flush=True)
        # The gate feed column landed on the source track that runs to the
        # Cex minus pin. Gate stays on the comb and the TM1 strap.
        track_y = None
        for s in c.shapes(self.m3).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.width() > 40.0 and 116.0 < b.bottom < 117.5:
                track_y = q(0.5 * (b.bottom + b.top))
                break
        if track_y is not None:
            cut_y = q(track_y - 8.0)
            doomed = []
            redraw = []
            for s in c.shapes(self.m2).each():
                if not s.is_box():
                    continue
                b = s.bbox().to_dtype(self.ly.dbu)
                if b.width() > 1.2 or b.height() < 8.0:
                    continue
                if b.top < track_y - 0.4 or b.bottom > track_y - 20.0:
                    continue
                if not (h_ms["al"] - 1.0 < 0.5 * (b.left + b.right) < h_mc["ar"] + 2.0):
                    continue
                doomed.append(s)
                redraw.append((b.left, b.bottom, b.right, cut_y))
            for s in doomed:
                c.shapes(self.m2).erase(s)
            for box in redraw:
                self.box_m2(c, *box)
                print(f"cut gate feed off source track x {box[0]:.2f}", flush=True)
            via2 = self.ly.layer(29, 0)
            drop_v = []
            for s in c.shapes(via2).each():
                if not (s.is_box() or s.is_polygon()):
                    continue
                b = s.bbox().to_dtype(self.ly.dbu)
                if abs(b.center().y - track_y) < 0.4 and h_ms["al"] < b.center().x < h_mc["ar"] + 2.0:
                    drop_v.append(s)
            for s in drop_v:
                c.shapes(via2).erase(s)
            drop_m = []
            for layer in (self.m2, self.m3):
                for s in c.shapes(layer).each():
                    if not s.is_box():
                        continue
                    b = s.bbox().to_dtype(self.ly.dbu)
                    if b.width() > 1.2 or b.height() > 1.2:
                        continue
                    if abs(b.center().y - track_y) < 0.5 and h_ms["al"] < b.center().x < h_mc["ar"] + 2.0:
                        drop_m.append((layer, s))
            for layer, s in drop_m:
                c.shapes(layer).erase(s)

        # The gate-feed cuts left Metal2 gaps under 0.21 um at the input
        # comb, the cascode comb and the source mesh.
        doomed = []
        redraw = []
        for s in c.shapes(self.m2).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if (abs(b.left - 79.50) < 0.02 and abs(b.right - 80.10) < 0.02
                    and abs(b.bottom - 45.25) < 0.02):
                doomed.append(s)
                redraw.append((79.55, b.bottom, 80.05, b.top))
            elif (abs(b.left - 79.55) < 0.02 and abs(b.right - 80.05) < 0.02
                    and abs(b.top - 60.06) < 0.03):
                doomed.append(s)
                redraw.append((b.left, b.bottom, b.right, 59.85))
            elif (abs(b.left - 79.55) < 0.02 and abs(b.right - 80.05) < 0.02
                    and abs(b.bottom - 39.90) < 0.03):
                doomed.append(s)
                redraw.append((b.left, 40.00, b.right, b.top))
        for s in doomed:
            c.shapes(self.m2).erase(s)
        for box in redraw:
            self.box_m2(c, *box)
            print(f"space gate feed {box[0]:.2f},{box[1]:.2f}..{box[2]:.2f},{box[3]:.2f}",
                  flush=True)
        # The bypass via pad ended 0.185 um under the cascode gate comb.
        for inst in list(c.each_inst()):
            b = inst.bbox().to_dtype(self.ly.dbu)
            if (abs(b.left - 79.655) < 0.02 and abs(b.top - 59.91) < 0.02):
                inst.transform(pya.DTrans(0.0, -0.10))
                print("drop cascode bypass via 0.10 um", flush=True)

        bb_g = c.bbox().to_dtype(self.ly.dbu)
        self._strap_supply_grid(
            c, self.faces["vr_ana2"], self.faces["gnd"],
            bb_g.left, bb_g.bottom, bb_g.right, bb_g.top)

        gds, area = self._write("rx_lna_core", c)
        gds_lvs = os.path.join(OUT, "rx_lna_core_lvs.gds")
        self._write_lvs_gds(gds, gds_lvs, self._ls_pads)
        open(os.path.join(OUT, "rx_lna_core.spice"), "w").write(self._spice_core())
        return gds, area

    def _via2_on_m2_core(self, c, vs23, x, y):
        self.box_m2(c, x - 0.40, y - 0.40, x + 0.40, y + 0.40)
        self.place(c, vs23, x, y)

    def _strap_supply_grid(self, c, vr_xy, gnd_xy, left, bot, right, top):
        """TopMetal1/2 supply and ground bars, strapped to the leaf pins.

        Bars stay on the quiet north band and the south ground ring.
        A Metal2 rise through the core is not used.
        """
        if not hasattr(self, "tm1") or self.tm1 is None:
            self.tm1 = self.ly.layer(126, 0)
        if not hasattr(self, "tm2") or self.tm2 is None:
            self.tm2 = self.ly.layer(134, 0)
        vs_tt = self.pcell("via_stack", {
            "b_layer": "TopMetal1", "t_layer": "TopMetal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs2tm2 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        x0 = q(left + 6.0)
        x1 = q(right - 6.0)
        # North band y 468..490 is clear of the servo escape tracks.
        y_sup1 = 472.0
        y_sup2 = 480.0
        y_gnd = 23.6
        half = 2.0

        def bar(layer, xa, ya, xb, yb):
            c.shapes(layer).insert(pya.DBox(
                min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)))

        bar(self.tm1, x0, y_sup1 - half, x1, y_sup1 + half)
        bar(self.tm2, x0, y_sup2 - half, x1, y_sup2 + half)
        # West ground column sits between the join gate stack and the
        # core gate TM1, which starts at x -97.68. left+2.3 lands on
        # that gate stack and shorts gate to ground.
        x_w = q(left + 3.05)
        bar(self.tm1, x_w - 1.2, y_gnd - 1.6, x1, y_gnd + 1.6)
        bar(self.tm2, x_w - 1.2, y_gnd - 1.6, x1, y_gnd + 1.6)
        # East supply column, outside the TM1 vr strap at x 790..803.
        x_e = q(right - 4.0)
        bar(self.tm2, x_e - half, 36.0, x_e + half, y_sup2 + half)
        bar(self.tm1, x_e - half, 36.0, x_e + half, y_sup1 + half)
        bar(self.tm2, x_w - 1.2, y_gnd - 1.6, x_w + 1.2, 450.0)
        bar(self.tm1, x_w - 1.2, y_gnd - 1.6, x_w + 1.2, 450.0)

        # Stitch the two supply layers, and the two ground layers.
        # The TopVia2 pad is wider than a 2.4 um strap, so the pad metal
        # is drawn with the strap.
        x = q(x0 + 20.0)
        while x < x1 - 10.0:
            # A stitch on the ground-pin stack overlaps its TopVia2 cuts.
            if abs(x - gnd_xy[0]) < 6.0:
                x = q(x + 40.0)
                continue
            self.place(c, vs_tt, x, y_sup2)
            bar(self.tm1, x - 2.4, y_sup1 - half, x + 2.4, y_sup2 + half)
            bar(self.tm2, x - 2.4, y_sup2 - half, x + 2.4, y_sup2 + half)
            self.place(c, vs_tt, x, y_gnd)
            bar(self.tm1, x - 2.4, y_gnd - 2.4, x + 2.4, y_gnd + 2.4)
            bar(self.tm2, x - 2.4, y_gnd - 2.4, x + 2.4, y_gnd + 2.4)
            x = q(x + 40.0)
        self.place(c, vs_tt, x_e, y_sup1)
        self.place(c, vs_tt, x_w, 200.0)
        bar(self.tm1, x_w - 2.4, 197.6, x_w + 2.4, 202.4)
        bar(self.tm2, x_w - 2.4, 197.6, x_w + 2.4, 202.4)

        # Tie the supply bars to the existing vr strap and to the pin.
        for xs in (360.0, 560.0, 760.0):
            bar(self.tm1, xs - 2.4, 456.0, xs + 2.4, y_sup1 + half)
            self.place(c, vs_tt, xs, y_sup2)
            bar(self.tm1, xs - 2.4, y_sup2 - 2.4, xs + 2.4, y_sup2 + 2.4)
            bar(self.tm2, xs - 2.4, y_sup2 - 2.4, xs + 2.4, y_sup2 + 2.4)
        # One stack per pin. A second stack on the same point overlaps
        # the via cuts. The pin strap overlaps the vr TopMetal1, which
        # ends at y 467.482.
        self.place(c, vs2tm2, vr_xy[0], vr_xy[1])
        bar(self.tm1, vr_xy[0] - 2.4, 465.0, vr_xy[0] + 2.4, y_sup1 + half)
        bar(self.tm2, vr_xy[0] - 2.4, vr_xy[1] - 2.4, vr_xy[0] + 2.4, y_sup2 + half)
        self.place(c, vs_tt, vr_xy[0], y_sup1)
        bar(self.tm1, vr_xy[0] - 2.4, y_sup1 - 2.4, vr_xy[0] + 2.4, y_sup1 + 2.4)
        bar(self.tm2, vr_xy[0] - 2.4, y_sup1 - 2.4, vr_xy[0] + 2.4, y_sup1 + 2.4)
        # East column lands on the south vr TM1 bar.
        bar(self.tm1, 796.0, 34.0, x_e + half, 38.0)
        self.place(c, vs_tt, x_e, 36.0)
        bar(self.tm1, x_e - 2.4, 33.6, x_e + 2.4, 38.4)
        bar(self.tm2, x_e - 2.4, 33.6, x_e + 2.4, 38.4)

        # Ground pin already has Metal2. Bring the ring up to the bars.
        self.place(c, vs2tm2, gnd_xy[0], gnd_xy[1])
        # TopVia2 space is 1.06 um. A stitch on the pin y is 0.70 um away.
        x_gs = q(gnd_xy[0] + 8.0)
        self.place(c, vs_tt, x_gs, y_gnd)
        bar(self.tm1, gnd_xy[0] - 2.4, gnd_xy[1] - 2.4, x_gs + 2.4, y_gnd + 2.4)
        bar(self.tm2, gnd_xy[0] - 2.4, gnd_xy[1] - 2.4, x_gs + 2.4, y_gnd + 2.4)
        print(
            f"supply grid TM1/TM2 x {x0:.1f}..{x1:.1f} "
            f"sup {y_sup1:.1f}/{y_sup2:.1f} gnd {y_gnd:.1f}",
            flush=True)

    def _r_seg(self, ohms: float) -> tuple[float, float]:
        w = 0.5
        length = rhigh_l(ohms, w)
        if length < 10.0:
            w = round(10.0 * 1300.0 / ohms, 3)
            length = 10.0
        return w, length

    def _place_rchain(self, c, vs12, ohms, n, x, y, net_a, net_b, prefix):
        """Series rhigh segments. Returns the two ends, the bbox and spice."""
        each = ohms / float(n)
        w, length = self._r_seg(each)
        ends = []
        boxes = []
        spice = []
        nodes = [net_a] + [f"{prefix}_{i}" for i in range(1, n)] + [net_b]
        pitch = 3.2
        for i in range(n):
            cid = self.pcell("rhigh", {
                "R": f"{each:g}", "w": f"{w:g}u", "l": f"{length:g}u",
                "b": 0, "Calculate": "R", "guardRingType": "none",
            })
            bb, t = self.place(c, cid, x + i * pitch, y)
            bot, top = self._r_terms(cid, t)
            xb = q(0.5 * (bot.left + bot.right))
            yb = q(0.5 * (bot.bottom + bot.top))
            xt = q(0.5 * (top.left + top.right))
            yt = q(0.5 * (top.bottom + top.top))
            self._via12(c, vs12, xb, yb)
            self._via12(c, vs12, xt, yt)
            boxes.append(bb)
            spice.append(
                f"R{prefix}_{i} {nodes[i]} {nodes[i + 1]} gnd rhigh "
                f"w={w:g}u l={length:g}u ps=0u b=0 m=1")
            if i == 0:
                ends.append((xb, yb))
            if i:
                px, py = prev_top
                # Drop between the resistors. A vertical on the previous
                # terminal x runs the length of that resistor and shorts it.
                xm = q(0.5 * (px + xb))
                self.box_m2(c, min(px, xm) - 0.2, py - 0.2,
                            max(px, xm) + 0.2, py + 0.2)
                self.box_m2(c, xm - 0.2, min(py, yb) - 0.2,
                            xm + 0.2, max(py, yb) + 0.2)
                self.box_m2(c, min(xm, xb) - 0.2, yb - 0.2,
                            max(xm, xb) + 0.2, yb + 0.2)
            prev_top = (xt, yt)
            if i == n - 1:
                ends.append((xt, yt))
        bb = boxes[0]
        for b in boxes[1:]:
            bb = bb + b
        return ends[0], ends[1], bb, spice

    def _place_servo(self, c, vs12, vs23, y_g, y_vgld, y_vrep, x_vw, h_ml,
                     gx_ml2, y0):
        """Place the drain servo north of the MIM row and wire it."""
        nog = {"guardRingType": "none"}
        mt = self.pcell("nmos", {"w": "0.5u", "l": "4u", "ng": 1, "m": 1, **nog})
        mn_s = self.pcell("nmos", {"w": "4u", "l": "1u", "ng": 1, "m": 1, **nog})
        mn_r = self.pcell("nmos", {"w": "4u", "l": "1u", "ng": 1, "m": 1, **nog})
        mp_s = self.pcell("pmos", {"w": "4u", "l": "1u", "ng": 1, "m": 1, **nog})
        mp_r = self.pcell("pmos", {"w": "4u", "l": "1u", "ng": 1, "m": 1, **nog})
        x = 40.0
        bb_mt, t_mt = self.place(c, mt, x, y0)
        bb_ns, t_ns = self.place(c, mn_s, bb_mt.right + 8.0, y0)
        bb_nr, t_nr = self.place(c, mn_r, bb_ns.right + 8.0, y0)
        bb_pr, t_pr = self.place(c, mp_r, bb_nr.right + 10.0, y0 + 6.0)
        bb_ps, t_ps = self.place(c, mp_s, bb_pr.right + 10.0, y0 + 6.0)
        h_mt = self._nmos_hooks(c, vs12, mt, t_mt)
        h_ns = self._nmos_hooks(c, vs12, mn_s, t_ns)
        h_nr = self._nmos_hooks(c, vs12, mn_r, t_nr)
        h_pr = self._pmos_hooks(c, vs12, mp_r, t_pr)
        h_ps = self._pmos_hooks(c, vs12, mp_s, t_ps)
        for h in (h_mt, h_ns, h_nr, h_pr, h_ps):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
        gates = {}
        for name, h, side, kind in (
            ("mt", h_mt, "west", "n"),
            ("ns", h_ns, "west", "n"),
            ("nr", h_nr, "west", "n"),
            ("pr", h_pr, "west", "p"),
            ("ps", h_ps, "west", "p"),
        ):
            gx, gy = self._gate_off_activ(
                c, h["gates"], h["at"], h["al"], h["ar"], side)
            self._via12(c, vs12, gx, gy)
            gates[name] = (q(gx), q(gy))
        ntap = self.pcell("ntap1", {"w": "1u", "l": "1u"})
        nwell = self.ly.layer(31, 0)
        taps = []
        for bb, hsrc in ((bb_pr, h_pr), (bb_ps, h_ps)):
            bb_t, t_t = self.place(c, ntap, bb.right + 2.2, bb.bottom)
            tx = q(0.5 * (bb_t.left + bb_t.right))
            ty = q(0.5 * (bb_t.bottom + bb_t.top))
            self._via12(c, vs12, tx, ty)
            c.shapes(nwell).insert(pya.DBox(
                bb.left - 0.4, bb.bottom - 0.4, bb_t.right + 0.4, bb.top + 0.4))
            self.box_m2(c, tx - 0.25, min(ty, hsrc["sy"]) - 0.25,
                        tx + 0.25, max(ty, hsrc["sy"]) + 0.25)
            self.box_m2(c, min(tx, hsrc["sx"]) - 0.25, hsrc["sy"] - 0.25,
                        max(tx, hsrc["sx"]) + 0.25, hsrc["sy"] + 0.25)
            taps.append(bb_t)

        y_r = q(max(bb_ps.top, bb_mt.top) + 8.0)
        a_sns, b_sns, bb_rs, sp_sns = self._place_rchain(
            c, vs12, 2.0e6, 20, 40.0, y_r, "drain", "vsns", "rsns")
        a_r1, b_r1, bb_r1, sp_r1 = self._place_rchain(
            c, vs12, 175e3, 5, bb_rs.right + 8.0, y_r, "vr_ana2", "vref", "rref1")
        a_r2, b_r2, bb_r2, sp_r2 = self._place_rchain(
            c, vs12, 425e3, 11, bb_r1.right + 8.0, y_r, "vref", "gnd", "rref2")
        a_rt, b_rt, bb_rt, sp_rt = self._place_rchain(
            c, vs12, 100e3, 3, bb_r2.right + 8.0, y_r, "vrep", "vgld", "rtrim")
        a_rg, b_rg, bb_rg, sp_rg = self._place_rchain(
            c, vs12, 20e3, 1, bb_rt.right + 8.0, y_r, "n_sns", "vgld", "rgdrv")
        self._srv_spice = sp_sns + sp_r1 + sp_r2 + sp_rt + sp_rg

        w_cs, l_cs = mim_wl(10.0)
        w_cg, l_cg = mim_wl(20.0)
        cs = self.pcell("rfcmim", {"w": w_cs, "l": l_cs, "wfeed": "5.0u"})
        cg = self.pcell("rfcmim", {"w": w_cg, "l": l_cg, "wfeed": "5.0u"})
        # Keep the capacitors west of the vr column at x 345.75. That
        # column now rises to the north strap.
        # The MIM Metal1 plate must clear the tallest resistor terminal.
        # RSNS ends near y 309, and a plate that starts at y 295 shorts it.
        y_mim = q(max(bb_rs.top, bb_r1.top, bb_r2.top, bb_rt.top, bb_rg.top) + 16.0)
        bb_cs, t_cs = self.place(c, cs, 40.0, y_mim)
        bb_cg, t_cg = self.place(c, cg, bb_cs.right + 12.0, y_mim)
        p_cs = self._mim_pins(cs, t_cs)
        p_cgm = self._mim_pins(cg, t_cg)

        def m2(x0, y0_, x1, y1_):
            # Manhattan L. A filled box between the ends shorts every net
            # inside the rectangle.
            h = 0.22
            x0, y0_, x1, y1_ = q(x0), q(y0_), q(x1), q(y1_)
            if abs(x0 - x1) < 0.05 and abs(y0_ - y1_) < 0.05:
                self.box_m2(c, x0 - h, y0_ - h, x0 + h, y0_ + h)
                return
            if abs(y0_ - y1_) < 0.05 or abs(x0 - x1) < 0.05:
                self.box_m2(c, min(x0, x1) - h, min(y0_, y1_) - h,
                            max(x0, x1) + h, max(y0_, y1_) + h)
                return
            self.box_m2(c, min(x0, x1) - h, y0_ - h, max(x0, x1) + h, y0_ + h)
            self.box_m2(c, x1 - h, min(y0_, y1_) - h, x1 + h, max(y0_, y1_) + h)

        def rise(x, y, yt):
            m2(x, y, x, yt)
            return yt

        # Local servo ties. A Metal2 drop that crosses another Metal2 bus
        # shorts the supply into the servo and then into ground. Each pin
        # leaves on Metal3 and the bus itself is Metal4, so a drop can
        # cross every other bus.
        def m3(x0, y0_, x1, y1_):
            h = 0.22
            self.box_m3(c, min(x0, x1) - h, min(y0_, y1_) - h,
                        max(x0, x1) + h, max(y0_, y1_) + h)

        def m4(x0, y0_, x1, y1_):
            h = 0.25
            self.box_m4(c, min(x0, x1) - h, min(y0_, y1_) - h,
                        max(x0, x1) + h, max(y0_, y1_) + h)

        vs34 = self.pcell("via_stack", {
            "b_layer": "Metal3", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })

        def drop_to_bus(x, y_pin, y_bus):
            self.place(c, vs23, x, y_pin)
            m3(x, y_pin, x, y_bus)
            self.place(c, vs34, x, y_bus)

        def bus_m4(xs, y):
            m4(min(xs), y, max(xs), y)

        y_tail = q(y0 - 3.0)
        for hx, hy in ((h_mt["dx"], h_mt["dy"]), (h_ns["sx"], h_ns["sy"]),
                       (h_nr["sx"], h_nr["sy"])):
            drop_to_bus(hx, hy, y_tail)
        bus_m4((h_mt["dx"], h_ns["sx"], h_nr["sx"]), y_tail)

        y_nsns = q(y0 - 5.0)
        for hx, hy in ((h_ns["dx"], h_ns["dy"]), (h_ps["dx"], h_ps["dy"]),
                       (a_rg[0], a_rg[1])):
            drop_to_bus(hx, hy, y_nsns)
        bus_m4((h_ns["dx"], h_ps["dx"], a_rg[0]), y_nsns)

        y_nref = q(y0 - 7.0)
        for hx, hy in ((h_nr["dx"], h_nr["dy"]), (h_pr["dx"], h_pr["dy"]),
                       gates["pr"], gates["ps"]):
            drop_to_bus(hx, hy, y_nref)
        bus_m4((h_nr["dx"], h_pr["dx"], gates["pr"][0], gates["ps"][0]), y_nref)

        y_vr_loc = q(y0 - 9.0)
        for hx, hy in ((h_pr["sx"], h_pr["sy"]), (h_ps["sx"], h_ps["sy"]),
                       (a_r1[0], a_r1[1])):
            drop_to_bus(hx, hy, y_vr_loc)
        bus_m4((h_pr["sx"], h_ps["sx"], a_r1[0]), y_vr_loc)

        y_g_loc = q(y0 - 11.0)
        for hx, hy in ((h_mt["sx"], h_mt["sy"]), (b_r2[0], b_r2[1])):
            drop_to_bus(hx, hy, y_g_loc)
        if max(h_mt["sx"], b_r2[0]) > 330.0:
            raise RuntimeError("servo ground bar reaches the vr column")
        bus_m4((h_mt["sx"], b_r2[0]), y_g_loc)

        y_vref = q(gates["ns"][1])
        drop_to_bus(b_r1[0], b_r1[1], y_vref)
        drop_to_bus(a_r2[0], a_r2[1], y_vref)
        drop_to_bus(gates["ns"][0], gates["ns"][1], y_vref)
        bus_m4((b_r1[0], a_r2[0], gates["ns"][0]), y_vref)

        # Both NMOS gates sit on one y. Keep the sense bus off the
        # reference bus.
        y_vsns = q(gates["nr"][1] - 1.4)
        drop_to_bus(b_sns[0], b_sns[1], y_vsns)
        drop_to_bus(gates["nr"][0], gates["nr"][1], y_vsns)
        bus_m4((b_sns[0], gates["nr"][0]), y_vsns)

        y_vg_loc = q(y0 - 8.0)
        # rgdrv is one segment, so both ends share an x. Jog the vgld end
        # sideways before the drop, otherwise the two Metal3 drops overlap.
        x_rg_jog = q(b_rg[0] + 2.4)
        self.place(c, vs23, b_rg[0], b_rg[1])
        m3(b_rg[0], b_rg[1], x_rg_jog, b_rg[1])
        m3(x_rg_jog, b_rg[1], x_rg_jog, y_vg_loc)
        self.place(c, vs34, x_rg_jog, y_vg_loc)
        drop_to_bus(b_rt[0], b_rt[1], y_vg_loc)
        bus_m4((x_rg_jog, b_rt[0], b_rg[0]), y_vg_loc)

        # Columns west to east by rising landing y. A column starts at its
        # landing and rises. A landing horizontal starts at that column and
        # runs east, so it meets only columns whose landing is at or above
        # its own y. Those columns do not reach down through the horizontal.
        y_vr_land = q(h_ml["sy"])
        if not (y_vgld < y_vrep < 100.0 < y_vr_land):
            raise RuntimeError(
                f"servo landing order {y_vgld} {y_vrep} 100 {y_vr_land}")

        def escape(x_src, y_src, x_col, y_land, x_land, path):
            # path is the Metal3 polyline from the source to the rise top.
            # The westbound track is Metal4 so it can cross the other rises.
            y_up = q(y_mim + 130.0 + 1.5 * abs(x_col))
            self.place(c, vs23, x_src, y_src)
            pts = [(x_src, y_src)] + list(path) + [(path[-1][0], y_up)]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                m3(xa, ya, xb, yb)
            x_jog = path[-1][0]
            self.place(c, vs34, x_jog, y_up)
            m4(x_jog, y_up, x_col, y_up)
            self.place(c, vs34, x_col, y_up)
            m3(x_col, y_up, x_col, y_land)
            self.place(c, vs23, x_col, y_land)
            # The old gate-feed stub at x 79.55..80.05 crosses y 70..104.
            # Keep the Metal2 landing east of that stub, except the drain
            # sense, which lands on the riser west of x 72.
            # The gate column ends at x 81.75. A landing that starts at
            # x 82 leaves a 0.03 um Metal2 gap and fails M2.b.
            x_m2 = 72.0 if x_land < 72.0 else 82.30
            self.place(c, vs23, x_m2, y_land)
            m3(x_col, y_land, x_m2, y_land)
            m2(x_m2, y_land, x_land, y_land)
            return y_up

        # vgld and vr leave on the Metal4 bus. A Metal3 run at the bus y
        # would cross the capacitor ground drops.
        m4(b_rg[0], y_vg_loc, 150.0, y_vg_loc)
        self.place(c, vs34, 150.0, y_vg_loc)
        self.place(c, vs34, h_pr["sx"], y_vr_loc)
        # The replica resistor end sits on Metal3 at y 270. A Metal3 run
        # there crosses the capacitor ground drop at x 163. Leave on Metal4.
        # x 160 lands on an rref2 terminal. Rise between that chain and rtrim.
        x_vrep_up = 168.5
        self.place(c, vs23, a_rt[0], a_rt[1])
        self.place(c, vs34, a_rt[0], a_rt[1])
        m4(a_rt[0], a_rt[1], x_vrep_up, a_rt[1])
        self.place(c, vs34, x_vrep_up, a_rt[1])
        # Drain-sense and supply horizontals cross resistor drops near
        # y 290. Keep those horizontals on Metal4.
        self.place(c, vs23, a_sns[0], a_sns[1])
        m3(a_sns[0], a_sns[1], a_sns[0], 292.0)
        self.place(c, vs34, a_sns[0], 292.0)
        m4(a_sns[0], 292.0, 104.0, 292.0)
        self.place(c, vs34, 104.0, 292.0)
        m3(h_pr["sx"], y_vr_loc, h_pr["sx"], 290.0)
        self.place(c, vs34, h_pr["sx"], 290.0)
        m4(h_pr["sx"], 290.0, 110.0, 290.0)
        self.place(c, vs34, 110.0, 290.0)
        y_tops = [
            escape(150.0, y_vg_loc, -40.0, y_vgld, gx_ml2,
                   [(150.0, y_vg_loc)]),
            escape(x_vrep_up, a_rt[1], -37.0, y_vrep, x_vw,
                   [(x_vrep_up, a_rt[1])]),
            escape(104.0, 292.0, -34.0, 100.0, 60.0,
                   [(104.0, 292.0)]),
            escape(110.0, 290.0, -31.0, y_vr_land, h_ml["sx"],
                   [(110.0, 290.0)]),
        ]
        # Ground column stays west of the landing horizontals and ends on
        # the ring. Its top track sits above the signal tracks.
        y_up_g = q(max(y_tops) + 4.0)
        m4(h_mt["sx"], y_g_loc, 118.0, y_g_loc)
        self.place(c, vs34, 118.0, y_g_loc)
        m3(118.0, y_g_loc, 118.0, y_up_g)
        self.place(c, vs34, 118.0, y_up_g)
        m4(118.0, y_up_g, -46.0, y_up_g)
        self.place(c, vs34, -46.0, y_up_g)
        # Metal3 straps at y 29.6 and y 36.6 cross the core. Drop to Metal2
        # above them and finish the ground tie on Metal2.
        m3(-46.0, y_up_g, -46.0, 42.0)
        self.place(c, vs23, -46.0, 42.0)
        m2(-46.0, 42.0, -46.0, y_g)
        self._via12(c, vs12, -46.0, y_g)
        self._m1(c, -46.0, y_g, -46.0, y_g - 8.0)
        self._srv_escape_top = y_up_g

        # rfcmim PLUS is TopMetal1 and MINUS is Metal5. A Metal2 via on the
        # pin label does not reach either plate.
        vs2tm1 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        if not hasattr(self, "tm1") or self.tm1 is None:
            self.tm1 = self.ly.layer(126, 0)

        def mim_plus_drop(pins):
            px, py = pins["PLUS"]
            self.place(c, vs2tm1, px, py)
            c.shapes(self.tm1).insert(pya.DBox(px - 0.9, py - 0.9, px + 0.9, py + 0.9))
            return px, py

        cs_plus = mim_plus_drop(p_cs)
        cg_plus = mim_plus_drop(p_cgm)
        # Horizontal stays on Metal4 so it does not cross the ground drops.
        self.place(c, vs23, cs_plus[0], cs_plus[1])
        m3(cs_plus[0], cs_plus[1], cs_plus[0], b_sns[1])
        self.place(c, vs34, cs_plus[0], b_sns[1])
        m4(cs_plus[0], b_sns[1], b_sns[0], b_sns[1])
        self.place(c, vs34, b_sns[0], b_sns[1])
        self.place(c, vs23, cg_plus[0], cg_plus[1])
        m3(cg_plus[0], cg_plus[1], cg_plus[0], y_vg_loc)
        self.place(c, vs34, cg_plus[0], y_vg_loc)
        m4(cg_plus[0], y_vg_loc, b_rg[0], y_vg_loc)
        for pins in (p_cs, p_cgm):
            mx, my = pins["MINUS"]
            self.place(c, vs25, mx, my)
            # vs25 is a 2x2 Via2 array. A Via2 stack on the same point
            # sits in the array gap and fails V2.b. Leave the array on
            # Metal2 and drop to Metal3 beside it.
            x_drop = q(mx + 1.40)
            self.box_m2(c, mx - 0.20, my - 0.20, x_drop + 0.40, my + 0.20)
            self.place(c, vs23, x_drop, my)
            m3(x_drop, my, x_drop, y_g_loc)
            self.place(c, vs34, x_drop, y_g_loc)
            m4(x_drop, y_g_loc, h_mt["sx"], y_g_loc)
            self._m1(c, pins["TIE"][0], pins["TIE"][1],
                     pins["TIE"][0], pins["TIE"][1] - 2.0)
            self._via12(c, vs12, pins["TIE"][0], pins["TIE"][1] - 2.0)
            self.place(c, vs23, pins["TIE"][0], pins["TIE"][1] - 2.0)
            m3(pins["TIE"][0], pins["TIE"][1] - 2.0, pins["TIE"][0], y_g_loc)
            self.place(c, vs34, pins["TIE"][0], y_g_loc)
            m4(pins["TIE"][0], y_g_loc, h_mt["sx"], y_g_loc)

        vbias = gates["mt"]
        boxes = [bb_mt, bb_ns, bb_nr, bb_pr, bb_ps, bb_rs, bb_r1, bb_r2,
                 bb_rt, bb_rg, bb_cs, bb_cg] + taps
        bb = boxes[0]
        for b in boxes[1:]:
            bb = bb + b
        print(f"servo bbox {bb} vbias {vbias}", flush=True)
        return {"bbox": bb, "vbias": vbias}

    def _spice_servo(self) -> list[str]:
        w_cs, l_cs = mim_wl(10.0)
        w_cg, l_cg = mim_wl(20.0)
        lines = list(getattr(self, "_srv_spice", []))
        lines += [
            f"Ccsns vsns gnd gnd rfcmim w={w_cs} l={l_cs} wfeed=5u m=1",
            f"Ccgate vgld gnd gnd rfcmim w={w_cg} l={l_cg} wfeed=5u m=1",
            "Mmt tail_s vbias gnd gnd sg13_lv_nmos w=0.5u l=4u ng=1 m=1",
            "Mmns n_sns vref tail_s gnd sg13_lv_nmos w=4u l=1u ng=1 m=1",
            "Mmnr n_ref vsns tail_s gnd sg13_lv_nmos w=4u l=1u ng=1 m=1",
            "Mmps n_sns n_ref vr_ana2 vr_ana2 sg13_lv_pmos w=4u l=1u ng=1 m=1",
            "Mmpr n_ref n_ref vr_ana2 vr_ana2 sg13_lv_pmos w=4u l=1u ng=1 m=1",
        ]
        return lines

    def _spice_core(self) -> str:
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        w_cv, l_cv = mim_wl(20.0)
        return "\n".join([
            "* rx_lna_core — cascode + Ls + MIMs + PMOS load + DC servo P3.9j",
            ".subckt rx_lna_core rf_in att_in gate vcas vr_ana2 gnd vbias",
            f"Mms cas gate src gnd sg13_lv_nmos w={W_IN:g}u l={L_MOS:g}u "
            f"ng={NG} m=1",
            f"Mmc drain vcas cas gnd sg13_lv_nmos w={W_CAS:g}u l={L_MOS:g}u "
            f"ng={NG} m=1",
            f"Mmload drain vgld vr_ana2 vr_ana2 sg13_lv_pmos "
            f"w={W_LOAD_HALF:g}u l={L_LOAD:g}u ng={NG_LOAD_HALF} m=1",
            f"Mmload2 drain vgld vr_ana2 vr_ana2 sg13_lv_pmos "
            f"w={W_LOAD_HALF:g}u l={L_LOAD:g}u ng={NG_LOAD_HALF} m=1",
            f"Mmrep vrep vrep vr_ana2 vr_ana2 sg13_lv_pmos w={W_REP:g}u "
            f"l={L_LOAD:g}u ng={NG_REP_DRAW} m=1",
            f"Mms_r cas_r gate gnd gnd sg13_lv_nmos w={W_STK:g}u "
            f"l={L_MOS:g}u ng={NG_STK} m=1",
            f"Mmc_r vrep vcas cas_r gnd sg13_lv_nmos w={W_STK:g}u "
            f"l={L_MOS:g}u ng={NG_STK} m=1",
            "Xls src gnd gnd inductor3 w=2u s=2.1u d=60u nr_r=4",
            f"Ccg rf_in gate gnd rfcmim w={w_cg} l={l_cg} wfeed=5u m=1",
            f"Ccex gate src gnd rfcmim w={w_cx} l={l_cx} wfeed=5u m=1",
            f"Ccout drain att_in gnd rfcmim w={w_co} l={l_co} wfeed=5u m=1",
            f"Cvcas vcas gnd gnd rfcmim w={w_cv} l={l_cv} wfeed=5u m=1",
            f"Cvrep vrep gnd gnd rfcmim w={w_cv} l={l_cv} wfeed=5u m=1",
            *self._spice_servo(),
            ".ends",
            "",
            ".subckt inductor3 LA LC LB",
            ".ends",
            "",
        ])


class JoinLeaf(_RouteLeaf):
    """Compact join: 2 um gaps, shared rings, short M2 pin stubs [P3.8l].

    Parent metal lands on M2 face pins only. No M1 lip. Cont-M3 merges
    are real shorts and are not waived.
    """

    PORTS = ["rf_in", "rf_out", "vr_ana2", "iref", "vcas", "g0", "g1", "gnd"]
    M2W = 0.50
    STREET = 2.0

    def _pad(self, c, x, y, r=0.35):
        self.box_m2(c, x - r, y - r, x + r, y + r)

    def _m2_seg(self, c, x0, y0, x1, y1):
        h = 0.5 * self.M2W
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        self._pad(c, x0, y0)
        self._pad(c, x1, y1)
        if abs(x0 - x1) < 0.05 and abs(y0 - y1) < 0.05:
            return
        if abs(x0 - x1) < 0.05:
            self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
            return
        if abs(y0 - y1) < 0.05:
            self.box_m2(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
            return
        self.box_m2(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
        self.box_m2(c, x1 - h, min(y0, y1) - h, x1 + h, max(y0, y1) + h)

    def _m3_bridge(self, c, vs23, x0, y0, x1, y1):
        """M3 span; Via2 only at the two M2 face pads."""
        for x, y in ((x0, y0), (x1, y1)):
            self._pad(c, x, y, 0.40)
            self.place(c, vs23, x, y)
        self._m3_manh(c, x0, y0, x1, y1)

    def _m3_manh(self, c, x0, y0, x1, y1, h=0.25):
        """Manhattan M3. No via. Horizontal first, then vertical."""
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        if abs(x0 - x1) >= 0.05:
            self.box_m3(c, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
        if abs(y0 - y1) >= 0.05:
            self.box_m3(c, x1 - h, min(y0, y1) - h, x1 + h, max(y0, y1) + h)

    def _via2_on_m2(self, c, vs23, x, y):
        """Drop M2 to M3 on a leaf face pin that has M2 only."""
        self._pad(c, x, y, 0.40)
        self.place(c, vs23, x, y)

    def build(self, areas: dict) -> tuple[str, float]:
        self._out = OUT
        self._init_route()
        for name in ("rx_lna_bias", "rx_lna_core", "rx_lna_att"):
            path = os.path.join(OUT, f"{name}.gds")
            if not os.path.isfile(path):
                raise RuntimeError(f"missing {path}")
            self.ly.read(path)

        cell_bias = self.ly.cell("rx_lna_bias")
        cell_core = self.ly.cell("rx_lna_core")
        cell_att = self.ly.cell("rx_lna_att")
        if cell_bias is None or cell_core is None or cell_att is None:
            raise RuntimeError("leaf cells missing after GDS read")

        c = self.ly.create_cell("rx_lna")
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })

        bb_b = cell_bias.bbox().to_dtype(self.ly.dbu)
        bb_c = cell_core.bbox().to_dtype(self.ly.dbu)
        bb_a = cell_att.bbox().to_dtype(self.ly.dbu)
        pins_b = self._load_pins("rx_lna_bias")
        pins_c = self._load_pins("rx_lna_core")
        pins_a = self._load_pins("rx_lna_att")

        # Core origin; att east, att_in Y aligned; bias in NE pocket.
        # 4 um core-att gap holds two M3 columns for g0/g1 [P3.8l].
        gap_ca = 4.0
        dx_c, dy_c = -bb_c.left, -bb_c.bottom
        core_att_y = pins_c["att_in"][1] + dy_c
        dy_a = core_att_y - pins_a["att_in"][1]
        dx_a = (bb_c.right + dx_c) + gap_ca - bb_a.left
        att_top = bb_a.top + dy_a
        dy_b = att_top + self.STREET - bb_b.bottom
        dx_b = (bb_c.right + dx_c) + gap_ca - bb_b.left

        t_b = pya.DCplxTrans(1.0, 0.0, False, dx_b, dy_b)
        t_c = pya.DCplxTrans(1.0, 0.0, False, dx_c, dy_c)
        t_a = pya.DCplxTrans(1.0, 0.0, False, dx_a, dy_a)
        c.insert(pya.DCellInstArray(cell_bias.cell_index(), t_b))
        c.insert(pya.DCellInstArray(cell_core.cell_index(), t_c))
        c.insert(pya.DCellInstArray(cell_att.cell_index(), t_a))

        def at(pins, dx, dy, name):
            x, y = pins[name]
            return q(x + dx), q(y + dy)

        def tbbox(bb, dx, dy):
            return (
                q(bb.left + dx), q(bb.bottom + dy),
                q(bb.right + dx), q(bb.top + dy),
            )

        box_b = tbbox(bb_b, dx_b, dy_b)
        box_c = tbbox(bb_c, dx_c, dy_c)
        box_a = tbbox(bb_a, dx_a, dy_a)

        # Shared p+ bars in the 2 um streets (child cell, parent stays M2/M3).
        ring = self.ly.create_cell("rx_lna_ptap")
        # core east ring ~2.3 um inside bbox; overlap bar onto the ring.
        self.ptap_bar(
            ring,
            box_c[2] - 3.0, max(box_c[1], box_a[1]) + 4.0,
            box_a[0] + 1.0, min(box_c[3], box_a[3]) - 4.0,
        )
        # bias ring (bias leaf has no own ring)
        gap, rw = 1.0, 0.8
        self.ptap_bar(ring, box_b[0] - gap - rw, box_b[1] - gap - rw,
                      box_b[2] + gap + rw, box_b[1] - gap)
        self.ptap_bar(ring, box_b[0] - gap - rw, box_b[3] + gap,
                      box_b[2] + gap + rw, box_b[3] + gap + rw)
        self.ptap_bar(ring, box_b[0] - gap - rw, box_b[1] - gap,
                      box_b[0] - gap, box_b[3] + gap)
        self.ptap_bar(ring, box_b[2] + gap, box_b[1] - gap,
                      box_b[2] + gap + rw, box_b[3] + gap)
        c.insert(pya.CellInstArray(ring.cell_index(), pya.Trans(pya.Trans.R0, 0, 0)))

        # Internal joins. Face pins only. M3 where a straight M2 would cross.
        p_att_c = at(pins_c, dx_c, dy_c, "att_in")
        p_att_a = at(pins_a, dx_a, dy_a, "att_in")
        # Wide att_in join. The 0.50 um stub was 126 ohm to the Cout plate.
        h_att = 1.0
        self.box_m2(
            c,
            min(p_att_c[0], p_att_a[0]) - h_att,
            p_att_c[1] - h_att,
            max(p_att_c[0], p_att_a[0]) + h_att,
            p_att_c[1] + h_att,
        )

        # gate on M2 above the core. vr/iref rise on M3 and may cross it.
        p_g_b = at(pins_b, dx_b, dy_b, "gate")
        p_g_c = at(pins_c, dx_c, dy_c, "gate")
        y_n = q(max(box_c[3], box_b[3], box_a[3]) + 4.0)
        x_w = q(box_c[0] - 4.0)
        self._m2_seg(c, p_g_b[0], p_g_b[1], p_g_b[0], y_n)
        self._m2_seg(c, p_g_b[0], y_n, x_w, y_n)
        self._m2_seg(c, x_w, y_n, x_w, p_g_c[1])
        self._m2_seg(c, x_w, p_g_c[1], p_g_c[0], p_g_c[1])

        # vbias: the core is taller than the attenuator, so an M3 run at
        # the pin height crosses the g0/g1 columns. Rise on the core west
        # edge and cross on Metal4 above those columns.
        p_vb_b = at(pins_b, dx_b, dy_b, "vbias")
        p_vb_c = at(pins_c, dx_c, dy_c, "vbias")
        vs34 = self.pcell("via_stack", {
            "b_layer": "Metal3", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        y_vb = 330.0
        self._via2_on_m2(c, vs23, p_vb_c[0], p_vb_c[1])
        self._m3_manh(c, p_vb_c[0], p_vb_c[1], p_vb_c[0], y_vb)
        self.place(c, vs34, p_vb_c[0], y_vb)
        self.box_m4(c, p_vb_c[0] - 0.4, y_vb - 0.4, p_vb_b[0] + 0.4, y_vb + 0.4)
        self.box_m4(c, p_vb_b[0] - 0.4, min(y_vb, p_vb_b[1]) - 0.4,
                    p_vb_b[0] + 0.4, max(y_vb, p_vb_b[1]) + 0.4)
        self.place(c, vs24, p_vb_b[0], p_vb_b[1])

        # vr: core north pin and att east pin, M3 on the north corridor.
        p_vr_c = at(pins_c, dx_c, dy_c, "vr_ana2")
        p_vr_a = at(pins_a, dx_a, dy_a, "vr_ana2")
        y_vr = q(y_n + 3.0)
        x_e = q(max(box_a[2], box_b[2]) + 3.0)
        x_bg = x_e
        self._via2_on_m2(c, vs23, p_vr_c[0], p_vr_c[1])
        # att vr face already has Via2/M3
        self._m3_manh(c, p_vr_c[0], p_vr_c[1], p_vr_c[0], y_vr)
        self._m3_manh(c, p_vr_a[0], p_vr_a[1], x_e, p_vr_a[1])
        self._m3_manh(c, x_e, p_vr_a[1], x_e, y_vr)
        self._m3_manh(c, x_e, y_vr, p_vr_c[0], y_vr)

        # gnd: south corridor on M2
        p_gd_b = at(pins_b, dx_b, dy_b, "gnd")
        p_gd_c = at(pins_c, dx_c, dy_c, "gnd")
        p_gd_a = at(pins_a, dx_a, dy_a, "gnd")
        y_s = q(min(box_c[1], box_a[1], box_b[1]) - 4.0)
        # Bias sits on the attenuator. A straight M2 drop from bias gnd
        # runs 0.08 um from att-inv M2 (M2.b). Take bias gnd east of att.
        for px, py in (p_gd_c, p_gd_a):
            self._m2_seg(c, px, py, px, y_s)
        # vr leaves att on M3 at the east edge. Bias gnd crosses that
        # strap on M2, then drops south outside the vr column.
        x_bg = q(box_a[2] + 1.3)
        x_out = q(box_a[2] + 6.5)
        y_bg = q(box_b[3] + 2.0)
        self._via2_on_m2(c, vs23, p_gd_b[0], p_gd_b[1])
        self._m3_manh(c, p_gd_b[0], p_gd_b[1], p_gd_b[0], y_bg)
        self._m3_manh(c, p_gd_b[0], y_bg, x_bg, y_bg)
        self._via2_on_m2(c, vs23, x_bg, y_bg)
        self._m2_seg(c, x_bg, y_bg, x_out, y_bg)
        self._via2_on_m2(c, vs23, x_out, y_bg)
        self._m3_manh(c, x_out, y_bg, x_out, y_s)
        self._via2_on_m2(c, vs23, x_out, y_s)
        xs = [p_gd_c[0], p_gd_a[0], x_out]
        self._m2_seg(c, min(xs), y_s, max(xs), y_s)
        x_bg = x_out

        # g0/g1: att west pins down the core-att gap on separate M3 columns.
        p_g0 = at(pins_a, dx_a, dy_a, "g0")
        p_g1 = at(pins_a, dx_a, dy_a, "g1")
        x_g0 = q(box_a[0] - 1.2)
        x_g1 = q(box_a[0] - 2.6)
        self._m3_manh(c, p_g0[0], p_g0[1], x_g0, p_g0[1])
        self._m3_manh(c, x_g0, p_g0[1], x_g0, y_s)
        self._m3_manh(c, p_g1[0], p_g1[1], x_g1, p_g1[1])
        self._m3_manh(c, x_g1, p_g1[1], x_g1, y_s)

        # iref: bias west pin, up beside the bias, then west on Metal4
        # below the vr Metal3 and Metal4 straps. A rise to the core top
        # crosses the vr Metal3 strap at pin+7.15 um and shorts iref to vr.
        p_ir = at(pins_b, dx_b, dy_b, "iref")
        x_ir = q(box_b[0] - 3.6)
        y_jog = q(p_vr_c[1] - 8.0)
        # The vr Metal4 strap is 6 um wide. A via 4 um west of the pin
        # lands on that strap and shorts iref to vr.
        x_safe = q(p_vr_c[0] - 10.0)
        self._via2_on_m2(c, vs23, p_ir[0], p_ir[1])
        self._m3_manh(c, p_ir[0], p_ir[1], x_ir, p_ir[1])
        self._m3_manh(c, x_ir, p_ir[1], x_ir, y_jog)
        self.place(c, vs34, x_ir, y_jog)
        self.box_m4(c, x_safe - 0.4, y_jog - 0.4, x_ir + 0.4, y_jog + 0.4)
        self.place(c, vs34, x_safe, y_jog)

        # Top-level face pins just outside the cluster (no M1 lip).
        cl = min(box_b[0], box_c[0], box_a[0])
        cr = max(box_b[2], box_c[2], box_a[2], x_e, x_bg)
        ct = max(box_b[3], box_c[3], box_a[3])
        pin_w, pin_e = q(cl - 2.0), q(cr + 2.0)
        # TM1 gate strap at y_n+12, TM1 vr strap at y_n+24 [P3.8m]
        # Gate TM1 jogs above the vr strap so the vr riser does not cross it.
        # vr TM1 crosses above the gate bridge; pin_n clears both [P3.8m]
        pin_n, pin_s = q(max(ct, y_n + 56.0) + 8.0), q(y_s - 2.0)

        # rf_in / vcas: short M2 west, 3 um so the join stub stays under 1 ohm
        for name in ("rf_in", "vcas"):
            src = at(pins_c, dx_c, dy_c, name)
            self.pin_m2(c, pin_w, src[1], name)
            self.faces[name] = (pin_w, src[1])
            self.box_m2(
                c, min(pin_w, src[0]) - 1.5, src[1] - 2.2,
                max(pin_w, src[0]) + 1.5, src[1] + 2.2)

        # rf_out: short M2 east, clear of the vr east strap
        src = at(pins_a, dx_a, dy_a, "rf_out")
        self.pin_m2(c, pin_e, src[1], "rf_out")
        self.faces["rf_out"] = (pin_e, src[1])
        self._m2_seg(c, src[0], src[1], pin_e, src[1])

        # g0/g1 south pins, dropped from the M3 columns
        for name, xx in (("g0", x_g0), ("g1", x_g1)):
            self.pin_m2(c, xx, pin_s, name)
            self.faces[name] = (xx, pin_s)
            self._via2_on_m2(c, vs23, xx, pin_s)
            self._m3_manh(c, xx, y_s, xx, pin_s)

        # iref north pin, west of vr
        self.pin_m2(c, x_safe, pin_n, "iref")
        self.faces["iref"] = (x_safe, pin_n)
        self._via2_on_m2(c, vs23, x_safe, pin_n)
        self._m3_manh(c, x_safe, y_jog, x_safe, pin_n)

        # vr / gnd
        self.pin_m2(c, p_vr_c[0], pin_n, "vr_ana2")
        self.faces["vr_ana2"] = (p_vr_c[0], pin_n)
        self._via2_on_m2(c, vs23, p_vr_c[0], pin_n)
        self._m3_manh(c, p_vr_c[0], y_vr, p_vr_c[0], pin_n)

        self.pin_m2(c, p_gd_c[0], pin_s, "gnd")
        self.faces["gnd"] = (p_gd_c[0], pin_s)
        self._m2_seg(c, p_gd_c[0], y_s, p_gd_c[0], pin_s)

        # Join vr and gate on TM1 so the parent feed stays a few ohms [P3.8m]
        vs2tm1w = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 8, "vn_rows": 4,
            "vt1_columns": 4, "vt1_rows": 2,
        })
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 8, "vn_rows": 4,
        })
        y_g_tm = q(y_n + 16.0)
        y_g_hi = q(y_n + 40.0)
        y_vr_hi = q(y_n + 56.0)
        x_gap_l = q(p_vr_c[0] - 12.0)
        x_gap_r = q(p_vr_c[0] + 12.0)
        # vr on M4: crosses the gate TM1 bridge without a short [P3.8m]
        # Array sits 3 um off each face pin. The pin already has a Via2,
        # and a coincident array fails V2.b.
        for vx, vy, sy in (
            (p_vr_c[0], p_vr_c[1], 3.0),
            (p_vr_a[0], p_vr_a[1], 3.0),
            (p_vr_c[0], pin_n, -3.0),
        ):
            self.place(c, vs24, vx, vy + sy)
            self.box_m2(c, vx - 0.4, min(vy, vy + sy) - 0.4,
                        vx + 0.4, max(vy, vy + sy) + 0.4)
        self._strap_m4(c, [
            (p_vr_c[0], p_vr_c[1]), (p_vr_c[0], y_vr_hi),
            (p_vr_a[0], y_vr_hi), (p_vr_a[0], p_vr_a[1]),
        ], 6.0)
        self._strap_m4(c, [
            (p_vr_c[0], y_vr_hi), (p_vr_c[0], pin_n),
        ], 6.0)
        # Widen the M3 vr column and the feed to the attenuator [P3.8m].
        self.box_m3(c, p_vr_c[0] - 2.0, p_vr_c[1], p_vr_c[0] + 2.0, pin_n)
        y_vr_m3 = q(p_vr_c[1] + 7.15)
        # Stop west of the att vr column. The bias-gnd M3 ends at
        # att.x2+1.3, and a strap to p_vr_a crosses that net [P3.8m].
        self.box_m3(c, p_vr_c[0] - 2.0, y_vr_m3, p_vr_a[0] - 3.0, y_vr_m3 + 4.09)
        # East of the att vr column, clear of the gnd drop at att.x2+6.5.
        self.box_m3(c, p_vr_a[0] + 3.6, p_vr_a[1], p_vr_a[0] + 5.6, y_vr_m3 + 4.09)
        # The core gate pin is 1.1 um inside the west edge. An 8x4 stack
        # on that pin reaches the ground column and the vbias Metal3.
        # Place both gate stacks on the Metal2 gate route, west of the pin.
        x_g_c = q(p_g_c[0] - 4.0)
        x_g_b = q(p_g_b[0] - 3.1)
        self.box_m2(c, x_g_c - 0.4, p_g_c[1] - 0.4, p_g_c[0] + 0.4, p_g_c[1] + 0.4)
        self.box_m2(c, x_g_b - 0.4, p_g_b[1] - 0.4, p_g_b[0] + 0.4, p_g_b[1] + 0.4)
        self.place(c, vs2tm1w, x_g_b, p_g_b[1])
        self.place(c, vs2tm1w, x_g_c, p_g_c[1])
        self._strap_tm1(c, [
            (x_g_c, p_g_c[1]), (x_g_c, y_g_tm), (x_gap_l, y_g_tm),
            (x_gap_l, y_g_hi), (x_gap_r, y_g_hi), (x_gap_r, y_g_tm),
            (x_g_b, y_g_tm), (x_g_b, p_g_b[1]),
        ], 6.0)
        # The bias stack ends at x 4.00 and the core stack starts at x 7.00.
        # Without this bridge the gate drops to Metal2 and climbs again.
        # One TopVia1 cut is 2.2 ohm.
        self._init_route()
        c.shapes(self.tm1).insert(pya.DBox(3.60, 121.20, 7.40, 123.30))

        gds, area = self._write("rx_lna", c, area_note="joined")
        open(os.path.join(OUT, "rx_lna.spice"), "w").write(self._spice_join())
        gds_lvs = os.path.join(OUT, "rx_lna_lvs.gds")
        self._write_join_lvs(gds, gds_lvs)
        areas["joined"] = area
        return gds, area

    def _write_join_lvs(self, gds_in: str, gds_out: str) -> None:
        """Strip inductor + child pin texts for flatten extract [P3.8k]."""
        ly = pya.Layout()
        ly.read(gds_in)
        for cell in ly.each_cell():
            for inst in list(cell.each_inst()):
                if "inductor3" in (inst.cell.name or ""):
                    cell.erase(inst)
        kill_ind = {"LA", "LB", "LC", "inductor3"}
        kill_pins = {
            "rin", "out", "ga", "gb", "g0b", "g1b", "mid00", "mid01",
            "mid10", "mid11", "n6", "n12", "n24", "vbias", "gate",
            "att_in", "rf_in", "rf_out", "iref", "vcas", "g0", "g1",
            "vr_ana2", "gnd",
        }
        for cell in ly.each_cell():
            keep_top = cell.name == "rx_lna"
            for li in ly.layer_indexes():
                info = ly.get_info(li)
                if info.datatype != 25 and info.layer != 63 and "IND" not in (
                        info.name or ""):
                    continue
                to_del = []
                for s in cell.shapes(li).each():
                    if s.is_text() and s.text.string in kill_ind:
                        to_del.append(s)
                    elif (
                        s.is_text()
                        and not keep_top
                        and s.text.string in kill_pins
                    ):
                        to_del.append(s)
                    elif info.datatype == 2 and "IND" in (info.name or ""):
                        to_del.append(s)
                for s in to_del:
                    cell.shapes(li).erase(s)
        ly.write(gds_out)
        print(f"wrote LVS gds {gds_out} (inductor + child pins stripped)", flush=True)

    def _spice_join(self) -> str:
        return "\n".join([
            "* rx_lna — P3.8l compact joined bias/core/att [GDS]",
            ".subckt rx_lna rf_in rf_out vr_ana2 iref vcas g0 g1 gnd",
            "Xbias iref vbias gate gnd rx_lna_bias",
            "Xcore rf_in att_in gate vcas vr_ana2 gnd vbias rx_lna_core",
            "Xatt att_in rf_out g0 g1 vr_ana2 gnd rx_lna_att",
            ".ends",
            "",
            open(os.path.join(OUT, "rx_lna_bias.spice")).read(),
            open(os.path.join(OUT, "rx_lna_core.spice")).read(),
            open(os.path.join(OUT, "rx_lna_att.spice")).read(),
        ])



def main() -> int:
    print("=== rx_lna_bias ===", flush=True)
    b = BiasLeaf()
    gds_b, a_b = b.build()
    print("=== rx_lna_core ===", flush=True)
    # Fresh layout context for core
    core = CoreLeaf()
    gds_c, a_c = core.build()
    print("=== rx_lna_att ===", flush=True)
    # The signed-off attenuator is the hierarchical tile. AttLeaf rebuilds
    # the older flat cell and breaks join LVS.
    att_spice = os.path.join(OUT, "rx_lna_att.spice")
    att_gds = os.path.join(OUT, "rx_lna_att.gds")
    hier = os.path.isfile(att_spice) and "hierarchical" in open(att_spice).read()
    if hier:
        if not os.path.isfile(att_gds):
            gz = att_gds + ".gz"
            if not os.path.isfile(gz):
                raise RuntimeError("hierarchical rx_lna_att GDS missing")
            with gzip.open(gz, "rb") as fh, open(att_gds, "wb") as out:
                out.write(fh.read())
        ly_a = pya.Layout()
        ly_a.read(att_gds)
        bb_a = ly_a.cell("rx_lna_att").bbox().to_dtype(ly_a.dbu)
        a_a = bb_a.width() * bb_a.height() * 1e-6
        print(f"keep hierarchical rx_lna_att area={a_a:.4f} mm2", flush=True)
    else:
        a = AttLeaf()
        gds_a, a_a = a.build()
    areas = {"bias": a_b, "core": a_c, "att": a_a}
    print("=== rx_lna join ===", flush=True)
    j = JoinLeaf()
    gds_j, a_j = j.build(areas)
    text = (
        "# P3.8d LNA leaves + join\n\n"
        "| Leaf | Area mm² | Tag |\n"
        "|---|---:|---|\n"
        f"| rx_lna_bias | {a_b:.4f} | GDS |\n"
        f"| rx_lna_core | {a_c:.4f} | GDS |\n"
        f"| rx_lna_att | {a_a:.4f} | GDS |\n"
        f"| rx_lna joined | {a_j:.4f} | GDS |\n"
        f"| budget | 0.12–0.18 | HAND |\n"
        f"| gate ≤0.18 | {'PASS' if a_j <= 0.18 else 'MISS'} | GDS |\n"
    )
    open(os.path.join(OUT, "summary_p38d_lna_leaves.txt"), "w").write(text)
    print(text, flush=True)
    return 0 if a_j <= 0.18 else 1


if __name__ == "__main__":
    raise SystemExit(main())
