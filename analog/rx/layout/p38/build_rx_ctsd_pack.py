#!/usr/bin/env python3
"""P3.13 rx_ctsd parent arrangement, substrate ties and TopMetal grid [GDS].

Devices sit in rows inside one leaf per function. Each leaf draws one
substrate ring around its device group. Per-device substrate taps are
removed. NMOS bulk lands on one row tap that the ring also ties to vss.
MIM plates stay at the legal pcell pitch. Supplies use TopMetal2.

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
# Gate hook M1 ends 2.80 um west of Activ. place_mos adds 3.40 um, so a
# returned gap of 0 leaves 3.40 um Activ to Activ and 0.60 um past the hook.
# Stock pcell gap 0 fails Cnt.b and M1.b. Gap 0.21 passes, but that probe
# has no west gate hook. Shared diffusion is not used.
DEV_GAP = 0.0
# A resistor terminal rise has to jog beside the body. 1.80 um clears
# the neighbour pad and leaves a Metal2 stub column.
RES_GAP = 3.20
GATE_LEAD = 3.40
# Source stub sits 1.20 um below Activ. Ring gap 1.80 um clears that stub.
# NW.f1 is 0.62 um. Act.b is 0.21 um. Ring width 0.40 um covers Cnt.c.
RING_GAP = 1.80
RING_W = 0.40
PIN_OUT = 0.50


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
        self.cluster_gap = 8.0
        self.bulk_tap = None
        self.row_bands = []
        self._row_term0 = 0
        self.child_boxes = []
        self.pin_edge = "north"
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
        self.m5 = self.ly.layer(67, 0)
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

    def m5box(self, x0, y0, x1, y1) -> None:
        self.c.shapes(self.m5).insert(pya.DBox(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def draw_via(self, layer: int, x: float, y: float) -> None:
        # Via2, Via3 and Via4 are 0.19 um. Endcap enclosure is 0.05 um.
        half = 0.095
        self.c.shapes(self.ly.layer(layer, 0)).insert(pya.DBox(
            x - half, y - half, x + half, y + half))

    def metal_pad(self, layer, x: float, y: float, half: float = 0.20) -> None:
        self.c.shapes(layer).insert(pya.DBox(
            x - half, y - half, x + half, y + half))

    def begin_row(self) -> None:
        self._row_term0 = len(self.terms)

    def end_row(self) -> None:
        ys = [y for _n, _x, y in self.terms[self._row_term0:]]
        if ys:
            self.row_bands.append((min(ys), max(ys)))

    def place_bulk_tap(self, x: float, y: float) -> float:
        """One p+ tap for the substrate devices of this leaf."""
        ptap = self.pcell("ptap1", {"w": "1u", "l": "1u"})
        bb, _tt = self.place(self.c, ptap, x, y)
        tx = q(0.5 * (bb.left + bb.right))
        ty = q(0.5 * (bb.bottom + bb.top))
        self._via12(self.c, self.vs12, tx, ty)
        self.bulk_tap = (tx, ty)
        self.note(bb.left - 0.2, bb.bottom - 0.2, bb.right + 0.2, bb.top + 0.2)
        return q(bb.right + RES_GAP)

    def next_row_y(self, y_row: float, y_hi: float) -> float:
        """Y of the next row. One Metal3 track per net of this row."""
        ys = [y for _n, _x, y in self.terms if y_row - 1.0 <= y <= y_hi]
        nets = {n for n, _x, y in self.terms if y_row - 1.0 <= y <= y_hi}
        top = max(ys) if ys else y_row
        # Drain Metal2 reaches above the upper terminal. The route check
        # uses the drawn Metal2 top, which sits above the terminal.
        # The next row source stub sits below its terminal.
        base = top + 4.0
        return q(base + max(1, len(nets)) * TRACK_PITCH + 4.0)

    def place_mos(self, kind: str, w: str, length: str, ng: str,
                  x: float, y: float, nodes: list[str]) -> float:
        pcell = "nmos" if kind.endswith("nmos") else "pmos"
        ng_draw = mos_ng(w, ng)
        dev = self.pcell(pcell, {
            "w": f"{w}u", "l": f"{length}u", "ng": ng_draw, "m": 1,
            "guardRingType": "none",
        })
        # Gate contact sits west of Activ. Leave that margin inside x.
        bb, t = self.place(self.c, dev, x + GATE_LEAD, y)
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
            # One n-well tap beside the device. Activ space is 0.21 um.
            # 0.70 um leaves room for the tap M1 and the drawn NWell.
            ntap = self.pcell("ntap1", {"w": "1u", "l": "1u"})
            bb_t, _tt = self.place(self.c, ntap, bb.right + 0.70, bb.bottom)
            bulk_x = q(0.5 * (bb_t.left + bb_t.right))
            bulk_y = q(0.5 * (bb_t.bottom + bb_t.top))
            well_right = bb_t.right + 0.4
            self.c.shapes(self.ly.layer(31, 0)).insert(pya.DBox(
                bb.left - 0.4, min(bb.bottom, bb_t.bottom) - 0.4,
                well_right, max(bb.top, bb_t.top) + 0.4))
            self._via12(self.c, self.vs12, bulk_x, bulk_y)
            # The drawn NWell ends 0.40 um past the tap. The next device
            # starts after that edge. A resistor placed on the tap edge
            # sat under this NWell and shorted vdd to vss in KLayout LVS.
            right = well_right + 0.62
        else:
            if self.bulk_tap is None:
                raise RuntimeError("nmos bulk tap is not placed")
            bulk_x, bulk_y = self.bulk_tap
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
        if pcell == "pmos":
            return q(right)
        return q(right + DEV_GAP)

    def place_res(self, ohms: float, x: float, y: float, nodes: list[str]) -> float:
        kind, w, length = res_geom(ohms)
        dev = self.pcell(kind, {
            "R": f"{ohms:g}", "w": f"{w:g}u", "l": f"{length:g}u",
            "b": 0, "Calculate": "R", "guardRingType": "none",
        })
        # rhigh and rppd boxes start 0.20 um left of the placement origin.
        bb, t = self.place(self.c, dev, x + 0.30, y)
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
        # Body is the substrate. The leaf tap and the ring tie it to gnd.
        if self.bulk_tap is None:
            raise RuntimeError("resistor bulk tap is not placed")
        tx, ty = self.bulk_tap
        self.add_term(gnd, tx, ty)
        self.spice_lines.append(
            f"R{len(self.spice_lines)} {a} {b} {gnd} {kind} "
            f"w={w:g}u l={length:g}u ps=0u b=0 m=1")
        self.note(bb.left - 0.3, bb.bottom - 0.3, bb.right + 0.3, bb.top + 0.3)
        return q(bb.right + RES_GAP)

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
        return q(x + bb.width() + RES_GAP)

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
                # Skip only the pad that holds this terminal. A 0.45 um
                # window also hid a foreign Metal2 rise 0.06 um away.
                if c0 - 0.02 <= nx <= c1 + 0.02 and d0 - 0.02 <= ny <= d1 + 0.02:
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

    def heal_m2_gaps(self) -> None:
        """Join same-net Metal2 that sits closer than the 0.21 um space."""
        gap = 0.21
        items = list(self.m2_drawn)
        for i, (n1, a0, b0, a1, b1) in enumerate(items):
            if n1 == "_geom":
                continue
            for n2, c0, d0, c1, d1 in items[i + 1:]:
                if n2 != n1 and not (
                        n2 == "_geom" and self.geom_on_net(n1, c0, d0, c1, d1)):
                    continue
                # Horizontal gap, vertical overlap.
                if b0 < d1 and d0 < b1:
                    if a1 < c0 and c0 - a1 < gap:
                        y0, y1 = max(b0, d0), min(b1, d1)
                        if y1 - y0 < 0.16:
                            y0, y1 = 0.5 * (y0 + y1) - 0.10, 0.5 * (y0 + y1) + 0.10
                        if not self.conflict(n1, a1, y0, c0, y1):
                            self.draw_m2(n1, a1, y0, c0, y1)
                    elif c1 < a0 and a0 - c1 < gap:
                        y0, y1 = max(b0, d0), min(b1, d1)
                        if y1 - y0 < 0.16:
                            y0, y1 = 0.5 * (y0 + y1) - 0.10, 0.5 * (y0 + y1) + 0.10
                        if not self.conflict(n1, c1, y0, a0, y1):
                            self.draw_m2(n1, c1, y0, a0, y1)
                # Vertical gap, horizontal overlap.
                if a0 < c1 and c0 < a1:
                    if b1 < d0 and d0 - b1 < gap:
                        x0, x1 = max(a0, c0), min(a1, c1)
                        if x1 - x0 < 0.16:
                            x0, x1 = 0.5 * (x0 + x1) - 0.10, 0.5 * (x0 + x1) + 0.10
                        if not self.conflict(n1, x0, b1, x1, d0):
                            self.draw_m2(n1, x0, b1, x1, d0)
                    elif d1 < b0 and b0 - d1 < gap:
                        x0, x1 = max(a0, c0), min(a1, c1)
                        if x1 - x0 < 0.16:
                            x0, x1 = 0.5 * (x0 + x1) - 0.10, 0.5 * (x0 + x1) + 0.10
                        if not self.conflict(n1, x0, d1, x1, b0):
                            self.draw_m2(n1, x0, d1, x1, b0)

    def route(self, ports: list[str], mim_box: tuple[float, float, float, float] | None) -> None:
        """Row channels on Metal3, one Metal2 column per net on the right."""
        self.seed_m2()
        ys = sorted({round(y, 1) for _n, _x, y in self.terms})
        clusters = []
        if self.row_bands:
            for lo, hi in self.row_bands:
                group = [y for y in ys if lo - 0.15 <= y <= hi + 0.15]
                if group:
                    clusters.append(group)
        elif ys:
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
        x_side0 = q(self.core[2] + 1.60)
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
            base = q(m2_top + 1.00)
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
                        # Via2 centres need 0.41 um. A stub on this track
                        # must not land beside a via that is already down.
                        if not self.via_clear(self.snap(cand), ty):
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
        track_y0 = q(max(self.core[3], last_track) + 1.60)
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
            if net not in side:
                continue
            # The rail drawn above ends at the side column. Carry Metal3
            # out to the TopMetal2 strap so the strap is on the supply net.
            self.draw_m3_net(net, side[net] - M3_HALF, rail - M3_HALF,
                             strap_b + 0.40, rail + M3_HALF)
            self.tm2box(x0, rail - 1.1, x1, rail + 1.1)
            for xx in (strap_a, strap_b):
                # The TopMetal2 stack already contains Via2. A second stack
                # on the same point fails Via2 spacing.
                self.place(self.c, self.vs2tm2, xx, rail)
                self.draw_m2(net, xx - 0.45, rail - 0.40, xx + 0.45, rail + 0.40)
        self.heal_m2_gaps()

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
            if net not in side:
                continue
            self.draw_m3_net(net, side[net] - M3_HALF, rail - M3_HALF,
                             strap_b + 0.40, rail + M3_HALF)
            self.tm2box(x0, rail - 1.1, x1, rail + 1.1)
            for xx in (strap_a, strap_b):
                self.place(self.c, self.vs2tm2, xx, rail)
                self.draw_m2(net, xx - 0.45, rail - 0.40, xx + 0.45, rail + 0.40)
        self.heal_m2_gaps()

    def _pin_rail(self, port: str) -> float | None:
        if port == "vss":
            return self.vss_y
        if port == "vdd":
            return self.vdd_y
        if port in self.track:
            return self.track[port]
        return None

    def draw_m4_net(self, x0, y0, x1, y1) -> None:
        self.m4box(x0, y0, x1, y1)

    def _leaf_m4(self) -> list[tuple[float, float, float, float]]:
        boxes = []
        it = self.c.begin_shapes_rec(self.m4)
        while not it.at_end():
            shape = it.shape()
            if shape.is_box() or shape.is_polygon() or shape.is_path():
                trans = it.trans
                trans = trans() if callable(trans) else trans
                b = shape.bbox().transformed(trans).to_dtype(self.ly.dbu)
                boxes.append((b.left, b.bottom, b.right, b.top))
            it.next()
        return boxes

    def _m4_clear(self, x0, y0, x1, y1, boxes, gap=0.22) -> bool:
        for left, bottom, right, top in boxes:
            if x1 + gap <= left or right + gap <= x0 or y1 + gap <= bottom or top + gap <= y0:
                continue
            return False
        return True

    def route_abut(self) -> None:
        """Side pins escape on Metal3. Streets are Metal4. Rails are Metal5.

        A Metal4 escape crossed every Metal4 street and shorted the signal
        nets. Each layer change gets a via only at the intended crossing.
        Left-column pins leave to the west. OTA pins leave to the east.
        Supplies stay on TopMetal2.
        """
        self.seed_m2()
        by_net: dict[str, list[tuple[float, float]]] = {}
        for net, x, y in self.terms:
            by_net.setdefault(net, []).append((x, y))
        half = 0.20
        # M4 width 0.40. M4.b is 0.21. Pitch 1.20 leaves 0.80 um.
        pitch = 1.20
        mid = 0.5 * (self.core[0] + self.core[2])
        signal = sorted(net for net in by_net if net not in ("vdd", "vss"))
        left_pins = [x for net, x, _y in self.terms if x < mid and net not in ("vdd", "vss")]
        right_pins = [x for net, x, _y in self.terms if x >= mid and net not in ("vdd", "vss")]
        left_ys = [y for net, x, y in self.terms if x < mid and net not in ("vdd", "vss")]
        right_ys = [y for net, x, y in self.terms if x >= mid and net not in ("vdd", "vss")]
        for side_ys in (left_ys, right_ys):
            ordered = sorted(side_ys)
            for ya, yb in zip(ordered, ordered[1:]):
                if yb - ya < 0.45:
                    raise RuntimeError(f"side pins share y {ya:.3f} {yb:.3f}")
        left_street0 = q(min(left_pins) - 4.0)
        right_street0 = q(max(right_pins) + 4.0)
        left_street = {}
        right_street = {}
        li = ri = 0
        for net in signal:
            xs = [x for x, _y in by_net[net]]
            if any(x < mid for x in xs):
                left_street[net] = q(left_street0 - li * pitch)
                li += 1
            if any(x >= mid for x in xs):
                right_street[net] = q(right_street0 + ri * pitch)
                ri += 1
        channel = q(self.core[3] + 2.0)
        track = {net: q(channel + 2.0 + i * pitch) for i, net in enumerate(signal)}
        vss_y = q(channel + 2.0 + len(signal) * pitch + 2.0)
        vdd_y = q(vss_y + 6.0)
        m3 = self.ly.layer(30, 0)
        for net in signal:
            rail = track[net]
            ys = []
            for x, y in by_net[net]:
                street = left_street[net] if x < mid else right_street[net]
                # Leaf pin is Metal2. Drop it to the Metal3 escape.
                self.place(self.c, self.vs23, self.snap(x), self.snap(y))
                self.draw_m3(min(x, street) - half, y - half,
                             max(x, street) + half, y + half)
                self.metal_pad(m3, street, y)
                self.draw_via(49, street, y)
                self.metal_pad(self.m4, street, y)
                ys.append(y)
            streets = [s for s in (left_street.get(net), right_street.get(net)) if s is not None]
            for street in streets:
                self.draw_m4_net(street - half, min(ys) - half,
                                 street + half, rail + half)
                self.draw_via(66, street, rail)
                self.metal_pad(self.m4, street, rail)
                self.metal_pad(self.m5, street, rail)
            self.m5box(min(streets) - half, rail - half, max(streets) + half, rail + half)
        self.vss_y = vss_y
        self.vdd_y = vdd_y
        self.track = track
        self.track_top = vdd_y
        self.rail_half = half
        self.street_x = list(left_street.values()) + list(right_street.values())
        if left_street:
            self.core[0] = min(self.core[0], min(left_street.values()) - 2.0)
        if right_street:
            self.core[2] = max(self.core[2], max(right_street.values()) + 2.0)
        self.core[3] = max(self.core[3], vdd_y)
        self.supply_grid()

    def supply_grid(self) -> None:
        """Join each leaf TopMetal2 strap to a parent TopMetal2 rail.

        The leaf strap is already TopMetal2. The parent bar overlaps that strap,
        and a TopMetal2 via stack lands on the overlap.
        """
        straps = {"vdd": [], "vss": []}
        for inst in self.c.each_inst():
            if not inst.cell.name.startswith("rx_ctsd_"):
                continue
            local = []
            it = inst.cell.begin_shapes_rec(self.tm2)
            while not it.at_end():
                shape = it.shape()
                if shape.is_box() or shape.is_polygon() or shape.is_path():
                    trans = it.trans
                    trans = trans() if callable(trans) else trans
                    b = shape.bbox().transformed(trans).transformed(inst.trans).to_dtype(self.ly.dbu)
                    if b.width() > 8.0:
                        local.append(b)
                it.next()
            local.sort(key=lambda b: 0.5 * (b.bottom + b.top))
            if not local:
                continue
            # The lower long strap is vss. A leaf with vdd has a second strap above it.
            straps["vss"].append(local[0])
            if len(local) > 1:
                straps["vdd"].append(local[-1])
        # vss collector stays left of the leaves. A right-side collector
        # crossed the vdd straps and shorted the supplies.
        vss_x1 = q(min(b.left for b in straps["vss"]) - 3.5)
        vss_x0 = q(vss_x1 - 4.0)
        vdd_x0 = q(self.core[2] + 3.5)
        vdd_x1 = q(vdd_x0 + 4.0)
        for b in straps["vss"]:
            self.tm2box(vss_x0, b.bottom, b.right, b.top)
        self.tm2box(vss_x0, min(b.bottom for b in straps["vss"]),
                    vss_x1, max(self.vss_y + 1.1, max(b.top for b in straps["vss"])))
        self.tm2box(vss_x0, self.vss_y - 1.1, q(self.core[2]), self.vss_y + 1.1)
        for b in straps["vdd"]:
            self.tm2box(b.left, b.bottom, vdd_x1, b.top)
        self.tm2box(vdd_x0, min(b.bottom for b in straps["vdd"]),
                    vdd_x1, max(self.vdd_y + 1.1, max(b.top for b in straps["vdd"])))
        self.tm2box(vss_x0, self.vdd_y - 1.1, vdd_x1, self.vdd_y + 1.1)
        self.core[0] = min(self.core[0], vss_x0)
        self.core[2] = max(self.core[2], vdd_x1)
        self.tm1_grid(straps, vss_x0, vss_x1, vdd_x0, vdd_x1)

    def tm1_grid(self, straps, vss_x0, vss_x1, vdd_x0, vdd_x1) -> None:
        """TopMetal1 straps over the non-MIM leaves, tied to TopMetal2.

        MIM TopMetal1 is the capacitor plate. The parent grid stays off that
        leaf. TopVia2 joins each TopMetal1 strap to the TopMetal2 strap.
        The vss collector stops at the vss rail. The vdd collector stops at
        the vdd rail. A via on the wrong rail shorted the supplies.
        """
        tm1 = self.ly.layer(126, 0)
        stack = self.pcell("via_stack", {
            "b_layer": "TopMetal1", "t_layer": "TopMetal2",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 1, "vt1_rows": 1,
        })
        # TM1.a and TM1.b are 1.64 um. Width 1.80 um clears both.
        half = 0.90
        mim_box = None
        for inst in self.c.each_inst():
            if inst.cell.name == "rx_ctsd_mim":
                mim_box = inst.bbox().to_dtype(self.ly.dbu)

        def draw_strap(x0, x1, y):
            self.c.shapes(tm1).insert(pya.DBox(min(x0, x1), y - half, max(x0, x1), y + half))

        def stitch(x0, x1, y):
            x = min(x0, x1) + 4.0
            while x < max(x0, x1) - 4.0:
                self.place(self.c, stack, self.snap(x), self.snap(y))
                x += 20.0

        for b in straps["vss"]:
            y = 0.5 * (b.bottom + b.top)
            # Collector via sits on the TopMetal2 collector, left of the leaves.
            self.place(self.c, stack, self.snap(0.5 * (vss_x0 + vss_x1)), self.snap(y))
            if mim_box is not None and mim_box.overlaps(b):
                continue
            # Stay on this leaf. A strap drawn to the left collector
            # crossed the MIM TopMetal1 plate.
            draw_strap(b.left, b.right, y)
            if b.right < 200.0:
                draw_strap(vss_x1, b.left, y)
            stitch(b.left, b.right, y)
        for b in straps["vdd"]:
            y = 0.5 * (b.bottom + b.top)
            self.place(self.c, stack, self.snap(0.5 * (vdd_x0 + vdd_x1)), self.snap(y))
            if mim_box is not None and mim_box.overlaps(b):
                continue
            draw_strap(b.left, b.right, y)
            if b.left > 200.0:
                draw_strap(b.right, vdd_x0, y)
            stitch(b.left, b.right, y)
        vss_y0 = min(b.bottom for b in straps["vss"])
        vdd_y0 = min(b.bottom for b in straps["vdd"])
        self.c.shapes(tm1).insert(pya.DBox(vss_x0, vss_y0, vss_x1, self.vss_y + 1.1))
        self.c.shapes(tm1).insert(pya.DBox(vdd_x0, vdd_y0, vdd_x1, self.vdd_y + 1.1))
        self.place(self.c, stack, self.snap(0.5 * (vss_x0 + vss_x1)), self.snap(self.vss_y))
        self.place(self.c, stack, self.snap(0.5 * (vdd_x0 + vdd_x1)), self.snap(self.vdd_y))

    def substrate_ties(self) -> None:
        """p+ taps inside each leaf ring, strapped to the ring Metal1.

        The ring is already vss. A tap on the ring contact row failed Cnt.b.
        The tap Activ butts the inner ring edge. Contacts stay 0.32 um from
        the ring contacts. Cnt.b is 0.18 um.
        """
        tap = self.pcell("ptap1", {"w": "2u", "l": "2u"})
        m1 = self.ly.layer(8, 0)
        placed: list[tuple[float, float]] = []
        for inst in list(self.c.each_inst()):
            if not inst.cell.name.startswith("rx_ctsd_"):
                continue
            acts = pya.Region(inst.cell.begin_shapes_rec(self.ly.layer(1, 0))).merged()
            ring = None
            best = -1.0
            for poly in acts.each():
                box = poly.bbox()
                score = box.width() * box.height()
                if score > best:
                    best = score
                    ring = box
            if ring is None:
                continue
            rb = ring.transformed(inst.trans).to_dtype(self.ly.dbu)
            inner_l = rb.left + RING_W
            inner_b = rb.bottom + RING_W
            inner_r = rb.right - RING_W
            inner_t = rb.top - RING_W
            mid_x = 0.5 * (rb.left + rb.right)
            mid_y = 0.5 * (rb.bottom + rb.top)
            # Activ origin. The tap overlaps the ring by 0.10 um so the
            # Activ merges. A butt joint left a 0.002 um gap and failed Act.b.
            ov = 0.10
            # The ptap sub! label sits 0.01 um above the Activ origin.
            # A top-edge tap put that label on the vdd TopMetal2 strap, and
            # Magic tied vdd to substrate. Drop the top taps 4 um into the hole.
            top_drop = 4.0
            spots = [
                (inner_l - ov, inner_b - ov, rb.left + 0.5 * RING_W, rb.bottom + 0.5 * RING_W),
                (inner_r - 2.0 + ov, inner_b - ov, rb.right - 0.5 * RING_W, rb.bottom + 0.5 * RING_W),
                (inner_l - ov, inner_t - 2.0 + ov - top_drop, rb.left + 0.5 * RING_W, rb.top - 0.5 * RING_W),
                (inner_r - 2.0 + ov, inner_t - 2.0 + ov - top_drop, rb.right - 0.5 * RING_W, rb.top - 0.5 * RING_W),
                (mid_x - 1.0, inner_b - ov, mid_x, rb.bottom + 0.5 * RING_W),
                (mid_x - 1.0, inner_t - 2.0 + ov - top_drop, mid_x, rb.top - 0.5 * RING_W),
                (inner_l - ov, mid_y - 1.0, rb.left + 0.5 * RING_W, mid_y),
                (inner_r - 2.0 + ov, mid_y - 1.0, rb.right - 0.5 * RING_W, mid_y),
            ]
            for ax, ay, rx, ry in spots:
                cx = ax + 1.0
                cy = ay + 1.0
                if any(abs(cx - px) < 3.0 and abs(cy - py) < 3.0 for px, py in placed):
                    continue
                ax = self.snap(ax)
                ay = self.snap(ay)
                cx = ax + 1.0
                cy = ay + 1.0
                self.place(self.c, tap, ax, ay)
                placed.append((cx, cy))
                # Cover the snapped tap Metal1 and the ring Metal1.
                # The tap Metal1 is inset 0.20 um from the Activ origin.
                if abs(rx - cx) >= abs(ry - cy):
                    x0, x1 = min(rx, ax) - 0.20, max(rx, ax + 2.0)
                    y0, y1 = ay + 0.10, ay + 1.90
                else:
                    x0, x1 = ax + 0.10, ax + 1.90
                    y0, y1 = min(ry, ay) - 0.20, max(ry, ay + 2.0)
                self.c.shapes(m1).insert(pya.DBox(
                    min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def parent_pins(self, ports: list[str]) -> None:
        """Top pins on the parent Metal4 tracks. Supplies land on the TopMetal2 rail."""
        pin_y = q(self.track_top + 4.0)
        px = q(self.core[0] + 8.0)
        for port in ports:
            # A top-pin via stack on a street x joins that street to the pin rail.
            while any(abs(px - street) < 1.20 for street in getattr(self, "street_x", [])):
                px = q(px + 1.00)
            if port == "vss":
                rail = self.vss_y
            elif port == "vdd":
                rail = self.vdd_y
            else:
                rail = self.track[port]
            self.pin_m2(self.c, px, pin_y, port)
            self.faces[port] = (px, pin_y)
            if port in ("vdd", "vss"):
                self.place(self.c, self.vs2tm2, self.snap(px), self.snap(rail))
                self.draw_m2(port, px - 0.30, min(pin_y, rail) - 0.30,
                             px + 0.30, max(pin_y, rail) + 0.30)
            else:
                # Signal rail is Metal5. Stack the top pin down to that rail.
                self.draw_m2(port, px - 0.30, min(pin_y, rail) - 0.30,
                             px + 0.30, max(pin_y, rail) + 0.30)
                # IHP Via2 is 29/0. Layer 19/0 is Via1.
                self.draw_via(29, px, rail)
                self.metal_pad(self.ly.layer(30, 0), px, rail)
                self.draw_via(49, px, rail)
                self.metal_pad(self.m4, px, rail)
                self.draw_via(66, px, rail)
                self.metal_pad(self.m5, px, rail)
                # The rail drawn between the streets may stop short of the pin.
                self.m5box(self.core[0], rail - self.rail_half,
                           self.core[2], rail + self.rail_half)
            px = q(px + 8.0)
        self.core[3] = max(self.core[3], pin_y)

    def pins_and_ring(self, ports: list[str]) -> None:
        # Side pins leave the north and south ring edges free to abut.
        # Each pin sits on its own rail y, outside the ring.
        top = q(max(self.core[3], self.track_top) + 0.40)
        fr = self.frame_pins(
            self.c, self.core[0] - 0.40, self.core[1] - 0.40,
            self.core[2] + 0.40, top, ring=True,
            gap=RING_GAP, ring_w=RING_W)
        if self.pin_edge == "west":
            pin_x = q(fr["ox0"] - PIN_OUT)
        elif self.pin_edge == "east":
            pin_x = q(fr["ox1"] + PIN_OUT)
        else:
            raise RuntimeError(f"pin edge {self.pin_edge}")
        placed = []
        for port in ports:
            rail = self._pin_rail(port)
            if rail is None:
                raise RuntimeError(f"no rail for pin {port}")
            pin_y = rail
            # Metal2 cannot cross the leaf at the rail y. The side columns
            # are Metal2. Extend the rail on Metal3 to a via beside the ring,
            # then a short Metal2 stub reaches the pin.
            if self.pin_edge == "west":
                via_x = self.snap(fr["ox0"] + RING_W + 1.0)
                step = 0.50
                rail_join = self.core[0] - 1.0
            else:
                via_x = self.snap(fr["ox1"] - RING_W - 1.0)
                step = -0.50
                rail_join = self.side.get(port, self.core[2])
            for _step in range(40):
                stub_ok = not self.conflict(
                    port, min(pin_x, via_x) - 0.30, pin_y - 0.30,
                    max(pin_x, via_x) + 0.30, pin_y + 0.30)
                if stub_ok and self.via_clear(via_x, pin_y):
                    break
                via_x = self.snap(via_x + step)
            else:
                raise RuntimeError(f"no pin via site for {port}")
            self.pin_m2(self.c, pin_x, pin_y, port)
            self.faces[port] = (pin_x, pin_y)
            self.draw_m3_net(port, min(rail_join, via_x), pin_y - M3_HALF,
                             max(rail_join, via_x), pin_y + M3_HALF)
            self.draw_m2(port, min(pin_x, via_x) - 0.30, pin_y - 0.30,
                         max(pin_x, via_x) + 0.30, pin_y + 0.30)
            self.place_via23(via_x, pin_y)
            placed.append(port)
        del placed
        # Pin stubs are drawn after route(). Join same-net Metal2 left closer
        # than 0.21 um, including the supply strap pads.
        self.heal_m2_gaps()
        # Tie the vss rail to the ring on the edge opposite the pins.
        gy = q(0.5 * (fr["iy0"] + fr["oy0"]))
        if self.pin_edge == "west":
            edge = self.snap(fr["ox1"] - 1.6)
        else:
            edge = self.snap(fr["ox0"] + 1.6)
        self._via12(self.c, self.vs12, edge, gy)
        self.draw_m2("vss", edge - M2_HALF, min(gy, self.vss_y) - M2_HALF,
                     edge + M2_HALF, max(gy, self.vss_y) + M2_HALF)
        self.place_via23(edge, self.vss_y)
        self.ring = fr

    def write(self, name: str, ports: list[str], subckts: list[str]) -> float:
        lines = [f"* {name} P3.13", f".subckt {name} " + " ".join(ports)]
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
    p.pin_edge = "east"
    # The NMOS row holds six 16-finger devices. A second NMOS row keeps the
    # leaf near half that width. Row pitch leaves one channel per row.
    x = 8.0
    y_n1 = 6.0
    row_x = {"n1": x, "n2": x, "p": x, "r": x}
    nmos_row = "n1"
    nmos_limit = 150.0
    nmos_y = {"n1": y_n1, "n2": None}
    p.begin_row()
    row_x["n1"] = p.place_bulk_tap(x, y_n1)
    pending = []
    for item in cells["rx_ctsd_ota"]:
        pending.append(item)
    # Place NMOS first so the second row Y follows the first-row channel.
    for name, nodes, kind, rest in pending:
        if kind != "sg13_lv_nmos":
            continue
        w, ln, ng = parse_kind_params(kind, rest)
        if nmos_row == "n1" and row_x["n1"] > nmos_limit:
            p.end_row()
            nmos_row = "n2"
            nmos_y["n2"] = p.next_row_y(y_n1, y_n1 + 20.0)
            p.begin_row()
            row_x["n2"] = p.place_bulk_tap(x, nmos_y["n2"])
        row_x[nmos_row] = p.place_mos(
            kind, w, ln, ng, row_x[nmos_row], nmos_y[nmos_row], nodes)
    p.end_row()
    y_last_n = nmos_y["n2"] if nmos_y["n2"] is not None else y_n1
    y_p = p.next_row_y(y_last_n, y_last_n + 20.0)
    p.begin_row()
    for name, nodes, kind, rest in pending:
        if kind != "sg13_lv_pmos":
            continue
        w, ln, ng = parse_kind_params(kind, rest)
        row_x["p"] = p.place_mos(kind, w, ln, ng, row_x["p"], y_p, nodes)
    p.end_row()
    y_r = p.next_row_y(y_p, y_p + 24.0)
    p.begin_row()
    row_x["r"] = p.place_bulk_tap(x, y_r)
    mim = None
    for name, nodes, kind, rest in pending:
        if kind == "resistor":
            row_x["r"] = p.place_res(parse_kind_params(kind, rest), row_x["r"], y_r,
                                     [nodes[0], nodes[1], "vss"])
        elif kind == "capacitor":
            mim = (parse_kind_params(kind, rest), nodes)
        elif kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            continue
        else:
            raise RuntimeError(kind)
    p.end_row()
    # The rfcmim Metal1 shield covers the pcell box. Keep it off the resistor row.
    if mim is not None:
        y_c = p.next_row_y(y_r, y_r + 24.0)
        p.begin_row()
        side = T.mim_side(mim[0])
        # rfcmim box starts 5.63 um left of the placement origin.
        p.place_mim(side, x + 6.0, y_c, [mim[1][0], mim[1][1], "vss"])
        p.end_row()
    ports = ["inp", "inn", "outp", "outn", "vdd", "vss"]
    p.route(ports, None)
    p.pins_and_ring(ports)
    p.write("rx_ctsd_ota", ports, [])


def build_cmp() -> None:
    cells = T.parse_inc(INC)
    p = Pack()
    p.begin("rx_ctsd_cmp")
    p.pin_edge = "west"
    x = 8.0
    y_m = 6.0
    p.begin_row()
    x = p.place_bulk_tap(x, y_m)
    std = []
    for name, nodes, kind, rest in cells["rx_ctsd_cmp"]:
        if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            w, ln, ng = parse_kind_params(kind, rest)
            x = p.place_mos(kind, w, ln, ng, x, y_m, nodes)
        elif kind == "resistor":
            x = p.place_res(parse_kind_params(kind, rest), x, y_m,
                            [nodes[0], nodes[1], "vss"])
        elif kind in ("sg13g2_dfrbp_1", "sg13g2_buf_16"):
            std.append((kind, nodes))
        else:
            raise RuntimeError(kind)
    p.end_row()
    # Standard-cell row starts above the MOS channel.
    y_std = p.next_row_y(y_m, y_m + 24.0)
    p.begin_row()
    x_std = 8.0
    for kind, nodes in std:
        if kind == "sg13g2_dfrbp_1":
            x_std = p.place_std(DFF_GDS, "sg13g2_dfrbp_1", DFF_PINS, x_std, y_std, nodes,
                                ["Q", "Q_N", "CLK", "D", "RESET_B", "VDD", "VSS"])
        else:
            x_std = p.place_std(BUF_GDS, "sg13g2_buf_16", BUF_PINS, x_std, y_std, nodes,
                                ["X", "A", "VDD", "VSS"])
    p.end_row()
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
    p.pin_edge = "west"
    ports = []
    for i, (tag, plus, minus) in enumerate(caps):
        col = i % 3
        row = i // 3
        # pcell origin is inset by the placement helper. Pitch is origin to origin.
        x = 8.0 + col * MIM_PITCH
        y = 8.0 + row * MIM_PITCH
        if col == 0:
            if row:
                p.end_row()
            p.begin_row()
        p.place_mim(MIM_SIDE, x, y, [plus, minus, "vss"])
        ports.extend([plus, minus])
    p.end_row()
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
    p.pin_edge = "west"
    x_mos = 8.0
    x_r = 8.0
    y_mos = 6.0
    p.begin_row()
    x_mos = p.place_bulk_tap(x_mos, y_mos)
    ports_used = set()
    resistors = []
    for name, nodes, kind, rest in cells["rx_ctsd"]:
        if kind == "resistor":
            resistors.append((parse_kind_params(kind, rest), nodes))
        elif kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            w, ln, ng = parse_kind_params(kind, rest)
            x_mos = p.place_mos(kind, w, ln, ng, x_mos, y_mos, nodes)
            ports_used.update(nodes)
        elif kind in ("rx_ctsd_ota", "rx_ctsd_cmp", "capacitor"):
            continue
        else:
            raise RuntimeError(kind)
    p.end_row()
    # Resistor upper terminals sit above the MOS row. The resistor row
    # starts above the MOS channel so that channel stays clear.
    y_r = p.next_row_y(y_mos, y_mos + 24.0)
    p.begin_row()
    x_r = p.place_bulk_tap(x_r, y_r)
    for ohms, nodes in resistors:
        mapped = [nodes[0], nodes[1], "vss"]
        x_r = p.place_res(ohms, x_r, y_r, mapped)
        ports_used.update(mapped)
    p.end_row()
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


def leaf_geom(path: str, name: str):
    """Cell box and substrate-ring box. The ring is the Activ frame."""
    ly = pya.Layout()
    ly.read(path)
    top = ly.cell(name)
    bb = top.bbox().to_dtype(ly.dbu)
    activ = pya.Region(top.begin_shapes_rec(ly.layer(1, 0))).merged()
    ring = None
    best = -1.0
    for poly in activ.each():
        box = poly.bbox()
        score = box.width() * box.height()
        if score > best:
            best = score
            ring = box.to_dtype(ly.dbu)
    if ring is None:
        raise RuntimeError(f"no ring in {name}")
    return bb, ring


def place_on_ring(p: "Pack", path: str, name: str, pins_path: str,
                  nodes: list[str], pin_names: list[str],
                  ring_left: float, ring_bottom: float) -> tuple[float, float, float, float]:
    """Place a leaf so its ring left and bottom land on the given edges."""
    bb, ring = leaf_geom(path, name)
    x = ring_left - (ring.left - bb.left)
    y = ring_bottom - (ring.bottom - bb.bottom)
    p.place_child(path, name, pins_path, x, y, nodes, pin_names)
    placed = p.child_boxes[-1]
    # Ring edges in the parent, after the bbox-left placement.
    left = placed[1] + (ring.left - bb.left)
    bottom = placed[2] + (ring.bottom - bb.bottom)
    right = placed[1] + (ring.right - bb.left)
    top = placed[2] + (ring.top - bb.bottom)
    return left, bottom, right, top


def build_top() -> None:
    p = Pack()
    p.begin("rx_ctsd")
    mim_pins = subckt_ports("rx_ctsd_mim")
    # Parent nets for the MIM bank are the pin names themselves.
    mim_map = {pin: pin for pin in mim_pins}
    # Abut substrate rings. MIM pitch stays inside rx_ctsd_mim.
    mim_path = os.path.join(OUT, "rx_ctsd_mim.gds")
    _mim_bb, mim_ring = leaf_geom(mim_path, "rx_ctsd_mim")
    mim_l, mim_b, mim_r, mim_t = place_on_ring(
        p, mim_path, "rx_ctsd_mim",
        os.path.join(OUT, "rx_ctsd_mim_pins.txt"),
        mim_pins, mim_pins, mim_ring.left, mim_ring.bottom)
    cmp_pins = subckt_ports("rx_ctsd_cmp")
    cmp_map = {"inp": "x3p", "inn": "x3n", "out": "bit", "outb": "bitb",
               "clk": "clk", "vdd": "vdd", "vss": "vss"}
    # Rings touch. Side pins leave the ring edges free to abut.
    stack_gap = 0.00
    _cl, _cb, _cr, cmp_t = place_on_ring(
        p, os.path.join(OUT, "rx_ctsd_cmp.gds"), "rx_ctsd_cmp",
        os.path.join(OUT, "rx_ctsd_cmp_pins.txt"),
        [cmp_map[pin] for pin in cmp_pins], cmp_pins, mim_l, mim_t + stack_gap)
    pass_pins = subckt_ports("rx_ctsd_pass")
    pass_map = {pin: pin for pin in pass_pins}
    place_on_ring(
        p, os.path.join(OUT, "rx_ctsd_pass.gds"), "rx_ctsd_pass",
        os.path.join(OUT, "rx_ctsd_pass_pins.txt"),
        pass_pins, pass_pins, mim_l, cmp_t + stack_gap)
    ota_pins = subckt_ports("rx_ctsd_ota")
    ota_maps = {
        "x1": {"inp": "n1p", "inn": "n1n", "outp": "x1p", "outn": "x1n",
               "vdd": "vdd", "vss": "vss"},
        "x2": {"inp": "n2p", "inn": "n2n", "outp": "x2p", "outn": "x2n",
               "vdd": "vdd", "vss": "vss"},
        "x3": {"inp": "n3p", "inn": "n3n", "outp": "x3p", "outn": "x3n",
               "vdd": "vdd", "vss": "vss"},
    }
    ota_bottom = mim_b
    for tag in ("x1", "x2", "x3"):
        nodes = [ota_maps[tag][pin] for pin in ota_pins]
        _ol, _ob, _or, ota_top = place_on_ring(
            p, os.path.join(OUT, "rx_ctsd_ota.gds"), "rx_ctsd_ota",
            os.path.join(OUT, "rx_ctsd_ota_pins.txt"),
            nodes, ota_pins, mim_r + stack_gap, ota_bottom)
        ota_bottom = ota_top + stack_gap
    # Small leaves stay above the MIM bank. Their pins and the MIM pins
    # are both on the west face, so a leaf west of the MIM would cover those pins.
    p.substrate_ties()
    ports = ["ainp", "ainn", "bit", "bitb", "clk", "vrefp", "vrefn", "vdd", "vss"]
    p.route_abut()
    p.parent_pins(ports)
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
