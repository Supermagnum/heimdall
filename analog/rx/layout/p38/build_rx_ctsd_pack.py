#!/usr/bin/env python3
"""P3.12 packing pilot for rx_ctsd [GDS].

Rebuilds the CT Sigma-Delta with larger leaves. Devices sit in rows inside
one leaf per function. The parent draws one substrate ring. MIM plates sit
at the legal pcell pitch. Supplies use TopMetal2. A signal that crosses the
MIM bank uses M4, and only over that bank.

The signed netlist is analog/rx/sch/netlists/rx_ctsd.inc. This builder does
not regenerate that netlist.

Run inside the container:
  python3 -u build_rx_ctsd_pack.py
"""
from __future__ import annotations

import gzip
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_rx_lna_leaves as L  # noqa: E402
import build_rx_tia as T  # noqa: E402
import pya  # noqa: E402

OUT = L.OUT
INC = os.path.abspath(os.path.join(HERE, "..", "..", "sch", "netlists", "rx_ctsd.inc"))
DFF_GDS = os.path.join(OUT, "sg13g2_dfrbp_1.gds")
BUF_GDS = os.path.join(OUT, "sg13g2_buf_16.gds")
DFF_PINS = os.path.join(OUT, "sg13g2_dfrbp_1_pins.txt")
BUF_PINS = os.path.join(OUT, "sg13g2_buf_16_pins.txt")

# Pcell bbox is 109.48 um. Pitch 104.50 um failed TM1.b and M5.b.
# Pitch 109.80 um passed the minimum spacing rules. 110.00 um is the pack pitch.
MIM_PITCH = 110.00
MIM_SIDE = "98.22u"
TRACK_PITCH = 1.20
M2_HALF = 0.22
M3_HALF = 0.22
DEV_GAP = 6.50


def q(v: float) -> float:
    return round(float(v), 3)


def res_geom(ohms: float) -> tuple[str, float, float]:
    if ohms >= 5000.0:
        w = 0.5
        length = max(6.0, L.rhigh_l(ohms, w))
        if L.rhigh_l(ohms, w) < 6.0:
            w = round(1300.0 * 6.0 / ohms, 3)
            length = 6.0
        return "rhigh", w, length
    w = 2.0
    length = max(6.0, L.rppd_l(ohms, w))
    if L.rppd_l(ohms, w) < 6.0:
        w = round(260.0 * 6.0 / ohms, 3)
        length = 6.0
    return "rppd", w, length


def mos_ng(w: str, ng: str) -> int:
    ng_draw = int(ng)
    w_f = float(w)
    while w_f / ng_draw > 10.0 + 1e-9:
        ng_draw += 1
    return ng_draw


class Pack(T.MosLeaf):
    """One packed leaf. Devices are placed, then every net is routed."""

    def begin(self, name: str) -> None:
        self._out = OUT
        self._init_route()
        self.faces = {}
        self.terms = []
        self.m2_drawn = []
        self.m3_drawn = []
        self.via2 = []
        self.via_placed = set()
        self.cluster_gap = 14.0
        self.child_boxes = []
        self.core = [1e9, 1e9, -1e9, -1e9]
        self.c = self.ly.create_cell(name)
        self.vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.vs2tm2 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal2",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 1, "vt1_rows": 1,
        })
        self.vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.m4 = self.ly.layer(50, 0)
        self.tm2 = self.ly.layer(134, 0)
        self.spice_lines = []

    def note(self, x0, y0, x1, y1) -> None:
        self.core[0] = min(self.core[0], x0)
        self.core[1] = min(self.core[1], y0)
        self.core[2] = max(self.core[2], x1)
        self.core[3] = max(self.core[3], y1)

    def add_term(self, net: str, x: float, y: float) -> None:
        self.terms.append((net, q(x), q(y)))

    def draw_m2(self, net: str, x0, y0, x1, y1) -> None:
        self.box_m2(self.c, x0, y0, x1, y1)
        self.m2_drawn.append((net, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def draw_m3(self, x0, y0, x1, y1) -> None:
        self.box_m3(self.c, x0, y0, x1, y1)

    def m4box(self, x0, y0, x1, y1) -> None:
        self.c.shapes(self.m4).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def tm2box(self, x0, y0, x1, y1) -> None:
        self.c.shapes(self.tm2).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def place_mos(self, kind: str, w: str, length: str, ng: str,
                  x: float, y: float, nodes: list[str]) -> float:
        pcell = "nmos" if kind.endswith("nmos") else "pmos"
        ng_draw = mos_ng(w, ng)
        dev = self.pcell(pcell, {
            "w": f"{w}u", "l": f"{length}u", "ng": ng_draw, "m": 1,
            "guardRingType": "none",
        })
        # Gate contact sits west of Activ. Leave that margin inside x.
        bb, t = self.place(self.c, dev, x + 3.4, y)
        if pcell == "nmos":
            h = self._nmos_hooks(self.c, self.vs12, dev, t)
        else:
            h = self._pmos_hooks(self.c, self.vs12, dev, t)
        gx, gy = self._gate_off_activ(
            self.c, h["gates"], h["at"], h["al"], h["ar"], "west")
        self._via12(self.c, self.vs12, q(gx), q(gy))
        self._via12(self.c, self.vs12, q(h["dx"]), q(h["dy"]))
        self._via12(self.c, self.vs12, q(h["sx"]), q(h["sy"]))
        right = bb.right
        bulk_x = q(bb.right + 1.6)
        bulk_y = q(0.5 * (bb.bottom + bb.top))
        if pcell == "pmos":
            ntap = self.pcell("ntap1", {"w": "1u", "l": "1u"})
            bb_t, _tt = self.place(self.c, ntap, bb.right + 2.4, bb.bottom)
            bulk_x = q(0.5 * (bb_t.left + bb_t.right))
            bulk_y = q(0.5 * (bb_t.bottom + bb_t.top))
            self.c.shapes(self.ly.layer(31, 0)).insert(pya.DBox(
                bb.left - 0.4, min(bb.bottom, bb_t.bottom) - 0.4,
                bb_t.right + 0.4, max(bb.top, bb_t.top) + 0.4))
            self._via12(self.c, self.vs12, bulk_x, bulk_y)
            right = bb_t.right
        else:
            ptap = self.pcell("ptap1", {"w": "1u", "l": "1u"})
            bb_t, _tt = self.place(self.c, ptap, bb.right + 2.2, bb.bottom)
            bulk_x = q(0.5 * (bb_t.left + bb_t.right))
            bulk_y = q(0.5 * (bb_t.bottom + bb_t.top))
            self._via12(self.c, self.vs12, bulk_x, bulk_y)
            right = bb_t.right
        d, g, s, b = nodes
        self.add_term(d, h["dx"], h["dy"])
        self.add_term(g, gx, gy)
        self.add_term(s, h["sx"], h["sy"])
        self.add_term(b, bulk_x, bulk_y)
        model = "sg13_lv_nmos" if pcell == "nmos" else "sg13_lv_pmos"
        self.spice_lines.append(
            f"M{len(self.spice_lines)} {d} {g} {s} {b} {model} "
            f"w={w}u l={length}u ng={ng_draw} m=1")
        self.note(min(bb.left, gx - 0.6), min(bb.bottom, h["dy"], h["sy"], gy) - 0.4,
                  right + 0.4, max(bb.top, h["sy"], h["dy"], gy) + 0.4)
        return q(right + DEV_GAP)

    def place_res(self, ohms: float, x: float, y: float, nodes: list[str]) -> float:
        kind, w, length = res_geom(ohms)
        dev = self.pcell(kind, {
            "R": f"{ohms:g}", "w": f"{w:g}u", "l": f"{length:g}u",
            "b": 0, "Calculate": "R", "guardRingType": "none",
        })
        bb, t = self.place(self.c, dev, x, y)
        bot, top = self._r_terms(dev, t)
        xb = q(0.5 * (bot.left + bot.right))
        yb = q(0.5 * (bot.bottom + bot.top))
        xt = q(0.5 * (top.left + top.right))
        yt = q(0.5 * (top.bottom + top.top))
        self._via12(self.c, self.vs12, xb, yb)
        self._via12(self.c, self.vs12, xt, yt)
        a, b, gnd = nodes
        self.add_term(a, xb, yb)
        self.add_term(b, xt, yt)
        # Body is the substrate. A tap beside the resistor ties it to gnd.
        ptap = self.pcell("ptap1", {"w": "1u", "l": "1u"})
        bb_t, _tt = self.place(self.c, ptap, bb.right + 1.8, bb.bottom)
        tx = q(0.5 * (bb_t.left + bb_t.right))
        ty = q(0.5 * (bb_t.bottom + bb_t.top))
        self._via12(self.c, self.vs12, tx, ty)
        self.add_term(gnd, tx, ty)
        self.spice_lines.append(
            f"R{len(self.spice_lines)} {a} {b} {gnd} {kind} "
            f"w={w:g}u l={length:g}u ps=0u b=0 m=1")
        self.note(bb.left - 0.3, bb.bottom - 0.3, bb_t.right + 0.3, bb.top + 0.3)
        return q(bb_t.right + DEV_GAP)

    def place_mim(self, side: str, x: float, y: float, nodes: list[str]) -> tuple[float, float]:
        dev = self.pcell("rfcmim", {"w": side, "l": side, "wfeed": "5.0u"})
        bb, t = self.place(self.c, dev, x, y)
        pins = {}
        for s in self.ly.cell(dev).shapes(self.ly.layer(63, 0)).each():
            if s.is_text() and s.text.string in ("PLUS", "MINUS", "TIE"):
                pt = t.trans(pya.Point(int(s.text.x), int(s.text.y)))
                pins[s.text.string] = (q(pt.x * self.ly.dbu), q(pt.y * self.ly.dbu))
        if set(pins) != {"PLUS", "MINUS", "TIE"}:
            raise RuntimeError(f"rfcmim pins {pins}")
        plus, minus, gnd = nodes
        # PLUS lands on TopMetal1 and MINUS on Metal5. A Metal1 via at the
        # MINUS label does not touch the plate. Same stacks as the signed cap leaf.
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        vs2tm1 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 2, "vt1_rows": 2,
        })
        px, py = pins["PLUS"]
        self.place(self.c, vs2tm1, px, py)
        self.add_term(plus, px, py)
        mx, my = pins["MINUS"]
        self.place(self.c, vs25, mx, my)
        self.add_term(minus, mx, my)
        tx, ty = pins["TIE"]
        self._via12(self.c, self.vs12, tx, ty)
        self.add_term(gnd, tx, ty)
        self.spice_lines.append(
            f"C{len(self.spice_lines)} {plus} {minus} {gnd} rfcmim "
            f"w={side} l={side} wfeed=5u m=1")
        self.note(bb.left, bb.bottom, bb.right, bb.top)
        return bb.right, bb.top

    def place_std(self, gds: str, cell_name: str, pins_path: str,
                  x: float, y: float, nodes: list[str], pin_names: list[str]) -> float:
        before = {self.ly.cell(i).name for i in self.ly.each_cell_id()} if hasattr(self.ly, "each_cell_id") else set()
        self.ly.read(gds)
        cell = self.ly.cell(cell_name)
        if cell is None:
            raise RuntimeError(f"missing {cell_name} in {gds}")
        bb = cell.bbox().to_dtype(self.ly.dbu)
        dx = x - bb.left
        dy = y - bb.bottom
        self.c.insert(pya.DCellInstArray(cell.cell_index(), pya.DTrans(pya.DVector(dx, dy))))
        pins = {}
        for line in open(pins_path):
            name, xs, ys = line.split()
            pins[name] = (float(xs), float(ys))
        if set(pin_names) != set(pins):
            raise RuntimeError(f"{cell_name} pins {sorted(pins)}")
        for net, pin in zip(nodes, pin_names):
            px, py = pins[pin]
            self.add_term(net, px + dx, py + dy)
        self.spice_lines.append(
            "X" + str(len(self.spice_lines)) + " " + " ".join(nodes) + " " + cell_name)
        self.note(x, y, x + bb.width(), y + bb.height())
        del before
        return q(x + bb.width() + DEV_GAP)

    def place_child(self, gds: str, cell_name: str, pins_path: str,
                    x: float, y: float, nodes: list[str], pin_names: list[str]) -> tuple[float, float]:
        self.ly.read(gds)
        cell = self.ly.cell(cell_name)
        bb = cell.bbox().to_dtype(self.ly.dbu)
        dx = x - bb.left
        dy = y - bb.bottom
        self.c.insert(pya.DCellInstArray(cell.cell_index(), pya.DTrans(pya.DVector(dx, dy))))
        pins = {}
        for line in open(pins_path):
            name, xs, ys = line.split()
            pins[name] = (float(xs), float(ys))
        for net, pin in zip(nodes, pin_names):
            px, py = pins[pin]
            self.add_term(net, px + dx, py + dy)
        self.note(x, y, x + bb.width(), y + bb.height())
        self.child_boxes.append((cell_name, x, y, x + bb.width(), y + bb.height()))
        return q(x + bb.width()), q(y + bb.height())

    def snap(self, v: float) -> float:
        return round(round(float(v) / 0.005) * 0.005, 3)

    def seed_m2(self) -> None:
        """Record Metal2, Metal3 and Via2 already drawn by devices."""
        idx = self.ly.layer(10, 0)
        it = self.c.begin_shapes_rec(idx)
        while not it.at_end():
            shape = it.shape()
            if shape.is_box() or shape.is_polygon() or shape.is_path():
                b = shape.bbox().transformed(it.trans()).to_dtype(self.ly.dbu)
                self.m2_drawn.append(("_geom", b.left, b.bottom, b.right, b.top))
            it.next()
        idx3 = self.ly.layer(30, 0)
        it = self.c.begin_shapes_rec(idx3)
        while not it.at_end():
            shape = it.shape()
            if shape.is_box() or shape.is_polygon() or shape.is_path():
                b = shape.bbox().transformed(it.trans()).to_dtype(self.ly.dbu)
                self.m3_drawn.append(("_geom", b.left, b.bottom, b.right, b.top))
            it.next()
        idxv = self.ly.layer(29, 0)
        it = self.c.begin_shapes_rec(idxv)
        while not it.at_end():
            shape = it.shape()
            if shape.is_box() or shape.is_polygon() or shape.is_path():
                b = shape.bbox().transformed(it.trans()).to_dtype(self.ly.dbu)
                self.via2.append((0.5 * (b.left + b.right), 0.5 * (b.bottom + b.top)))
            it.next()

    def via_clear(self, x: float, y: float) -> bool:
        for vx, vy in self.via2:
            if abs(vx - x) < 0.02 and abs(vy - y) < 0.02:
                return True
            # Via2 is 0.19 um and needs 0.22 um space, so centres need 0.41 um.
            if abs(vx - x) < 0.42 and abs(vy - y) < 0.42:
                return False
        return True

    def place_via23(self, x: float, y: float) -> None:
        x, y = self.snap(x), self.snap(y)
        key = (x, y)
        if key in self.via_placed:
            return
        if not self.via_clear(x, y):
            raise RuntimeError(f"via2 too close at {x:.3f} {y:.3f}")
        self.place(self.c, self.vs23, x, y)
        self.via_placed.add(key)
        self.via2.append(key)

    def geom_on_net(self, net: str, c0, d0, c1, d1) -> bool:
        for other, x, y in self.terms:
            if other != net:
                continue
            if c0 - 0.08 <= x <= c1 + 0.08 and d0 - 0.08 <= y <= d1 + 0.08:
                return True
        return False

    def conflict(self, net: str, x0, y0, x1, y1, near=None) -> bool:
        a0, b0, a1, b1 = min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)
        for other, c0, d0, c1, d1 in self.m2_drawn:
            if other == net:
                continue
            if other == "_geom" and self.geom_on_net(net, c0, d0, c1, d1):
                continue
            if near is not None:
                nx, ny = near
                if c0 - 0.45 <= nx <= c1 + 0.45 and d0 - 0.45 <= ny <= d1 + 0.45:
                    continue
            if a1 + 0.21 < c0 or c1 + 0.21 < a0:
                continue
            if b1 + 0.21 < d0 or d1 + 0.21 < b0:
                continue
            return True
        return False

    def escape_y(self, y: float, rail: float) -> float:
        """Leave the device row into the channel above that row."""
        if rail < y:
            return q(max(rail, y - 3.2))
        bands = getattr(self, "channels", [])
        for top, chan in bands:
            if y <= top + 0.2:
                return q(min(rail, chan))
        return q(min(rail, y + 3.2))

    def m3_conflict(self, net: str, x0, y0, x1, y1) -> bool:
        if not hasattr(self, "m3_drawn"):
            self.m3_drawn = []
        a0, b0, a1, b1 = min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)
        for other, c0, d0, c1, d1 in self.m3_drawn:
            if other == net:
                continue
            if other == "_geom" and self.geom_on_net(net, c0, d0, c1, d1):
                continue
            if a1 + 0.21 < c0 or c1 + 0.21 < a0:
                continue
            if b1 + 0.21 < d0 or d1 + 0.21 < b0:
                continue
            return True
        return False

    def draw_m3_net(self, net: str, x0, y0, x1, y1) -> None:
        self.draw_m3(x0, y0, x1, y1)
        if not hasattr(self, "m3_drawn"):
            self.m3_drawn = []
        self.m3_drawn.append((net, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def reserve_columns(self) -> None:
        """Give every terminal a Metal2 column before any net is drawn."""
        self.reserved = {}
        claimed: list[tuple[str, float]] = []
        pitch = 1.05
        for net, x, y in self.terms:
            chan = self.channel_for(y)
            base = int(round(x / pitch))
            chosen = None
            for delta in range(0, 60):
                cands = (base,) if delta == 0 else (base + delta, base - delta)
                for cand in cands:
                    xx = self.snap(cand * pitch)
                    if xx < self.core[0] - 2.0 or xx > self.core[2] + 8.0:
                        continue
                    if any(owner != net and abs(xx - cx) < 1.00 for owner, cx in claimed):
                        continue
                    # The column rises through every row above this channel.
                    if self.conflict(net, xx - M2_HALF, chan - 0.4, xx + M2_HALF, chan + 80.0):
                        continue
                    if not self.via_clear(xx, chan):
                        continue
                    chosen = xx
                    break
                if chosen is not None:
                    break
            if chosen is None:
                raise RuntimeError(f"no reserved column for {net} at {x:.2f} {y:.2f}")
            claimed.append((net, chosen))
            self.reserved[(net, x, y)] = chosen

    def channel_for(self, y: float) -> float:
        for top, chan in self.channels:
            if y <= top + 0.4:
                return chan
        return q(self.core[3] + 4.0)

    def free_column(self, net: str, x_from: float, y_chan: float, y_rail: float) -> tuple[float, float]:
        """Nearest column whose Metal2 rise and Metal3 jog stay clear."""
        pitch = 1.05
        base = int(round(x_from / pitch))
        x_lo = self.core[0] - 2.0
        x_hi = self.core[2] + 8.0
        for delta in range(0, 90):
            cands = (base,) if delta == 0 else (base + delta, base - delta)
            for cand in cands:
                xx = self.snap(cand * pitch)
                if xx < x_lo or xx > x_hi:
                    continue
                if self.conflict(net, xx - M2_HALF, min(y_chan, y_rail) - M2_HALF,
                                 xx + M2_HALF, max(y_chan, y_rail) + M2_HALF):
                    continue
                if abs(xx - x_from) >= 0.02 and abs(xx - x_from) < 0.50:
                    continue
                if not self.via_clear(xx, y_chan) or not self.via_clear(xx, y_rail):
                    continue
                jog_y = y_chan
                placed = False
                for _bump in range(4):
                    if abs(xx - x_from) < 0.05 or not self.m3_conflict(
                            net, min(x_from, xx) - M3_HALF, jog_y - M3_HALF,
                            max(x_from, xx) + M3_HALF, jog_y + M3_HALF):
                        placed = True
                        break
                    jog_y = q(jog_y + TRACK_PITCH)
                if placed:
                    return xx, jog_y
        raise RuntimeError(f"no free column for {net} at {x_from:.2f} chan {y_chan:.2f}")

    def alloc_column(self, net: str, x: float, y: float, rail: float) -> float:
        """Leave the terminal on Metal2, jog in the row channel, rise to the rail."""
        chan = self.channel_for(y)
        rise_x = self.snap(x)
        if self.conflict(net, rise_x - M2_HALF, min(y, chan) - M2_HALF,
                         rise_x + M2_HALF, max(y, chan) + M2_HALF, near=(x, y)):
            found = None
            found_y = y
            # Step toward the channel until a sideways Metal2 join is clear.
            y_try = y
            while y_try <= chan + 0.01 and found is None:
                for delta in range(1, 30):
                    for cand in (self.snap(x + delta * 0.70), self.snap(x - delta * 0.70)):
                        if self.conflict(net, cand - M2_HALF, min(y_try, chan) - M2_HALF,
                                         cand + M2_HALF, max(y_try, chan) + M2_HALF, near=(x, y)):
                            continue
                        if self.conflict(net, min(x, cand) - M2_HALF, y_try - M2_HALF,
                                         max(x, cand) + M2_HALF, y_try + M2_HALF, near=(x, y)):
                            continue
                        if abs(y_try - y) >= 0.05 and self.conflict(
                                net, x - M2_HALF, min(y, y_try) - M2_HALF,
                                x + M2_HALF, max(y, y_try) + M2_HALF, near=(x, y)):
                            continue
                        found = cand
                        found_y = y_try
                        break
                    if found is not None:
                        break
                y_try = q(y_try + 0.70)
            if found is None:
                raise RuntimeError(f"no row escape for {net} at {x:.2f} y {y:.2f}")
            if abs(found_y - y) >= 0.05:
                self.draw_m2(net, x - M2_HALF, min(y, found_y) - M2_HALF,
                             x + M2_HALF, max(y, found_y) + M2_HALF)
            self.draw_m2(net, min(x, found) - M2_HALF, found_y - M2_HALF,
                         max(x, found) + M2_HALF, found_y + M2_HALF)
            rise_x = found
            y = found_y
        self.draw_m2(net, rise_x - M2_HALF, min(y, chan) - M2_HALF,
                     rise_x + M2_HALF, max(y, chan) + M2_HALF)
        xx = self.reserved.get((net, x, y))
        if xx is None:
            xx, jog_y = self.free_column(net, rise_x, chan, rail)
        else:
            jog_y = chan
            for _bump in range(4):
                if abs(xx - rise_x) < 0.05 or not self.m3_conflict(
                        net, min(rise_x, xx) - M3_HALF, jog_y - M3_HALF,
                        max(rise_x, xx) + M3_HALF, jog_y + M3_HALF):
                    break
                jog_y = q(jog_y + TRACK_PITCH)
            else:
                raise RuntimeError(f"no channel jog for {net} at {x:.2f} {y:.2f}")
        # A seeded Via2 under the escape point forces a channel jog.
        if abs(xx - rise_x) < 0.05 and not self.via_clear(rise_x, chan):
            xx, jog_y = self.free_column(net, rise_x + 1.05, chan, rail)
        joined_on_m2 = False
        if abs(xx - rise_x) >= 0.05 and not self.conflict(
                net, min(rise_x, xx) - M2_HALF, chan - M2_HALF,
                max(rise_x, xx) + M2_HALF, chan + M2_HALF):
            # Channel join on Metal2. One Via2, on the reserved column.
            self.draw_m2(net, min(rise_x, xx) - M2_HALF, chan - M2_HALF,
                         max(rise_x, xx) + M2_HALF, chan + M2_HALF)
            joined_on_m2 = True
        elif abs(xx - rise_x) >= 0.05 or abs(jog_y - chan) >= 0.05:
            if not self.via_clear(rise_x, chan) or abs(xx - rise_x) < 0.50:
                raise RuntimeError(
                    f"channel join blocked for {net} at {rise_x:.2f} to {xx:.2f}")
            self.place_via23(rise_x, chan)
            if abs(jog_y - chan) >= 0.05:
                self.draw_m3_net(net, rise_x - M3_HALF, min(chan, jog_y) - M3_HALF,
                                 rise_x + M3_HALF, max(chan, jog_y) + M3_HALF)
            self.draw_m3_net(net, min(rise_x, xx) - M3_HALF, jog_y - M3_HALF,
                             max(rise_x, xx) + M3_HALF, jog_y + M3_HALF)
            if abs(jog_y - chan) >= 0.05:
                self.draw_m3_net(net, xx - M3_HALF, min(chan, jog_y) - M3_HALF,
                                 xx + M3_HALF, max(chan, jog_y) + M3_HALF)
        if not self.via_clear(xx, chan):
            raise RuntimeError(f"reserved via blocked for {net} at {xx:.2f} {chan:.2f}")
        self.place_via23(xx, chan)
        del joined_on_m2
        self.draw_m2(net, xx - M2_HALF, min(chan, rail) - M2_HALF,
                     xx + M2_HALF, max(chan, rail) + M2_HALF)
        self.place_via23(xx, rail)
        return xx

    def rise(self, net: str, x: float, y0: float, y1: float, jog_y: float | None = None) -> float:
        """M2 vertical. A blocked column jogs at jog_y, not through a pin row."""
        jog = y0 if jog_y is None else jog_y
        x_use = q(x)
        for _step in range(16):
            if not self.conflict(net, x_use - M2_HALF, min(jog, y1),
                                 x_use + M2_HALF, max(jog, y1), near=(x, y0)):
                break
            x_use = q(x_use + 0.90)
        else:
            raise RuntimeError(f"no free M2 column for {net} at {x:.2f}")
        if abs(x_use - x) >= 0.05:
            if abs(jog - y0) >= 0.05:
                self.draw_m2(net, x - M2_HALF, min(y0, jog) - M2_HALF,
                             x + M2_HALF, max(y0, jog) + M2_HALF)
            self.draw_m2(net, min(x, x_use) - M2_HALF, jog - M2_HALF,
                         max(x, x_use) + M2_HALF, jog + M2_HALF)
        self.draw_m2(net, x_use - M2_HALF, min(jog, y1) - M2_HALF,
                     x_use + M2_HALF, max(jog, y1) + M2_HALF)
        return x_use

    def route(self, ports: list[str], mim_box: tuple[float, float, float, float] | None) -> None:
        """Row channels on Metal3, one Metal2 column per net on the right."""
        self.seed_m2()
        ys = sorted({round(y, 1) for _n, _x, y in self.terms})
        clusters = []
        if ys:
            group = [ys[0]]
            prev = ys[0]
            for y in ys[1:]:
                if y - prev > self.cluster_gap:
                    clusters.append(group)
                    group = [y]
                else:
                    group.append(y)
                prev = y
            clusters.append(group)
        by_net: dict[str, list[tuple[float, float]]] = {}
        for net, x, y in self.terms:
            by_net.setdefault(net, []).append((x, y))
        # One side column per net, outside the device core.
        side = {}
        x_side0 = q(self.core[2] + 6.0)
        for i, net in enumerate(sorted(by_net)):
            side[net] = q(x_side0 + i * 1.20)
        self.side = side
        chan_track = []
        for ci, group in enumerate(clusters):
            y_lo = min(group) - 1.0
            y_hi = max(group) + 1.0
            m2_top = max(group)
            m2_bot_next = None
            for _other, _c0, d0, _c1, d1 in self.m2_drawn:
                if y_lo <= 0.5 * (d0 + d1) <= y_hi:
                    m2_top = max(m2_top, d1)
            if ci + 1 < len(clusters):
                nxt_lo = min(clusters[ci + 1]) - 1.0
                nxt_hi = max(clusters[ci + 1]) + 1.0
                bots = [d0 for _o, _c0, d0, _c1, d1 in self.m2_drawn
                        if nxt_lo <= 0.5 * (d0 + d1) <= nxt_hi]
                if bots:
                    m2_bot_next = min(bots)
            nets_here = sorted({
                net for net, _x, y in self.terms
                if min(group) - 0.2 <= y <= max(group) + 0.2
            })
            base = q(m2_top + 2.0)
            tracks = {}
            for i, net in enumerate(nets_here):
                tracks[net] = q(base + i * TRACK_PITCH)
            top_track = tracks[nets_here[-1]] if nets_here else base
            if m2_bot_next is not None and top_track + 1.0 > m2_bot_next:
                raise RuntimeError(
                    f"channel {ci} needs y {top_track:.2f}, next row starts {m2_bot_next:.2f}")
            # A parent track must stay in the gap. A track that enters the
            # next child shorts that child's own Metal3.
            next_child = [y0 for _n, _x0, y0, _x1, _y1 in self.child_boxes
                          if y0 > max(group) + 0.5]
            if next_child and top_track + 1.0 > min(next_child):
                raise RuntimeError(
                    f"channel {ci} needs y {top_track:.2f}, next child starts {min(next_child):.2f}")
            chan_track.append(tracks)
            for net, x, y in self.terms:
                if not (min(group) - 0.2 <= y <= max(group) + 0.2):
                    continue
                ty = tracks[net]
                # A source and a drain of one device share x. The stub has to
                # leave that column before it rises, or it crosses the other pad.
                stub = None
                for delta in range(0, 16):
                    cands = (x,) if delta == 0 else (q(x + delta * 0.70), q(x - delta * 0.70))
                    for cand in cands:
                        if self.conflict(net, cand - M2_HALF, min(y, ty) - M2_HALF,
                                         cand + M2_HALF, max(y, ty) + M2_HALF, near=(x, y)):
                            continue
                        if abs(cand - x) >= 0.05 and self.conflict(
                                net, min(x, cand) - M2_HALF, y - M2_HALF,
                                max(x, cand) + M2_HALF, y + M2_HALF, near=(x, y)):
                            continue
                        stub = cand
                        break
                    if stub is not None:
                        break
                if stub is None:
                    raise RuntimeError(f"no stub for {net} at {x:.2f} {y:.2f}")
                if abs(stub - x) >= 0.05:
                    # The jog has to cover the terminal pad. A thin jog leaves
                    # a notch between the stub and the pad.
                    self.draw_m2(net, min(x, stub) - M2_HALF, y - 0.45,
                                 max(x, stub) + M2_HALF, y + 0.45)
                self.draw_m2(net, stub - M2_HALF, min(y, ty) - M2_HALF,
                             stub + M2_HALF, max(y, ty) + M2_HALF)
                self.place_via23(self.snap(stub), ty)
                self.draw_m3_net(net, min(stub, side[net]) - M3_HALF, ty - M3_HALF,
                                 max(stub, side[net]) + M3_HALF, ty + M3_HALF)
                self.place_via23(side[net], ty)
        last_track = self.core[3]
        if chan_track:
            last_track = max(max(tr.values()) for tr in chan_track if tr)
        track_y0 = q(max(self.core[3], last_track) + 6.0)
        nets = [n for n in by_net if n not in ("vdd", "vss")]
        nets.sort()
        track = {net: q(track_y0 + i * TRACK_PITCH) for i, net in enumerate(nets)}
        vss_y = q(track_y0 + len(nets) * TRACK_PITCH + 1.2)
        vdd_y = q(vss_y + 5.0)
        for net, pts in by_net.items():
            if net == "vss":
                rail = vss_y
            elif net == "vdd":
                rail = vdd_y
            else:
                rail = track[net]
            lows = []
            for tracks in chan_track:
                if net in tracks:
                    lows.append(tracks[net])
            y0 = min(lows) if lows else rail
            self.draw_m2(net, side[net] - M2_HALF, min(y0, rail) - M2_HALF,
                         side[net] + M2_HALF, max(y0, rail) + M2_HALF)
            self.place_via23(side[net], rail)
            # Rail runs left so a north pin can drop onto it.
            self.draw_m3_net(net, self.core[0] - 1.0, rail - M3_HALF,
                             side[net] + M3_HALF, rail + M3_HALF)
        self.vss_y = vss_y
        self.vdd_y = vdd_y
        self.track = track
        self.track_top = vdd_y
        self.mim_box = mim_box
        self.core[2] = max(self.core[2], max(side.values()) + 1.0)
        self._seeded = True
        x0 = q(self.core[0] - 1.0)
        # Straps sit past the last side column. TopMetal1 of a stack is 1.9 um
        # and needs 1.64 um, so the two strap centres are 4.5 um apart.
        strap_a = self.snap(self.core[2] + 4.0)
        strap_b = self.snap(strap_a + 4.5)
        x1 = q(strap_b + 2.0)
        self.core[2] = max(self.core[2], x1)
        for net, rail in (("vss", vss_y), ("vdd", vdd_y)):
            self.tm2box(x0, rail - 1.1, x1, rail + 1.1)
            for xx in (strap_a, strap_b):
                # The TopMetal2 stack already contains Via2. A second stack
                # on the same point fails Via2 spacing.
                self.place(self.c, self.vs2tm2, xx, rail)
                self.draw_m2(net, xx - 0.45, rail - 0.40, xx + 0.45, rail + 0.40)

    def route_escape(self) -> None:
        """Parent route. Each child escapes above itself, then a right street.

        A full-width channel would cross the neighbouring column. The escape
        track stays over the child that owns the pin.
        """
        self.seed_m2()
        by_net: dict[str, list[tuple[float, float]]] = {}
        for net, x, y in self.terms:
            by_net.setdefault(net, []).append((x, y))
        side = {}
        x_side0 = q(self.core[2] + 8.0)
        for i, net in enumerate(sorted(by_net)):
            side[net] = q(x_side0 + i * TRACK_PITCH)
        self.side = side
        # One escape track per net, stacked above the child that owns the pin.
        child_nets: dict[tuple, list[str]] = {}
        term_child = []
        for net, x, y in self.terms:
            owner = None
            for box in self.child_boxes:
                _n, x0, y0, x1, y1 = box
                if x0 - 1.0 <= x <= x1 + 1.0 and y0 - 1.0 <= y <= y1 + 2.0:
                    owner = box
                    break
            if owner is None:
                raise RuntimeError(f"pin {net} at {x:.2f} {y:.2f} is outside every child")
            term_child.append((net, x, y, owner))
            child_nets.setdefault(owner, [])
            if net not in child_nets[owner]:
                child_nets[owner].append(net)
        track = {}
        rise_x = {}
        escape_top = self.core[3]
        global_top = max(box[4] for box in self.child_boxes)
        left_right = max(box[3] for box in self.child_boxes if box[1] < 300.0)
        # Left-column tracks sit above every child. A track at the child top
        # would run through the other column.
        lifted = []
        for owner, nets in child_nets.items():
            _n, x0, _y0, x1, y1 = owner
            local = x0 < 300.0
            for i, net in enumerate(sorted(nets)):
                if local:
                    lifted.append((owner, net))
                    continue
                ty = q(y1 + 3.0 + i * TRACK_PITCH)
                for other in self.child_boxes:
                    if other == owner:
                        continue
                    _on, ox0, oy0, ox1, oy1 = other
                    if oy0 > y1 - 0.5 and ox0 < x1 + 0.5 and ox1 > x0 - 0.5:
                        if ty + 1.0 > oy0:
                            raise RuntimeError(
                                f"escape {net} at {ty:.2f} hits child at {oy0:.2f}")
                track[(owner, net)] = ty
                escape_top = max(escape_top, ty)
                rise_x[(owner, net)] = None
        # Right-column escapes already occupy the band just above the top
        # child. Left-column tracks start above that band.
        lift0 = q(max(global_top, escape_top) + 4.0)
        for i, (owner, net) in enumerate(lifted):
            ty = q(lift0 + i * TRACK_PITCH)
            track[(owner, net)] = ty
            escape_top = max(escape_top, ty)
            _n, _x0, _y0, x1, y1 = owner
            pins = [x for named, x, _y, own in term_child if own == owner and named == net]
            px = pins[0]
            # A child above this one blocks a straight rise. Jog into the
            # strip that stays clear up to the top escape.
            cover_right = None
            for other in self.child_boxes:
                _on, ox0, oy0, ox1, _oy1 = other
                if oy0 > y1 - 0.5 and ox0 - 0.4 <= px <= ox1 + 0.4:
                    cover_right = ox1 if cover_right is None else max(cover_right, ox1)
            if cover_right is None:
                rise_x[(owner, net)] = px
            else:
                # Jog into the strip beside the child that covers this pin.
                local_i = sum(1 for other, named in rise_x if other == owner)
                jog = q(cover_right + 3.0 + local_i * TRACK_PITCH)
                if jog < min(x1, left_right) - 2.0:
                    rise_x[(owner, net)] = jog
                else:
                    raise RuntimeError(f"no clear rise for {net} on {_n}")
        for net, x, y, owner in term_child:
            ty = track[(owner, net)]
            rx = rise_x[(owner, net)]
            if rx is None:
                rx = x
            if abs(rx - x) >= 0.05:
                # Jog on Metal3. A Metal2 jog would cross the neighbouring
                # pin rise.
                jog_i = sum(1 for other, named in rise_x if other == owner and named < net)
                jog_y = q(owner[4] + 2.0 + jog_i * TRACK_PITCH)
                self.draw_m2(net, x - M2_HALF, min(y, jog_y) - M2_HALF,
                             x + M2_HALF, max(y, jog_y) + M2_HALF)
                self.place_via23(self.snap(x), jog_y)
                self.draw_m3_net(net, min(x, rx) - M3_HALF, jog_y - M3_HALF,
                                 max(x, rx) + M3_HALF, jog_y + M3_HALF)
                self.place_via23(self.snap(rx), jog_y)
                self.draw_m2(net, rx - M2_HALF, min(jog_y, ty) - M2_HALF,
                             rx + M2_HALF, max(jog_y, ty) + M2_HALF)
            else:
                self.draw_m2(net, rx - M2_HALF, min(y, ty) - M2_HALF,
                             rx + M2_HALF, max(y, ty) + M2_HALF)
            self.place_via23(self.snap(rx), ty)
            self.draw_m3_net(net, min(rx, side[net]) - M3_HALF, ty - M3_HALF,
                             max(rx, side[net]) + M3_HALF, ty + M3_HALF)
            self.place_via23(side[net], ty)
        nets = [n for n in by_net if n not in ("vdd", "vss")]
        nets.sort()
        track_y0 = q(escape_top + 6.0)
        rail_track = {net: q(track_y0 + i * TRACK_PITCH) for i, net in enumerate(nets)}
        vss_y = q(track_y0 + len(nets) * TRACK_PITCH + 1.2)
        vdd_y = q(vss_y + 5.0)
        for net in by_net:
            if net == "vss":
                rail = vss_y
            elif net == "vdd":
                rail = vdd_y
            else:
                rail = rail_track[net]
            lows = [ty for (owner, named), ty in track.items() if named == net]
            y0 = min(lows) if lows else rail
            self.draw_m2(net, side[net] - M2_HALF, min(y0, rail) - M2_HALF,
                         side[net] + M2_HALF, max(y0, rail) + M2_HALF)
            self.place_via23(side[net], rail)
            self.draw_m3_net(net, self.core[0] - 1.0, rail - M3_HALF,
                             side[net] + M3_HALF, rail + M3_HALF)
        self.vss_y = vss_y
        self.vdd_y = vdd_y
        self.track = rail_track
        self.track_top = vdd_y
        self.core[2] = max(self.core[2], max(side.values()) + 1.0)
        x0 = q(self.core[0] - 1.0)
        strap_a = self.snap(self.core[2] + 4.0)
        strap_b = self.snap(strap_a + 4.5)
        x1 = q(strap_b + 2.0)
        self.core[2] = max(self.core[2], x1)
        for net, rail in (("vss", vss_y), ("vdd", vdd_y)):
            self.tm2box(x0, rail - 1.1, x1, rail + 1.1)
            for xx in (strap_a, strap_b):
                self.place(self.c, self.vs2tm2, xx, rail)
                self.draw_m2(net, xx - 0.45, rail - 0.40, xx + 0.45, rail + 0.40)

    def pins_and_ring(self, ports: list[str]) -> None:
        # Pins sit in one north row. The old 1.4 um per port only added height.
        top = q(self.track_top + 8.0)
        fr = self.frame_pins(
            self.c, self.core[0] - 1.0, self.core[1] - 4.2,
            self.core[2] + 1.0, top, ring=True)
        px = q(fr["ox0"] + 6.0)
        for port in ports:
            self.pin_m2(self.c, px, fr["pin_n"], port)
            self.faces[port] = (px, fr["pin_n"])
            # Drop from the pin to the net rail or track.
            if port == "vss":
                rail = self.vss_y
            elif port == "vdd":
                rail = self.vdd_y
            else:
                # Port may be absent from terms if the netlist drops it.
                rail = None
                for net, _x, _y in self.terms:
                    if net == port:
                        rail = None
                        break
            px = q(px + (8.0 if port in ("vdd", "vss") else 6.0))
        # Pin drops run in the band above every rail. The drop column is
        # chosen after the terminal columns exist, so a pin cannot land on
        # a foreign Metal2 rise.
        pin_chan = q(self.faces[ports[0]][1] - 2.4)
        for port in ports:
            px, py = self.faces[port]
            if port == "vss":
                rail = self.vss_y
            elif port == "vdd":
                rail = self.vdd_y
            elif port in self.track:
                rail = self.track[port]
            else:
                continue
            # Straight Metal2 drop from the pin pad to the net rail.
            self.draw_m2(port, px - 0.30, min(py, rail) - 0.30,
                         px + 0.30, max(py, rail) + 0.30)
            self.place_via23(self.snap(px), rail)
        # Tie the vss rail to the ring on the west edge, outside the devices.
        gy = q(0.5 * (fr["iy0"] + fr["oy0"]))
        edge = self.snap(fr["ox0"] + 1.6)
        self._via12(self.c, self.vs12, edge, gy)
        self.draw_m2("vss", edge - M2_HALF, min(gy, self.vss_y) - M2_HALF,
                     edge + M2_HALF, max(gy, self.vss_y) + M2_HALF)
        self.place_via23(edge, self.vss_y)
        self.ring = fr

    def write(self, name: str, ports: list[str], subckts: list[str]) -> float:
        lines = [f"* {name} P3.12", f".subckt {name} " + " ".join(ports)]
        lines.extend(self.spice_lines)
        lines.append(".ends")
        for block in subckts:
            lines.append(block.rstrip())
        open(os.path.join(OUT, f"{name}.spice"), "w").write("\n".join(lines) + "\n")
        gds = os.path.join(OUT, f"{name}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        with open(os.path.join(OUT, f"{name}_pins.txt"), "w") as fh:
            for pin, (x, y) in sorted(self.faces.items()):
                fh.write(f"{pin} {x:.3f} {y:.3f}\n")
        ly = pya.Layout()
        ly.read(gds)
        for cell in ly.each_cell():
            if cell.name == name:
                continue
            for li in ly.layer_indexes():
                if ly.get_info(li).datatype != 25:
                    continue
                doomed = [s for s in cell.shapes(li).each() if s.is_text()]
                for s in doomed:
                    cell.shapes(li).erase(s)
        ly.write(os.path.join(OUT, f"{name}_lvs.gds"))
        bb = self.ly.cell(name).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        print(f"wrote {name} {bb.width():.2f} x {bb.height():.2f} um {area:.4f} mm2",
              flush=True)
        return area


def parse_kind_params(kind: str, rest: str):
    if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
        w = re.search(r"w=([0-9.]+)u", rest).group(1)
        ln = re.search(r"l=([0-9.]+)u", rest).group(1)
        ng = re.search(r"ng=([0-9]+)", rest).group(1)
        return w, ln, ng
    if kind == "resistor":
        return T.res_ohms(rest)
    if kind == "capacitor":
        return T.cap_pf(rest)
    return None


def build_ota() -> None:
    cells = T.parse_inc(INC)
    p = Pack()
    p.begin("rx_ctsd_ota")
    # The NMOS row holds six 16-finger devices. A second NMOS row keeps the
    # leaf near half that width. Row pitch leaves one channel per row.
    x = 8.0
    y_n1 = 8.0
    y_n2 = 56.0
    y_p = 104.0
    y_r = 140.0
    row_x = {"n1": x, "n2": x, "p": x, "r": x}
    nmos_row = "n1"
    nmos_limit = 150.0
    nmos_y = {"n1": y_n1, "n2": y_n2}
    for name, nodes, kind, rest in cells["rx_ctsd_ota"]:
        if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            w, ln, ng = parse_kind_params(kind, rest)
            if kind.endswith("nmos"):
                if nmos_row == "n1" and row_x["n1"] > nmos_limit:
                    nmos_row = "n2"
                row_x[nmos_row] = p.place_mos(
                    kind, w, ln, ng, row_x[nmos_row], nmos_y[nmos_row], nodes)
            else:
                row_x["p"] = p.place_mos(kind, w, ln, ng, row_x["p"], y_p, nodes)
        elif kind == "resistor":
            row_x["r"] = p.place_res(parse_kind_params(kind, rest), row_x["r"], y_r,
                                     [nodes[0], nodes[1], "vss"])
        elif kind == "capacitor":
            side = T.mim_side(parse_kind_params(kind, rest))
            right, _top = p.place_mim(side, row_x["r"], y_r, [nodes[0], nodes[1], "vss"])
            row_x["r"] = q(right + DEV_GAP)
        else:
            raise RuntimeError(kind)
    ports = ["inp", "inn", "outp", "outn", "vdd", "vss"]
    p.route(ports, None)
    p.pins_and_ring(ports)
    p.write("rx_ctsd_ota", ports, [])


def build_cmp() -> None:
    cells = T.parse_inc(INC)
    p = Pack()
    p.begin("rx_ctsd_cmp")
    x = 8.0
    y_m = 8.0
    # MOS Metal2 reaches about 24 um. The channel above that row needs
    # one Metal3 track per net before the standard-cell row.
    y_std = 50.0
    for name, nodes, kind, rest in cells["rx_ctsd_cmp"]:
        if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            w, ln, ng = parse_kind_params(kind, rest)
            x = p.place_mos(kind, w, ln, ng, x, y_m, nodes)
        elif kind == "resistor":
            x = p.place_res(parse_kind_params(kind, rest), x, y_m,
                            [nodes[0], nodes[1], "vss"])
        elif kind == "sg13g2_dfrbp_1":
            x = p.place_std(DFF_GDS, "sg13g2_dfrbp_1", DFF_PINS, x, y_std, nodes,
                            ["Q", "Q_N", "CLK", "D", "RESET_B", "VDD", "VSS"])
        elif kind == "sg13g2_buf_16":
            x = p.place_std(BUF_GDS, "sg13g2_buf_16", BUF_PINS, x, y_std, nodes,
                            ["X", "A", "VDD", "VSS"])
        else:
            raise RuntimeError(kind)
    ports = ["inp", "inn", "out", "outb", "clk", "vdd", "vss"]
    p.route(ports, None)
    p.pins_and_ring(ports)
    blocks = []
    for leaf in ("sg13g2_dfrbp_1", "sg13g2_buf_16"):
        blocks.append(open(os.path.join(OUT, f"{leaf}.spice")).read())
    p.write("rx_ctsd_cmp", ports, blocks)


def build_mim() -> None:
    # Six integrator capacitors. Pin names are the schematic nets.
    caps = (
        ("c1p", "x1p", "n1n"),
        ("c1n", "x1n", "n1p"),
        ("c2p", "x2p", "n2n"),
        ("c2n", "x2n", "n2p"),
        ("c3p", "x3p", "n3n"),
        ("c3n", "x3n", "n3p"),
    )
    p = Pack()
    p.begin("rx_ctsd_mim")
    ports = []
    for i, (tag, plus, minus) in enumerate(caps):
        col = i % 3
        row = i // 3
        # pcell origin is inset by the placement helper. Pitch is origin to origin.
        x = 8.0 + col * MIM_PITCH
        y = 8.0 + row * MIM_PITCH
        p.place_mim(MIM_SIDE, x, y, [plus, minus, "vss"])
        ports.extend([plus, minus])
    ports.append("vss")
    # Unique port order, vss last.
    seen = []
    for port in ports:
        if port not in seen:
            seen.append(port)
    p.route(seen, None)
    p.pins_and_ring(seen)
    p.write("rx_ctsd_mim", seen, [])


def build_passives() -> None:
    cells = T.parse_inc(INC)
    p = Pack()
    p.begin("rx_ctsd_pass")
    x_mos = 8.0
    x_r = 8.0
    # Resistors are tall. Their upper terminals sit above the MOS channel,
    # so the resistor row starts above that channel.
    y_mos = 8.0
    y_r = 56.0
    ports_used = set()
    for name, nodes, kind, rest in cells["rx_ctsd"]:
        if kind == "resistor":
            mapped = [nodes[0], nodes[1], "vss"]
            x_r = p.place_res(parse_kind_params(kind, rest), x_r, y_r, mapped)
            ports_used.update(mapped)
        elif kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            w, ln, ng = parse_kind_params(kind, rest)
            x_mos = p.place_mos(kind, w, ln, ng, x_mos, y_mos, nodes)
            ports_used.update(nodes)
        elif kind in ("rx_ctsd_ota", "rx_ctsd_cmp", "capacitor"):
            continue
        else:
            raise RuntimeError(kind)
    # One channel above the tallest resistor. A split row would put that
    # channel through the upper resistor terminals.
    p.cluster_gap = 80.0
    ports = [n for n in (
        "ainp", "ainn", "n1p", "n1n", "x1p", "x1n", "n2p", "n2n",
        "x2p", "x2n", "n3p", "n3n", "tap_p", "tap_n", "bit", "bitb",
        "vrefp", "vrefn", "vdd", "vss") if n in ports_used or n in ("vdd", "vss")]
    # Every resistor and switch terminal that leaves the leaf is a port.
    for net in sorted(ports_used):
        if net not in ports:
            ports.append(net)
    p.route(ports, None)
    p.pins_and_ring(ports)
    p.write("rx_ctsd_pass", ports, [])


def subckt_ports(name: str) -> list[str]:
    for line in open(os.path.join(OUT, f"{name}.spice")):
        if line.startswith(".subckt"):
            return line.split()[2:]
    raise RuntimeError(f"no subckt in {name}.spice")


def spice_inst(inst: str, cell: str, mapping: dict[str, str]) -> str:
    order = subckt_ports(cell)
    missing = [pin for pin in order if pin not in mapping]
    if missing:
        raise RuntimeError(f"{cell} map missing {missing}")
    return inst + " " + " ".join(mapping[pin] for pin in order) + " " + cell


def channel_gap(n_nets: int) -> float:
    """Gap above a pin row. One Metal3 track per net, plus clearance."""
    return q(8.0 + n_nets * TRACK_PITCH + 4.0)


def escape_gap(n_nets: int) -> float:
    """Gap above a child. One local Metal3 escape track per net."""
    return q(6.0 + n_nets * TRACK_PITCH + 3.0)


def cell_box(path: str, name: str) -> tuple[float, float]:
    ly = pya.Layout()
    ly.read(path)
    bb = ly.cell(name).bbox().to_dtype(ly.dbu)
    return bb.width(), bb.height()


def build_top() -> None:
    p = Pack()
    p.begin("rx_ctsd")
    mim_pins = subckt_ports("rx_ctsd_mim")
    # Parent nets for the MIM bank are the pin names themselves.
    mim_map = {pin: pin for pin in mim_pins}
    x0, y0 = 16.0, 16.0
    right, top = p.place_child(
        os.path.join(OUT, "rx_ctsd_mim.gds"), "rx_ctsd_mim",
        os.path.join(OUT, "rx_ctsd_mim_pins.txt"),
        x0, y0, mim_pins, mim_pins)
    mim_box = (x0, y0, right, top)
    # Left column: MIM, comparator, passives. Right column: three OTAs.
    # Each child escapes above itself, so the columns can sit side by side.
    cmp_w, cmp_h = cell_box(os.path.join(OUT, "rx_ctsd_cmp.gds"), "rx_ctsd_cmp")
    pass_w, pass_h = cell_box(os.path.join(OUT, "rx_ctsd_pass.gds"), "rx_ctsd_pass")
    cmp_pins = subckt_ports("rx_ctsd_cmp")
    cmp_map = {"inp": "x3p", "inn": "x3n", "out": "bit", "outb": "bitb",
               "clk": "clk", "vdd": "vdd", "vss": "vss"}
    y_cmp = q(top + escape_gap(len(mim_pins)))
    p.place_child(
        os.path.join(OUT, "rx_ctsd_cmp.gds"), "rx_ctsd_cmp",
        os.path.join(OUT, "rx_ctsd_cmp_pins.txt"),
        x0, y_cmp, [cmp_map[pin] for pin in cmp_pins], cmp_pins)
    cmp_top = max(box[4] for box in p.child_boxes if box[0] == "rx_ctsd_cmp")
    pass_pins = subckt_ports("rx_ctsd_pass")
    pass_map = {pin: pin for pin in pass_pins}
    y_pass = q(cmp_top + escape_gap(len(cmp_pins)))
    p.place_child(
        os.path.join(OUT, "rx_ctsd_pass.gds"), "rx_ctsd_pass",
        os.path.join(OUT, "rx_ctsd_pass_pins.txt"),
        x0, y_pass, pass_pins, pass_pins)
    ota_pins = subckt_ports("rx_ctsd_ota")
    ota_maps = {
        "x1": {"inp": "n1p", "inn": "n1n", "outp": "x1p", "outn": "x1n",
               "vdd": "vdd", "vss": "vss"},
        "x2": {"inp": "n2p", "inn": "n2n", "outp": "x2p", "outn": "x2n",
               "vdd": "vdd", "vss": "vss"},
        "x3": {"inp": "n3p", "inn": "n3n", "outp": "x3p", "outn": "x3n",
               "vdd": "vdd", "vss": "vss"},
    }
    ota_w, ota_h = cell_box(os.path.join(OUT, "rx_ctsd_ota.gds"), "rx_ctsd_ota")
    x_ota = q(right + 8.0)
    y_ota = y0
    for tag in ("x1", "x2", "x3"):
        nodes = [ota_maps[tag][pin] for pin in ota_pins]
        _r, t = p.place_child(
            os.path.join(OUT, "rx_ctsd_ota.gds"), "rx_ctsd_ota",
            os.path.join(OUT, "rx_ctsd_ota_pins.txt"),
            x_ota, y_ota, nodes, ota_pins)
        y_ota = q(t + escape_gap(len(ota_pins)))
    ports = ["ainp", "ainn", "bit", "bitb", "clk", "vrefp", "vrefn", "vdd", "vss"]
    del mim_box, cmp_w, pass_w, ota_w, ota_h
    p.route_escape()
    p.pins_and_ring(ports)
    blocks = []
    for leaf in ("rx_ctsd_ota", "rx_ctsd_cmp", "rx_ctsd_mim", "rx_ctsd_pass"):
        blocks.append(open(os.path.join(OUT, f"{leaf}.spice")).read())
    # Parent spice instantiates the packed leaves in subckt port order.
    p.spice_lines = [
        spice_inst("Xx1", "rx_ctsd_ota", ota_maps["x1"]),
        spice_inst("Xx2", "rx_ctsd_ota", ota_maps["x2"]),
        spice_inst("Xx3", "rx_ctsd_ota", ota_maps["x3"]),
        spice_inst("Xxcmp", "rx_ctsd_cmp", cmp_map),
        spice_inst("Xmim", "rx_ctsd_mim", mim_map),
        spice_inst("Xpass", "rx_ctsd_pass", pass_map),
    ]
    p.write("rx_ctsd", ports, blocks)


def main() -> int:
    only_top = len(sys.argv) > 1 and sys.argv[1] == "top"
    if not only_top:
        print("=== rx_ctsd_ota ===", flush=True)
        build_ota()
        print("=== rx_ctsd_cmp ===", flush=True)
        build_cmp()
        print("=== rx_ctsd_mim ===", flush=True)
        build_mim()
        print("=== rx_ctsd_pass ===", flush=True)
        build_passives()
    print("=== rx_ctsd ===", flush=True)
    build_top()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
