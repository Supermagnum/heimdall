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
               ty: float | None = None):
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        if abs(x0 - x1) < 0.05 and abs(y0 - y1) < 0.05:
            return
        h = 0.5 * w
        if abs(x0 - x1) < 0.05:
            self.box_m2(c, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
            return
        if abs(y0 - y1) < 0.05:
            # M2 horizontal across a corridor shorts other nets' M2 verticals
            # (vr hub M2 crossed rf_in/vcas columns) — use M3 + Via2 [P3.8k]
            for x in (x0, x1):
                self.box_m2(c, x - max(h, 0.40), y0 - max(h, 0.40),
                            x + max(h, 0.40), y0 + max(h, 0.40))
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
                self.box_m2(c, min(x, xv) - h, y - h, max(x, xv) + h, y + h)
            self.box_m2(c, xv - h, min(y, ty) - h, xv + h, max(y, ty) + h)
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

    PORTS = ["rf_in", "att_in", "gate", "vcas", "vr_ana2", "gnd"]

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
        c = self.ly.create_cell("rx_lna_core")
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
        nog = {"guardRingType": "none"}
        ms = self.pcell("nmos", {
            "w": f"{W_IN:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        mc = self.pcell("nmos", {
            "w": f"{W_CAS:g}u", "l": f"{L_MOS:g}u", "ng": NG, "m": 1, **nog})
        # rppd l≈2.15 µm shorts both ends under Via12 — force ≥10 µm [P3.8f]
        rload = self.pcell("rppd", {
            "R": f"{RLOAD:g}", "w": "10.0u", "l": "10.0u",
            "b": 0, "Calculate": "R", **nog})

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

        # Cascode "cas": thin _route with S/D X reserved (filled bbox and
        # east/west M2 jogs both made $22 or gnd shorts) [P3.8f].
        self._via12(c, vs12, h_ms["dx"], h_ms["dy"])
        self._via12(c, vs12, h_mc["sx"], h_mc["sy"])
        self._reserve_x(h_ms["dx"], h_ms["sx"], h_mc["dx"], h_mc["sx"])
        self._route(
            c, vs23, h_ms["dx"], h_ms["dy"], h_mc["sx"], h_mc["sy"], "cas")

        bb_rl, t_rl = self.place(c, rload, 85.0, bb_mc.top + 18.0)
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        cg = self.pcell("rfcmim", {"w": w_cg, "l": l_cg, "wfeed": "5.0u"})
        cout = self.pcell("rfcmim", {"w": w_co, "l": l_co, "wfeed": "5.0u"})
        cex = self.pcell("rfcmim", {"w": w_cx, "l": l_cx, "wfeed": "5.0u"})
        x_mim = max(bb_ms.right, bb_mc.right) + 24.0
        bb_cg, t_cg = self.place(c, cg, x_mim, y0)
        bb_cx, t_cx = self.place(c, cex, x_mim, bb_cg.top + 10.0)
        bb_co, t_co = self.place(c, cout, x_mim, bb_cx.top + 10.0)
        p_cg = self._mim_pins(cg, t_cg)
        p_cx = self._mim_pins(cex, t_cx)
        p_co = self._mim_pins(cout, t_co)

        ls = self.pcell("inductor3", {
            "w": "2u", "s": "2.1u", "d": "60u", "nr_r": 4, "guardRingType": "none",
        })
        loc = self.ly.cell(ls).bbox().to_dtype(self.ly.dbu)
        x_ls = bb_ms.left - loc.width() - 16.0 - loc.left
        y_ls = bb_ms.bottom - loc.bottom
        bb_ls, t_ls = self.place(c, ls, x_ls, y_ls)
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
            la = (q(bb_ls.left + 10.0), q(bb_ls.bottom + 2.0))
            lc = (q(bb_ls.right - 10.0), q(bb_ls.bottom + 2.0))
        self._ls_pads = (la, lc)
        # No vs2tm2 on LA/LC: full M2↔TM2 stack through the inductor TM2
        # shorted src|gnd in extract. LVS GDS places TM2 pads; SCH black-box
        # inductor is flattened. Src stays on M2/M3 only [P3.8f].

        def rc(bb):
            return q(0.5 * (bb.left + bb.right)), q(0.5 * (bb.bottom + bb.top))

        rl_b, rl_t = self._r_terms(rload, t_rl)
        y_g = q(min(bb_ms.bottom, bb_ls.bottom) - 6.0)
        self._track_base = y_g - 4.0

        self._via12(c, vs12, h_mc["dx"], h_mc["dy"])
        xd, yd = rc(rl_b)
        self._via12(c, vs12, xd, yd)
        # Mid ty between cascode drain and rload bottom — never the southern
        # channel (bridges rppd pads / gnd lip) [P3.8g].
        drain_ty = q(0.5 * (h_mc["dy"] + yd))
        self._route(
            c, vs23, h_mc["dx"], h_mc["dy"], xd, yd, "drain", ty=drain_ty)
        xt, yt = rc(rl_t)
        self._via12(c, vs12, xt, yt)
        net_vr = (xt, yt)
        net_gate = (gx_ms, gy_ms)
        net_vcas = (gx_mc, gy_mc)

        self._via12(c, vs12, h_ms["sx"], h_ms["sy"])
        # Stop M2 short of LA (do not enter inductor TM2)
        x_src_tap = q(max(la[0], h_ms["al"]) + 4.0)
        if x_src_tap > h_ms["sx"] - 2.0:
            x_src_tap = q(h_ms["sx"] - 4.0)
        self._reserve_x(x_src_tap, la[0], lc[0])
        self._route(
            c, vs23, x_src_tap, h_ms["sy"], h_ms["sx"], h_ms["sy"], "src")
        net_src = (h_ms["sx"], h_ms["sy"])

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
                      plus_ty: float | None = None):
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
            tm1_seg(px, py, drop_x, py)
            if abs(drop_y - py) >= 0.05:
                tm1_seg(drop_x, py, drop_x, drop_y)
            self.place(c, vs2tm1, drop_x, drop_y)
            self._reserve_x(drop_x, px, mx)
            self.place(c, vs25, mx, my)
            plus_conn = (drop_x, drop_y)
            if plus_xy:
                self._route(
                    c, vs23, plus_conn[0], plus_conn[1],
                    plus_xy[0], plus_xy[1], plus_net, ty=plus_ty)
            if minus_xy:
                self._route(
                    c, vs23, mx, my, minus_xy[0], minus_xy[1], minus_net,
                    ty=minus_ty)
            self._m1(c, tx, y_g, tx, ty_pin)
            return plus_conn

        # Unique TM1 drop X per MIM so vertical M2 cannot stack [P3.8f]
        net_rfin = mim_route(
            cg, t_cg, p_cg, None, net_gate, "rfin", "gate", drop_extra=0.0)
        # Mid track between mos source and Ccex — southern _track sits in the
        # gnd-ring lip and extracted as src|gnd [P3.8g bisect].
        src_ty = q(0.5 * (net_src[1] + p_cx["MINUS"][1]))
        mim_route(
            cex, t_cx, p_cx, net_gate, net_src, "gate", "src",
            drop_extra=-4.0, minus_ty=src_ty)
        net_att = p_co["MINUS"]
        cout_ty = q(0.5 * (h_mc["dy"] + p_co["PLUS"][1]))
        mim_route(
            cout, t_co, p_co, (h_mc["dx"], h_mc["dy"]), None,
            "drain", "att", drop_extra=-8.0, plus_ty=cout_ty)

        bbs = [bb_ms, bb_mc, bb_rl, bb_cg, bb_cx, bb_co, bb_ls]
        core_l = min(b.left for b in bbs) - 2.0
        core_b = min(y_g - 2.0, min(b.bottom for b in bbs) - 2.0)
        core_r = max(b.right for b in bbs) + 2.0
        core_t = max(b.top for b in bbs) + 2.0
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
        }
        for name, (px, py, vx, vy, net) in pin_map.items():
            self.face_pin_m2(c, vs12, name, px, py, via_x=vx, via_y=vy)
            if name == "gnd":
                self._m1(c, vx, fr["oy0"] + 0.5, vx, y_g)
                self._m1(c, vx, y_g, net[0], y_g)
            elif name == "vr_ana2":
                # Track above rload — southern drop on the terminal column
                # shorts drain|vr through both rppd pads [P3.8g].
                self._route(
                    c, vs23, vx, vy, net[0], net[1], name,
                    ty=q(net[1] + 4.0))
            else:
                self._route(c, vs23, vx, vy, net[0], net[1], name)

        gds, area = self._write("rx_lna_core", c)
        gds_lvs = os.path.join(OUT, "rx_lna_core_lvs.gds")
        self._write_lvs_gds(gds, gds_lvs, self._ls_pads)
        open(os.path.join(OUT, "rx_lna_core.spice"), "w").write(self._spice_core())
        return gds, area

    def _spice_core(self) -> str:
        w_cg, l_cg = mim_wl(20.0)
        w_co, l_co = mim_wl(20.0)
        w_cx, l_cx = mim_wl(3.3)
        return "\n".join([
            "* rx_lna_core — cascode + Ls + MIMs + rload P3.8f",
            ".subckt rx_lna_core rf_in att_in gate vcas vr_ana2 gnd",
            f"Mms cas gate src gnd sg13_lv_nmos w={W_IN:g}u l={L_MOS:g}u "
            f"ng={NG} m=1",
            f"Mmc drain vcas cas gnd sg13_lv_nmos w={W_CAS:g}u l={L_MOS:g}u "
            f"ng={NG} m=1",
            # w/l ≥10 µm: short rppd vias at l≈2 µm [P3.8f LVS]
            f"Rrload vr_ana2 drain gnd rppd w=10.0u l=10.0u ps=0u b=0 m=1",
            "Xls src gnd gnd inductor3 w=2u s=2.1u d=60u nr_r=4",
            f"Ccg rf_in gate gnd rfcmim w={w_cg} l={l_cg} wfeed=5u m=1",
            f"Ccex gate src gnd rfcmim w={w_cx} l={l_cx} wfeed=5u m=1",
            f"Ccout drain att_in gnd rfcmim w={w_co} l={l_co} wfeed=5u m=1",
            ".ends",
            "",
            ".subckt inductor3 LA LC LB",
            ".ends",
            "",
        ])


class JoinLeaf(_RouteLeaf):
    """Parent join of bias / core / att on M2/M3 only (no parent M1 signal)."""

    PORTS = ["rf_in", "rf_out", "vr_ana2", "iref", "vcas", "g0", "g1", "gnd"]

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
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })

        bb_b = cell_bias.bbox().to_dtype(self.ly.dbu)
        bb_c = cell_core.bbox().to_dtype(self.ly.dbu)
        bb_a = cell_att.bbox().to_dtype(self.ly.dbu)
        # Street wide enough for M2.b escape columns (6 µm pitch) [P3.8k]
        street = 48.0
        dx_c, dy_c = -bb_c.left, -bb_c.bottom
        # bias sits on top-west of core footprint
        dx_b = -bb_b.left
        dy_b = bb_c.height() - bb_b.height() - bb_b.bottom
        # att east of core + street
        dx_a = bb_c.width() + street - bb_a.left
        dy_a = -bb_a.bottom
        t_b = pya.DCplxTrans(1.0, 0.0, False, dx_b, dy_b)
        t_c = pya.DCplxTrans(1.0, 0.0, False, dx_c, dy_c)
        t_a = pya.DCplxTrans(1.0, 0.0, False, dx_a, dy_a)
        c.insert(pya.DCellInstArray(cell_bias.cell_index(), t_b))
        c.insert(pya.DCellInstArray(cell_core.cell_index(), t_c))
        c.insert(pya.DCellInstArray(cell_att.cell_index(), t_a))

        pins_b = self._load_pins("rx_lna_bias")
        pins_c = self._load_pins("rx_lna_core")
        pins_a = self._load_pins("rx_lna_att")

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
        # No parent M2 verticals through leaf footprints [P3.8k / P3.8j]
        for box in (box_b, box_c, box_a):
            self._forbid_vert_x_range(box[0], box[2])

        core_l = min(box_b[0], box_c[0], box_a[0])
        core_b = min(box_b[1], box_c[1], box_a[1])
        core_r = max(box_b[2], box_c[2], box_a[2])
        core_t = max(box_b[3], box_c[3], box_a[3])
        street_l, street_r = box_c[2], box_a[0]

        # Escape columns outside leaves (6 µm pitch for M2.b) [P3.8k]
        # Signal escapes in alley; gnd/vr west of frame pin_w (no cross) [P3.8k]
        esc_w = {
            "rf_in": q(core_l - 6.0),
            "gate": q(core_l - 12.0),
            "vcas": q(core_l - 18.0),
            "iref": q(core_l - 24.0),
            "gnd": q(core_l - 72.0),
            "vr_ana2": q(core_l - 78.0),
        }
        esc_s = {
            "att_in": q(0.5 * (street_l + street_r)),
            "vr_ana2": q(street_l + 6.0),
            "gnd": q(street_l + 12.0),
            # g0/g1 leave att on west (street); never M3 through att [P3.8k]
            "g0": q(street_l + 18.0),
            "g1": q(street_l + 24.0),
        }
        esc_e = {
            "rf_out": q(core_r + 6.0),
            "g0": q(core_r + 12.0),
            "g1": q(core_r + 18.0),
            "gnd": q(core_r + 24.0),
        }
        self._reserve_x(*esc_w.values(), *esc_s.values(), *esc_e.values())

        # Unique hub Y per net; 8 µm pitch keeps 0.5 µm M3 tracks clear [P3.8k]
        hub_y = {
            "att_in": q(core_t + 8.0),
            "gate": q(core_t + 16.0),
            "vr_ana2": q(core_t + 24.0),
            "rf_in": q(core_t + 32.0),
            "vcas": q(core_t + 40.0),
            "iref": q(core_t + 48.0),
            "rf_out": q(core_t + 56.0),
            "g0": q(core_t + 64.0),
            "g1": q(core_t + 72.0),
            "gnd": q(core_b - 8.0),
        }

        self._stub_y = {}
        self._stub_y_base = q(core_b - 12.0)
        self._stub_y_north = q(core_t + 4.0)
        # Via2 pad ~1.5 µm; 2 µm pitch shorts M2 — match att 6 µm [P3.8k]
        self._vert_pitch = 6.0

        def stub_y_for(net: str, north: bool = False) -> float:
            key = ("n" if north else "s", net)
            if key not in self._stub_y:
                n = sum(1 for k in self._stub_y if k[0] == key[0])
                base = self._stub_y_north if north else self._stub_y_base
                step = 3.0 if not north else 3.0
                self._stub_y[key] = q(base + (step if north else -step) * n)
            return self._stub_y[key]

        def stub_m3_face(pin, ex):
            """M3 at pin Y only (face → corridor); no M2 through leaf."""
            x, y = pin
            ex = q(ex)
            for px, py in ((x, y), (ex, y)):
                self.box_m2(c, px - 0.40, py - 0.40, px + 0.40, py + 0.40)
                self.place(c, vs23, px, py)
            h = 0.25
            self.box_m3(c, min(x, ex) - h, y - h, max(x, ex) + h, y + h)
            return (ex, y)

        def stub_m3_jog(pin, ex, net: str, north: bool = False):
            """Pin → N/S corridor on escape-X only, then M3 at unique Y.

            Never M3 across a leaf at pin Y; never pin-X vertical through
            the leaf (vr north must not run south through core) [P3.8k].
            """
            x, y = pin
            ex, yj = q(ex), stub_y_for(net, north=north)
            # Face pad + short M3 to escape at pin Y (escape must be outside)
            for px, py in ((x, y), (ex, y)):
                self.box_m2(c, px - 0.40, py - 0.40, px + 0.40, py + 0.40)
                self.place(c, vs23, px, py)
            h = 0.25
            self.box_m3(c, min(x, ex) - h, y - h, max(x, ex) + h, y + h)
            if abs(y - yj) >= 0.05:
                self.box_m2(
                    c, ex - 0.30, min(y, yj) - 0.30,
                    ex + 0.30, max(y, yj) + 0.30)
            self.box_m2(c, ex - 0.40, yj - 0.40, ex + 0.40, yj + 0.40)
            self.place(c, vs23, ex, yj)
            return (ex, yj)

        def hub(net, ex):
            return (q(ex), hub_y[net])

        def link(a, b, net):
            """Route on this net's hub Y only (never mid-leaf _track) [P3.8k]."""
            self._route(c, vs23, a[0], a[1], b[0], b[1], net, ty=hub_y[net])

        def stub_gnd_south(pin, box, ex, net: str):
            x, y = pin
            ex, yj = q(ex), stub_y_for(net)
            y_edge = q(box[1] - 2.0)
            self.box_m2(c, x - 0.40, y - 0.40, x + 0.40, y + 0.40)
            self.place(c, vs23, x, y)
            self.box_m2(
                c, x - 0.30, min(y, y_edge) - 0.30,
                x + 0.30, max(y, y_edge) + 0.30)
            self.box_m2(c, x - 0.40, y_edge - 0.40, x + 0.40, y_edge + 0.40)
            self.place(c, vs23, x, y_edge)
            if abs(y_edge - yj) >= 0.05:
                self.box_m2(
                    c, x - 0.30, min(y_edge, yj) - 0.30,
                    x + 0.30, max(y_edge, yj) + 0.30)
            self.box_m2(c, x - 0.40, yj - 0.40, x + 0.40, yj + 0.40)
            self.place(c, vs23, x, yj)
            self.box_m2(c, ex - 0.40, yj - 0.40, ex + 0.40, yj + 0.40)
            self.place(c, vs23, ex, yj)
            h = 0.25
            self.box_m3(c, min(x, ex) - h, yj - h, max(x, ex) + h, yj + h)
            return (ex, yj)

        def stub_north_then_esc(pin, ex, net: str):
            """Pin-X M2 north out of leaf, then M3 at north Y to escape."""
            x, y = pin
            ex, yj = q(ex), stub_y_for(net, north=True)
            self.box_m2(c, x - 0.40, y - 0.40, x + 0.40, y + 0.40)
            self.place(c, vs23, x, y)
            self.box_m2(
                c, x - 0.30, min(y, yj) - 0.30,
                x + 0.30, max(y, yj) + 0.30)
            for px in (x, ex):
                self.box_m2(c, px - 0.40, yj - 0.40, px + 0.40, yj + 0.40)
                self.place(c, vs23, px, yj)
            h = 0.25
            self.box_m3(c, min(x, ex) - h, yj - h, max(x, ex) + h, yj + h)
            return (ex, yj)

        # Leaf face → escape → north/south hub; join only on hubs [P3.8k]
        # bias gate is on north edge @ y≈342 — north-out (not face M3 on that band)
        p_gate_b = stub_north_then_esc(
            at(pins_b, dx_b, dy_b, "gate"), esc_w["gate"], "gate")
        p_gate_c = stub_m3_face(at(pins_c, dx_c, dy_c, "gate"), esc_w["gate"])
        link(p_gate_b, hub("gate", esc_w["gate"]), "gate")
        link(p_gate_c, hub("gate", esc_w["gate"]), "gate")

        p_att_c = stub_m3_face(at(pins_c, dx_c, dy_c, "att_in"), esc_s["att_in"])
        p_att_a = stub_m3_face(at(pins_a, dx_a, dy_a, "att_in"), esc_s["att_in"])
        link(p_att_c, hub("att_in", esc_s["att_in"]), "att_in")
        link(p_att_a, hub("att_in", esc_s["att_in"]), "att_in")

        # core vr north face — north-out (avoid bias-gate M3 band) [P3.8k]
        p_vr_c = stub_north_then_esc(
            at(pins_c, dx_c, dy_c, "vr_ana2"), esc_w["vr_ana2"], "vr_ana2")
        p_vr_a = stub_m3_face(at(pins_a, dx_a, dy_a, "vr_ana2"), esc_s["vr_ana2"])
        link(p_vr_c, hub("vr_ana2", esc_w["vr_ana2"]), "vr_ana2")
        link(p_vr_a, hub("vr_ana2", esc_s["vr_ana2"]), "vr_ana2")

        # bias overlaps core in Y — north out, then west (no through-core M3)
        p_gnd_b = stub_north_then_esc(
            at(pins_b, dx_b, dy_b, "gnd"), esc_w["gnd"], "gnd")
        # core/att gnd near south — short south margin vertical OK
        p_gnd_c = stub_gnd_south(at(pins_c, dx_c, dy_c, "gnd"), box_c, esc_w["gnd"], "gnd")
        p_gnd_a = stub_gnd_south(at(pins_a, dx_a, dy_a, "gnd"), box_a, esc_e["gnd"], "gnd")
        link(p_gnd_b, hub("gnd", esc_w["gnd"]), "gnd")
        link(p_gnd_c, hub("gnd", esc_w["gnd"]), "gnd")
        link(p_gnd_a, hub("gnd", esc_e["gnd"]), "gnd")
        link(hub("gnd", esc_w["gnd"]), hub("gnd", esc_e["gnd"]), "gnd")

        p_rfin = stub_m3_face(at(pins_c, dx_c, dy_c, "rf_in"), esc_w["rf_in"])
        p_iref = stub_m3_face(at(pins_b, dx_b, dy_b, "iref"), esc_w["iref"])
        p_vcas = stub_m3_face(at(pins_c, dx_c, dy_c, "vcas"), esc_w["vcas"])
        p_rfout = stub_m3_face(at(pins_a, dx_a, dy_a, "rf_out"), esc_e["rf_out"])
        # g0/g1 are on att west face — escape into street, then north to east hub
        p_g0 = stub_m3_face(at(pins_a, dx_a, dy_a, "g0"), esc_s["g0"])
        p_g1 = stub_m3_face(at(pins_a, dx_a, dy_a, "g1"), esc_s["g1"])
        link(p_rfin, hub("rf_in", esc_w["rf_in"]), "rf_in")
        link(p_iref, hub("iref", esc_w["iref"]), "iref")
        link(p_vcas, hub("vcas", esc_w["vcas"]), "vcas")
        link(p_rfout, hub("rf_out", esc_e["rf_out"]), "rf_out")
        link(p_g0, hub("g0", esc_e["g0"]), "g0")
        link(p_g1, hub("g1", esc_e["g1"]), "g1")
        link(hub("vr_ana2", esc_s["vr_ana2"]), hub("vr_ana2", esc_w["vr_ana2"]), "vr_ana2")

        # pin_w ≈ core_l - margin_w - 0.9; keep gnd/vr west of pin_w [P3.8k]
        margin_w = 66.0
        margin_e = 30.0
        margin_n = 80.0
        margin_s = 20.0
        fr = self.frame_pins(
            c,
            core_l - margin_w, core_b - margin_s,
            core_r + margin_e, core_t + margin_n,
            ring=False,
        )
        cx = q(0.5 * (fr["ox0"] + fr["ox1"]))
        cy = q(0.5 * (fr["oy0"] + fr["oy1"]))

        def face_m3(name, px, py, ex, hub_pt):
            """Pin text + M3 at pin Y to escape (no M2 across alley) [P3.8k]."""
            self.pin_m2(c, px, py, name)
            self.faces[name] = (px, py)
            for x in (px, ex):
                self.box_m2(c, x - 0.40, py - 0.40, x + 0.40, py + 0.40)
                self.place(c, vs23, x, py)
            h = 0.25
            self.box_m3(c, min(px, ex) - h, py - h, max(px, ex) + h, py + h)
            link((ex, py), hub_pt, name)

        # E/W: M3 face stubs. N/S: via under pin, M3 to hub.
        face_m3("rf_in", fr["pin_w"], cy - 20.0, esc_w["rf_in"], hub("rf_in", esc_w["rf_in"]))
        face_m3("iref", fr["pin_w"], cy + 10.0, esc_w["iref"], hub("iref", esc_w["iref"]))
        face_m3("vcas", fr["pin_w"], cy + 30.0, esc_w["vcas"], hub("vcas", esc_w["vcas"]))
        face_m3("rf_out", fr["pin_e"], cy - 10.0, esc_e["rf_out"], hub("rf_out", esc_e["rf_out"]))
        face_m3("g0", fr["pin_e"], cy + 10.0, esc_e["g0"], hub("g0", esc_e["g0"]))
        face_m3("g1", fr["pin_e"], cy + 30.0, esc_e["g1"], hub("g1", esc_e["g1"]))
        # north vr: M2/M3 only (Via12 onto M1 lip would short vr→gnd) [P3.8k]
        face_m3(
            "vr_ana2", cx - 10.0, fr["pin_n"],
            esc_w["vr_ana2"], hub("vr_ana2", esc_w["vr_ana2"]))
        # south gnd: Via12 onto M1 lip is intentional substrate tie
        self.face_pin_m2(
            c, vs12, "gnd", cx + 10.0, fr["pin_s"],
            via_x=cx + 10.0, via_y=fr["iy0"] + 2.0)
        link(
            (cx + 10.0, fr["iy0"] + 2.0),
            hub("gnd", esc_w["gnd"]), "gnd")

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
        # Child face-pin labels merge same-name nets across leaves [P3.8i/k]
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
            "* rx_lna — P3.8d joined bias/core/att [GDS]",
            ".subckt rx_lna rf_in rf_out vr_ana2 iref vcas g0 g1 gnd",
            "Xbias iref vbias gate gnd rx_lna_bias",
            "Xcore rf_in att_in gate vcas vr_ana2 gnd rx_lna_core",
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
