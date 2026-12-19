#!/usr/bin/env python3
"""P3.8n — TIA / AAF leaves and parent [GDS].

Leaves have M2 face pins and their own p+ rings. The parent places the
leaves and routes on M2/M3. Capacitors are rfcmim, one device per
schematic instance. The MIM side is not clamped at 200 um.

Run inside the container:
  python3 -u build_rx_tia.py
"""
from __future__ import annotations

import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_rx_lna_leaves as L  # noqa: E402
import pya  # noqa: E402

OUT = L.OUT
INC = os.path.abspath(os.path.join(HERE, "..", "..", "sch", "netlists", "rx_tia_aaf.inc"))
MIM_FF = 0.0015  # pF/um^2, 1.5 fF/um^2


def mim_side(c_pf: float) -> str:
    side = max(7.0, math.sqrt(c_pf / MIM_FF))
    if side > 1000.0:
        raise RuntimeError(f"MIM side {side:.1f} um exceeds rfcmim maxLW")
    return f"{side:.2f}u"


def parse_inc(path: str) -> dict[str, list[tuple]]:
    """Return instances per subckt: (name, nodes, kind, params)."""
    cells: dict[str, list[tuple]] = {}
    cur = None
    for raw in open(path):
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("subckt "):
            cur = line.split()[1]
            cells[cur] = []
            continue
        if line == "ends":
            cur = None
            continue
        if cur is None:
            continue
        m = re.match(
            r"(\S+)\s+\(([^)]*)\)\s+(\S+)(?:\s+(.*))?$", line)
        if not m:
            raise RuntimeError(f"unparsed: {line}")
        name, nodes, kind, rest = m.group(1), m.group(2).split(), m.group(3), m.group(4) or ""
        cells[cur].append((name, nodes, kind, rest))
    return cells


def mos_key(kind: str, rest: str) -> str:
    w = re.search(r"w=([0-9.]+)u", rest).group(1)
    ln = re.search(r"l=([0-9.]+)u", rest).group(1)
    ng = re.search(r"ng=([0-9]+)", rest).group(1)
    tag = "n" if kind.endswith("nmos") else "p"
    return f"rx_tia_{tag}_{w}_{ln}_{ng}".replace(".", "p")


def res_ohms(rest: str) -> float:
    raw = re.search(r"r=([0-9.]+)(k?)", rest)
    val = float(raw.group(1))
    if raw.group(2) == "k":
        val *= 1000.0
    return val


def res_key(ohms: float) -> str:
    return f"rx_tia_r_{ohms:g}".replace(".", "p")


def cap_pf(rest: str) -> float:
    raw = re.search(r"c=([0-9.]+)p", rest)
    return float(raw.group(1))


def cap_key(c_pf: float) -> str:
    return f"rx_tia_c_{c_pf:g}".replace(".", "p")


class MosLeaf(L._RouteLeaf):
    """One MOS. Pins d, g, s, b on M2. NMOS bulk also ties the gnd ring."""

    def build(self, name: str, kind: str, w: str, length: str, ng: str):
        self._out = OUT
        self._init_route()
        self.faces = {}
        c = self.ly.create_cell(name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        pcell = "nmos" if kind.endswith("nmos") else "pmos"
        # IHP lv MOS max finger width is 10 um. A wider finger is
        # replaced by the minimum width, so raise ng and keep total W.
        ng_draw = int(ng)
        w_f = float(w)
        while w_f / ng_draw > 10.0 + 1e-9:
            ng_draw += 1
        ng = str(ng_draw)
        dev = self.pcell(pcell, {
            "w": f"{w}u", "l": f"{length}u", "ng": ng_draw, "m": 1,
            "guardRingType": "none",
        })
        bb, t = self.place(c, dev, 16.0, 16.0)
        if pcell == "nmos":
            h = self._nmos_hooks(c, vs12, dev, t)
        else:
            h = self._pmos_hooks(c, vs12, dev, t)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = L.q(h[k])
        side = "west"
        gx, gy = self._gate_off_activ(
            c, h["gates"], h["at"], h["al"], h["ar"], side)
        self._via12(c, vs12, gx, gy)
        self._via12(c, vs12, h["dx"], h["dy"])
        self._via12(c, vs12, h["sx"], h["sy"])
        gx, gy = L.q(gx), L.q(gy)
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        tap_right = bb.right
        if pcell == "pmos":
            # Nwell tap is the PMOS bulk. The p+ ring stays a guard.
            ntap = self.pcell("ntap1", {"w": "1u", "l": "1u"})
            bb_t, _tt = self.place(c, ntap, bb.right + 3.0, bb.bottom)
            tx = L.q(0.5 * (bb_t.left + bb_t.right))
            ty = L.q(0.5 * (bb_t.bottom + bb_t.top))
            c.shapes(self.ly.layer(31, 0)).insert(pya.DBox(
                bb.left - 0.4, min(bb.bottom, bb_t.bottom) - 0.4,
                bb_t.right + 0.4, max(bb.top, bb_t.top) + 0.4))
            self._via12(c, vs12, tx, ty)
            tap_right = bb_t.right
        # Extra east room so the bulk pin and the source pin both sit
        # far enough in for an 8 um parent rise.
        fr = self.frame_pins(
            c, bb.left - 2.0, min(bb.bottom, h["dy"], gy) - 3.0,
            tap_right + 12.0, max(bb.top, h["sy"], gy) + 3.0, ring=True)
        # Gate west, source north. Drain leaves on M3 so it does not
        # cross the source M2 riser.
        self.box_m2(c, fr["pin_w"] - 0.25, gy - 0.25, gx + 0.25, gy + 0.25)
        self.pin_m2(c, fr["pin_w"], gy, "g")
        self.faces["g"] = (fr["pin_w"], gy)
        self.place(c, vs23, h["dx"], h["dy"])
        self.place(c, vs23, fr["ix1"] - 0.6, h["dy"])
        self.box_m3(c, h["dx"] - 0.25, h["dy"] - 0.25,
                    fr["ix1"] - 0.35, h["dy"] + 0.25)
        self.box_m2(c, fr["ix1"] - 0.85, h["dy"] - 0.25,
                    fr["pin_e"] + 0.25, h["dy"] + 0.25)
        self.pin_m2(c, fr["pin_e"], h["dy"], "d")
        self.faces["d"] = (fr["pin_e"], h["dy"])
        sx_pin = h["sx"]
        if pcell == "nmos" and abs(h["sx"] - h["dx"]) < 0.8:
            # Even finger counts put the source and drain hooks on one x.
            # The source riser then crosses the drain via and shorts d to s.
            sx_pin = L.q(h["sx"] + 1.4)
            y_jog = L.q(h["dy"] - 1.1)
            self.box_m2(c, h["sx"] - 0.25, h["sy"] - 0.25, h["sx"] + 0.25, y_jog + 0.25)
            self.box_m2(c, min(h["sx"], sx_pin) - 0.25, y_jog - 0.25,
                        max(h["sx"], sx_pin) + 0.25, y_jog + 0.25)
            self.box_m2(c, sx_pin - 0.25, y_jog - 0.25, sx_pin + 0.25, fr["pin_n"] + 0.25)
        else:
            self.box_m2(c, h["sx"] - 0.25, h["sy"] - 0.25, h["sx"] + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, sx_pin, fr["pin_n"], "s")
        self.faces["s"] = (sx_pin, fr["pin_n"])
        # Bulk on the north face. A south bulk pin took an 8 um supply
        # column in every parent gap.
        bx = L.q(sx_pin + 6.0)
        if bx > fr["ox1"] - 4.2:
            bx = L.q(sx_pin - 6.0)
        if bx < fr["ox0"] + 4.2 or bx > fr["ox1"] - 4.2:
            raise RuntimeError(f"{name} bulk pin {bx:.2f} misses the north face")
        by = L.q(0.5 * (fr["iy1"] + fr["oy1"]))
        self.pin_m2(c, bx, fr["pin_n"], "b")
        self.faces["b"] = (bx, fr["pin_n"])
        if pcell == "nmos":
            self._via12(c, vs12, bx, by)
            self.box_m2(c, bx - 0.25, by - 0.25, bx + 0.25, fr["pin_n"] + 0.25)
        else:
            # Nwell tap to the north bulk pin. Do not via the pin onto the
            # p+ ring. The east side is past the drain pin.
            side_x = L.q(fr["pin_e"] + 1.2)
            self.box_m2(c, tx - 0.25, ty - 0.25, side_x + 0.25, ty + 0.25)
            self.box_m2(c, side_x - 0.25, min(ty, fr["pin_n"]) - 0.25,
                        side_x + 0.25, max(ty, fr["pin_n"]) + 0.25)
            self.box_m2(c, min(side_x, bx) - 0.25, fr["pin_n"] - 0.25,
                        max(side_x, bx) + 0.25, fr["pin_n"] + 0.25)
        model = "sg13_lv_nmos" if pcell == "nmos" else "sg13_lv_pmos"
        open(os.path.join(OUT, f"{name}.spice"), "w").write(
            f"* {name} P3.8n\n"
            f".subckt {name} d g s b\n"
            f"Mm d g s b {model} w={w}u l={length}u ng={ng} m=1\n"
            ".ends\n"
        )
        return self._write(name, c)


class ResLeaf(L._RouteLeaf):
    """Two-terminal resistor. Body returns on the gnd ring."""

    def build(self, name: str, ohms: float):
        self._out = OUT
        self._init_route()
        self.faces = {}
        c = self.ly.create_cell(name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        if ohms >= 5000.0:
            w = 0.5
            length = max(6.0, L.rhigh_l(ohms, w))
            if L.rhigh_l(ohms, w) < 6.0:
                w = round(1300.0 * 6.0 / ohms, 3)
                length = 6.0
            kind = "rhigh"
        else:
            w = 2.0
            length = max(6.0, L.rppd_l(ohms, w))
            if L.rppd_l(ohms, w) < 6.0:
                w = round(260.0 * 6.0 / ohms, 3)
                length = 6.0
            kind = "rppd"
        dev = self.pcell(kind, {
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
            c, bb.left - 1.0, bb.bottom - 1.0, bb.right + 17.0, bb.top + 1.0,
            ring=True)
        # Both terminals on the north face. A south terminal tied to a
        # supply took an 8 um column in the parent gap.
        ax = L.q(xb - 6.0)
        if ax < fr["ox0"] + 4.2:
            ax = L.q(xb + 12.0)
        self.box_m2(c, xb - 0.25, fr["pin_s"] - 0.25, xb + 0.25, yb + 0.25)
        self.box_m2(c, ax - 0.25, fr["pin_s"] - 0.25, xb + 0.25, fr["pin_s"] + 0.25)
        self.box_m2(c, ax - 0.25, fr["pin_s"] - 0.25, ax + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, ax, fr["pin_n"], "a")
        self.faces["a"] = (ax, fr["pin_n"])
        self.box_m2(c, xt - 0.25, yt - 0.25, xt + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, xt, fr["pin_n"], "b")
        self.faces["b"] = (xt, fr["pin_n"])
        # Body pin on the north face, clear of the a and b risers.
        gx = L.q(xt + 6.0)
        if gx > fr["ox1"] - 4.2 or abs(gx - ax) < 5.5:
            gx = L.q(max(xt, ax) + 6.0)
        if gx < fr["ox0"] + 4.2 or gx > fr["ox1"] - 4.2:
            raise RuntimeError(f"{name} gnd pin {gx:.2f} misses the north face")
        gy_n = L.q(0.5 * (fr["iy1"] + fr["oy1"]))
        self._via12(c, vs12, gx, gy_n)
        self.box_m2(c, gx - 0.25, gy_n - 0.25, gx + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, gx, fr["pin_n"], "gnd")
        self.faces["gnd"] = (gx, fr["pin_n"])
        open(os.path.join(OUT, f"{name}.spice"), "w").write(
            f"* {name} P3.8n\n"
            f".subckt {name} a b gnd\n"
            f"Rr a b gnd {kind} w={w:g}u l={length:g}u ps=0u b=0 m=1\n"
            ".ends\n"
        )
        return self._write(name, c)


class CapLeaf(L._RouteLeaf):
    """rfcmim leaf. PLUS and MINUS on M2. TIE joins the gnd ring."""

    def build(self, name: str, c_pf: float):
        self._out = OUT
        self._init_route()
        self.faces = {}
        c = self.ly.create_cell(name)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        side = mim_side(c_pf)
        dev = self.pcell("rfcmim", {"w": side, "l": side, "wfeed": "5.0u"})
        bb, t = self.place(c, dev, 14.0, 14.0)
        pins = {}
        for s in self.ly.cell(dev).shapes(self.ly.layer(63, 0)).each():
            if s.is_text() and s.text.string in ("PLUS", "MINUS", "TIE"):
                dbu = self.ly.dbu
                pt = t.trans(pya.Point(int(s.text.x), int(s.text.y)))
                pins[s.text.string] = (L.q(pt.x * dbu), L.q(pt.y * dbu))
        if set(pins) != {"PLUS", "MINUS", "TIE"}:
            raise RuntimeError(f"rfcmim pins {pins}")
        vs25 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        vs2tm1 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal1",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 2, "vt1_rows": 2,
        })
        fr = self.frame_pins(
            c, bb.left - 2.0, bb.bottom - 2.0, bb.right + 2.0, bb.top + 2.0,
            ring=True)
        for net, stack, pin_x, pin_n_x in (
            ("plus", vs2tm1, fr["pin_w"], L.q(fr["ox0"] + 5.0)),
            ("minus", vs25, fr["pin_e"], L.q(fr["ox1"] - 5.0)),
        ):
            px, py = pins["PLUS" if net == "plus" else "MINUS"]
            self.place(c, stack, px, py)
            self.box_m2(c, min(px, pin_x) - 0.3, py - 0.3,
                        max(px, pin_x) + 0.3, py + 0.3)
            # North face. A side pin tied to a supply took a parent column.
            self.box_m2(c, pin_x - 0.3, py - 0.3, pin_x + 0.3, fr["pin_n"] + 0.3)
            self.box_m2(c, min(pin_x, pin_n_x) - 0.3, fr["pin_n"] - 0.3,
                        max(pin_x, pin_n_x) + 0.3, fr["pin_n"] + 0.3)
            self.pin_m2(c, pin_n_x, fr["pin_n"], net)
            self.faces[net] = (pin_n_x, fr["pin_n"])
        tx, ty = pins["TIE"]
        self._via12(c, vs12, tx, ty)
        self.box_m1(c, tx - 0.3, min(ty, fr["iy0"]) - 0.2,
                    tx + 0.3, max(ty, fr["iy0"]) + 0.2)
        gx = L.q(0.5 * (fr["ox0"] + fr["ox1"]))
        self.pin_m2(c, gx, fr["pin_n"], "gnd")
        self.faces["gnd"] = (gx, fr["pin_n"])
        self.box_m2(c, gx - 0.25, fr["oy1"] - 0.25, gx + 0.25, fr["pin_n"] + 0.25)
        self._via12(c, vs12, gx, L.q(0.5 * (fr["oy1"] + fr["iy1"])))
        open(os.path.join(OUT, f"{name}.spice"), "w").write(
            f"* {name} P3.8n\n"
            f".subckt {name} plus minus gnd\n"
            f"Cc plus minus gnd rfcmim w={side} l={side} wfeed=5u m=1\n"
            ".ends\n"
        )
        return self._write(name, c)


class Parent(L._RouteLeaf):
    """Place leaf instances and route each net on its own M3 track."""

    def _put(self, parent, cell_name, x, y):
        cell = self.ly.cell(cell_name)
        bb = cell.bbox().to_dtype(self.ly.dbu)
        parent.insert(pya.DCellInstArray(
            cell.cell_index(),
            pya.DTrans(pya.DVector(x - bb.left, y - bb.bottom))))
        return bb.width(), bb.height(), x - bb.left, y - bb.bottom

    def build(self, cell_name: str, insts: list[tuple], ports: list[str]):
        self._out = OUT
        self._init_route()
        self.faces = {}
        for inst in insts:
            self.ly.read(os.path.join(OUT, f"{inst[2]}.gds"))
        c = self.ly.create_cell(cell_name)
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23s = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 4, "vn_rows": 2,
        })
        supply = {"vdd", "vss"}
        placed = []
        x = 20.0
        y = 20.0
        row_h = 0.0
        pin_pts = []  # (net, x, y, x0, y0, w, h)
        nets = []
        for _name, nodes, _leaf, _pins in insts:
            for net in nodes:
                if net not in nets:
                    nets.append(net)
        pitch = 1.2
        n_sup = sum(1 for net in nets if net in supply)
        # Each row keeps its own M3 tracks. A column to one top track
        # crossed the rows above it and shorted rx_tia_core.
        # vdd and vss use 8 um straps. A 0.4 um strap put every supply
        # terminal more than 1 kohm from the pin.
        # P3.9e: the old parent left 56 um after every leaf and sized
        # every row gap from every net in the parent. Pack to the
        # columns that leaf needs, and to the nets of that row.
        leaf_box = {}
        leaf_pin = {}
        for _name, _nodes, leaf, _pins in insts:
            if leaf in leaf_box:
                continue
            self.ly.read(os.path.join(OUT, f"{leaf}.gds"))
            bb = self.ly.cell(leaf).bbox().to_dtype(self.ly.dbu)
            leaf_box[leaf] = (bb.width(), bb.height(), bb.bottom)
            leaf_pin[leaf] = self._load_pins(leaf)

        def route_gap(leaf, nodes, pin_names):
            _w, h, bottom = leaf_box[leaf]
            pins = leaf_pin[leaf]
            n_sig = 0
            n_sup = 0
            for net, pin in zip(nodes, pin_names):
                _px, py = pins[pin]
                wide = net in supply
                north = h >= 6.0 and (py - bottom) >= h - 6.0
                if wide and north:
                    continue
                if wide:
                    n_sup += 1
                else:
                    n_sig += 1
            if n_sig == 0 and n_sup == 0:
                return 4.0
            # Columns are assigned signal first, then supply. A supply
            # column steps by 12 um and must stay 6 um inside the gap.
            used = []
            last = 0.0
            for wide, count in ((False, n_sig), (True, n_sup)):
                step = 12.0 if wide else 0.9
                for _i in range(count):
                    col = 7.0 if wide else 2.4
                    while any(abs(col - u) + 1e-6 < step for u in used):
                        col = L.q(col + step)
                    used.append(col)
                    last = max(last, col + (6.0 if wide else 0.6))
            # Half a supply strap past the last column. The placer uses
            # the same column order, so the gap does not need a second step.
            return L.q(max(4.0, last + 4.0))

        def row_gap_for(y0):
            row_nets = []
            for net, _px, _py, _x0, py0, _w, _h in pin_pts:
                if py0 == y0 and net not in row_nets:
                    row_nets.append(net)
            n_sig = sum(1 for net in row_nets if net not in supply)
            n_sup = sum(1 for net in row_nets if net in supply)
            # Tracks start 12 um above the row. Leave the next row a
            # south-escape band under its own bottom edge.
            stack = 12.0 + n_sig * pitch + 1.0
            if n_sup:
                stack += 0.40 + 4.0 + 4.0 + (n_sup - 1) * 12.0
            return L.q(stack + 6.0)

        sum_a = 0.0
        max_w = 0.0
        gaps = []
        for _name, nodes, leaf, pin_names in insts:
            w, h, _bottom = leaf_box[leaf]
            sum_a += w * h
            max_w = max(max_w, w)
            gaps.append(route_gap(leaf, nodes, pin_names))
        # A square near the leaf area made each row short and stacked
        # the row-track gaps. Keep the row wide enough that those gaps
        # are not repeated, and never cut the widest leaf.
        # One row when the children fit. A core whose width sum does not
        # fit wraps near 1000 um so the track channels are not repeated
        # across a 1800 um row.
        span = 40.0 + sum(
            leaf_box[leaf][0] + gap
            for (_n, _nodes, leaf, _pins), gap in zip(insts, gaps))
        # 2.6 mm die. A one-row I+Q cell wider than the die cannot be placed.
        if span <= 2500.0:
            row_w_limit = max(max_w + 8.0, span)
        else:
            row_w_limit = max(1000.0, max_w + 8.0)
        gap_at = {}
        spice = [f"* {cell_name} P3.9e", f".subckt {cell_name} " + " ".join(ports)]
        for (name, nodes, leaf, pin_names), gap in zip(insts, gaps):
            pins = leaf_pin[leaf]
            w, h, dx, dy = self._put(c, leaf, x, y)
            for net, pin in zip(nodes, pin_names):
                px, py = pins[pin]
                pin_pts.append((
                    net, L.q(px + dx), L.q(py + dy), x, y, w, h))
            spice.append(
                f"X{name} " + " ".join(nodes) + f" {leaf}")
            placed.append((x, y, w, h))
            gap_at[(x, y)] = gap
            x = L.q(x + w + gap)
            row_h = max(row_h, h)
            if x > row_w_limit:
                y0 = y
                x = 20.0
                y = L.q(y + row_h + row_gap_for(y0))
                row_h = 0.0
        core_r = max(px + w for px, py, w, h in placed) + 4.0
        row_top = {}
        for _x, y0, _w, h in placed:
            row_top[y0] = max(row_top.get(y0, 0.0), y0 + h)
        row_track = {}
        for y0, top_y in row_top.items():
            row_nets = []
            for net, _px, _py, _x0, py0, _w, _h in pin_pts:
                if py0 == y0 and net not in row_nets:
                    row_nets.append(net)
            track0 = L.q(top_y + 12.0)
            sig = [net for net in row_nets if net not in supply]
            sup = [net for net in row_nets if net in supply]
            tracks = {
                net: L.q(track0 + i * pitch) for i, net in enumerate(sig)
            }
            # Last signal track half-width 0.25, supply half-width 4,
            # space 0.40. Next supply track is 12 um away.
            if sig:
                base = L.q(tracks[sig[-1]] + 0.25 + 0.40 + 4.0)
            else:
                base = L.q(track0 + 4.0)
            for i, net in enumerate(sup):
                tracks[net] = L.q(base + i * 12.0)
            row_track[y0] = tracks
        lane = {}
        used_x = {}
        row_cols = {y0: {} for y0 in row_top}
        pin_pts.sort(key=lambda item: item[0] in supply)
        for net, px, py, x0, y0, w, h in pin_pts:
            # Escape outside the leaf, cross on M3, and rise on M2.
            # An M2 horizontal in the east gap crossed the rising columns.
            wide = net in supply
            # An 8 um supply drop reaches 4 um past the pin, so the
            # north test uses 6 um. A 1.5 um test sent those pins south
            # and the column crossed the child.
            # A leaf shorter than 6 um has every pin inside the 6 um
            # north band. The 8 um supply rise then covers the neighbour
            # pins. Those pins escape sideways, like a south pin.
            north = h >= 6.0 and py >= y0 + h - 6.0
            ty = row_track[y0][net]
            if wide and north:
                # A north supply pin rises on M2 at the pin. The east
                # jog is 0.5 um M3 and crosses the whole leaf: on
                # rx_tia_core that jog extracted at 414 ohm.
                # North pins sit 6 um apart. An 8 um rise shorted vdd
                # to vss on rx_tia_r_1875. The rise stays 2.4 um up to
                # the track. The row strap above the leaf stays 8 um.
                self.box_m2(c, px - 1.2, py - 0.3, px + 1.2, ty + 1.2)
                self.place(c, vs23s, px, ty)
                row_cols[y0].setdefault(net, []).append(px)
                continue
            # Pin escapes stay 0.4 um. Leaf pins are closer than an 8 um pad.
            hw2 = 0.2
            hw3 = 0.25
            gap = 12.0 if wide else 0.9
            col = L.q(x0 + w + (7.0 if wide else 2.4))
            col_limit = L.q(x0 + w + gap_at[(x0, y0)] - (6.0 if wide else 0.6))
            taken = used_x.setdefault((x0, y0), [])
            while any(abs(col - u) + 1e-6 < gap for u in taken):
                col = L.q(col + gap)
            if col > col_limit:
                raise RuntimeError(
                    f"{cell_name} {net} column {col:.2f} leaves the gap "
                    f"at {col_limit:.2f}")
            taken.append(col)
            row_cols[y0].setdefault(net, []).append(col)
            key = (x0, y0)
            n_lane = lane.get(key, 0)
            lane[key] = n_lane + 1
            east = px >= x0 + w - 1.5
            west = px <= x0 + 1.5
            if h < 6.0:
                # CLK and VSS of the DFF share one x. The nearest edge
                # from CLK is south, and that escape crosses VSS. Skip a
                # side whose straight escape passes another pin.
                def blocked(side, px=px, py=py, net=net, x0=x0, y0=y0):
                    for net2, qx, qy, ax, ay, _aw, _ah in pin_pts:
                        if ax != x0 or ay != y0 or net2 == net:
                            continue
                        if abs(qx - px) < 0.01 and abs(qy - py) < 0.01:
                            continue
                        if side == "s" and qy < py - 0.01 and abs(qx - px) < 0.50:
                            return True
                        if side == "n" and qy > py + 0.01 and abs(qx - px) < 0.50:
                            return True
                        if side == "e" and qx > px + 0.01 and abs(qy - py) < 0.50:
                            return True
                        if side == "w" and qx < px - 0.01 and abs(qy - py) < 0.50:
                            return True
                    return False
                sides = [
                    (py - y0, "s"),
                    (y0 + h - py, "n"),
                    (x0 + w - px, "e"),
                    (px - x0, "w"),
                ]
                sides.sort()
                side = next(name for _d, name in sides if not blocked(name))
                north = side == "n"
                east = side == "e"
                west = side == "w"
            if north:
                jog = L.q(y0 + h + 2.0 + 0.85 * n_lane)
            else:
                jog = L.q(y0 - 2.0 - 0.85 * n_lane)
            if east:
                ex = L.q(x0 + w + 1.2)
                self.box_m2(c, px - hw2, py - hw2, ex + hw2, py + hw2)
                self.box_m2(c, ex - hw2, min(py, jog) - hw2, ex + hw2, max(py, jog) + hw2)
            elif west:
                ex = L.q(x0 - 1.2)
                self.box_m2(c, ex - hw2, py - hw2, px + hw2, py + hw2)
                self.box_m2(c, ex - hw2, min(py, jog) - hw2, ex + hw2, max(py, jog) + hw2)
            else:
                ex = px
                self.box_m2(c, px - hw2, min(py, jog) - hw2, px + hw2, max(py, jog) + hw2)
            self.place(c, vs23, ex, jog)
            self.box_m3(c, min(ex, col) - hw3, jog - hw3, max(ex, col) + hw3, jog + hw3)
            ty = row_track[y0][net]
            if wide:
                # Widen the M2 column and the row track. The jog stays
                # 0.5 um: an 8 um pad there crossed the signal M3 jogs.
                self.box_m2(c, col - 4.0, min(jog, ty) - 4.0, col + 4.0, max(jog, ty) + 4.0)
                self.place(c, vs23, col, jog)
                self.place(c, vs23s, col, ty)
                self.box_m3(c, col - 4.0, ty - 4.0, col + 4.0, ty + 4.0)
            else:
                self.place(c, vs23, col, jog)
                self.box_m2(c, col - hw2, min(jog, ty) - hw2, col + hw2, max(jog, ty) + hw2)
                self.place(c, vs23, col, ty)
                self.box_m3(c, col - hw3, ty - hw3, col + hw3, ty + hw3)
        join_x = {}
        sig_nets = [net for net in nets if net not in supply]
        sup_nets = [net for net in nets if net in supply]
        # Joins sit east of every route column. A join inside the column
        # field shorted the 8 um supply straps to the signal columns.
        max_col = core_r
        for cols in row_cols.values():
            for xs in cols.values():
                if xs:
                    max_col = max(max_col, max(xs))
        join0 = L.q(max_col + 8.0)
        for i, net in enumerate(sig_nets):
            join_x[net] = L.q(join0 + i * 0.9)
        if sig_nets:
            base = L.q(join_x[sig_nets[-1]] + 0.20 + 0.40 + 4.0)
        else:
            base = L.q(join0 + 4.0)
        for i, net in enumerate(sup_nets):
            join_x[net] = L.q(base + i * 12.0)
        for y0, tracks in row_track.items():
            for net, ty in tracks.items():
                cols = row_cols[y0].get(net, [])
                if not cols:
                    continue
                gx = join_x[net]
                hw3 = 4.0 if net in supply else 0.25
                self.box_m3(
                    c, min(min(cols), gx) - hw3, ty - hw3,
                    max(max(cols), gx) + hw3, ty + hw3)
                self.place(c, vs23s if net in supply else vs23, gx, ty)
        for net, gx in join_x.items():
            ys = [row_track[y0][net] for y0 in row_track if net in row_track[y0]]
            hw2 = 4.0 if net in supply else 0.2
            if len(ys) >= 2:
                self.box_m2(c, gx - hw2, min(ys) - hw2, gx + hw2, max(ys) + hw2)
            elif ys:
                self.box_m2(c, gx - hw2, ys[0] - hw2, gx + hw2, ys[0] + hw2)
        core_r = max(join_x.values()) + 8.0
        top_track = max(
            max(tracks.values()) for tracks in row_track.values())
        # Port straps sit above the highest track metal, including the
        # 4 um half-width of a supply track.
        top = top_track + 12.0 + 1.2 * len(ports) + 16.0
        fr = self.frame_pins(c, 8.0, 8.0, core_r, top, ring=True)
        # Signal ports stay 6 um apart. A supply drop is 8 um, and vdd
        # next to vss needs 12 um so the two drops keep M2 space.
        port_x = []
        px = L.q(fr["ox0"] + 8.0)
        for i, port in enumerate(ports):
            if i:
                prev = ports[i - 1]
                pitch = 12.0 if (port in supply or prev in supply) else 6.0
                px = L.q(px + pitch)
            port_x.append(px)
        for i, port in enumerate(ports):
            # North face. The port drops on M2 to a private M3 strap,
            # then joins the net column east of the rows.
            px = port_x[i]
            self.pin_m2(c, px, fr["pin_n"], port)
            self.faces[port] = (px, fr["pin_n"])
            if port not in join_x:
                continue
            ys = [row_track[y0][port] for y0 in row_track if port in row_track[y0]]
            if not ys:
                continue
            wide = port in supply
            # The supply drop is the long path from the pin to the strap.
            # A 0.5 um drop extracted near 500 ohm. Signal drops stay narrow.
            hw2 = 4.0 if wide else 0.25
            n_sig_ports = sum(1 for p in ports if p not in supply)
            metal_top = top_track + (4.0 if n_sup else 0.25)
            if wide:
                strap = L.q(
                    metal_top + 0.40 + 0.25
                    + 1.2 * n_sig_ports
                    + 0.40 + 4.0
                    + 12.0 * (0 if port == "vdd" else 1))
            else:
                sig_i = sum(1 for p in ports[:i] if p not in supply)
                strap = L.q(metal_top + 0.40 + 0.25 + 1.2 * sig_i)
            self.box_m2(c, px - hw2, strap - hw2, px + hw2, fr["pin_n"] + hw2)
            self.place(c, vs23s if wide else vs23, px, strap)
            gx = join_x[port]
            if wide:
                self.box_m3(
                    c, min(px, gx) - 4.0, strap - 4.0,
                    max(px, gx) + 4.0, strap + 4.0)
                self.place(c, vs23s, gx, strap)
                self.box_m2(
                    c, gx - 4.0, min(strap, max(ys)) - 4.0,
                    gx + 4.0, max(strap, max(ys)) + 4.0)
            else:
                self.box_m3(
                    c, min(px, gx) - 0.25, strap - 0.25,
                    max(px, gx) + 0.25, strap + 0.25)
                self.place(c, vs23, gx, strap)
                self.box_m2(
                    c, gx - 0.25, min(strap, max(ys)) - 0.25,
                    gx + 0.25, max(strap, max(ys)) + 0.25)
        spice.append(".ends")
        # Append leaf subckts once.
        seen = []
        defined = set()
        for _n, _nodes, leaf, _pins in insts:
            if leaf in seen:
                continue
            seen.append(leaf)
            block = []
            skip = False
            for line in open(os.path.join(OUT, f"{leaf}.spice")):
                low = line.strip().lower()
                if low.startswith(".subckt "):
                    name = low.split()[1]
                    skip = name in defined
                    if not skip:
                        defined.add(name)
                if not skip:
                    block.append(line.rstrip("\n"))
                if low.startswith(".ends"):
                    skip = False
            spice.append("\n".join(block))
        open(os.path.join(OUT, f"{cell_name}.spice"), "w").write("\n".join(spice) + "\n")
        gds, area = self._write(cell_name, c)
        # Child pin texts share names across instances. LVS reads the
        # stripped copy so those labels do not merge the parent nets.
        ly = pya.Layout()
        ly.read(gds)
        for cell in ly.each_cell():
            if cell.name == cell_name:
                continue
            for li in ly.layer_indexes():
                if ly.get_info(li).datatype != 25:
                    continue
                doomed = [s for s in cell.shapes(li).each() if s.is_text()]
                for s in doomed:
                    cell.shapes(li).erase(s)
        ly.write(os.path.join(OUT, f"{cell_name}_lvs.gds"))
        return gds, area


def leaf_pins(kind: str) -> list[str]:
    if kind.endswith("nmos") or kind.endswith("pmos"):
        return ["d", "g", "s", "b"]
    if kind == "resistor":
        return ["a", "b", "gnd"]
    if kind == "capacitor":
        return ["plus", "minus", "gnd"]
    raise RuntimeError(kind)


def map_nodes(kind: str, nodes: list[str]) -> list[str]:
    if kind == "resistor":
        return [nodes[0], nodes[1], "vss"]
    if kind == "capacitor":
        # Schematic caps are two-terminal. Layout MIM has a tie to vss.
        return [nodes[0], nodes[1], "vss"]
    return nodes


def build_leaves(cells) -> None:
    made = set()
    for insts in cells.values():
        for _name, _nodes, kind, rest in insts:
            if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
                key = mos_key(kind, rest)
                if key in made:
                    continue
                w = re.search(r"w=([0-9.]+)u", rest).group(1)
                ln = re.search(r"l=([0-9.]+)u", rest).group(1)
                ng = re.search(r"ng=([0-9]+)", rest).group(1)
                print("===", key, flush=True)
                MosLeaf().build(key, kind, w, ln, ng)
                made.add(key)
            elif kind == "resistor":
                ohms = res_ohms(rest)
                key = res_key(ohms)
                if key in made:
                    continue
                print("===", key, flush=True)
                ResLeaf().build(key, ohms)
                made.add(key)
            elif kind == "capacitor":
                cpf = cap_pf(rest)
                key = cap_key(cpf)
                if key in made:
                    continue
                print("===", key, cpf, mim_side(cpf), flush=True)
                CapLeaf().build(key, cpf)
                made.add(key)


def parent_insts(raw_insts):
    out = []
    for name, nodes, kind, rest in raw_insts:
        if kind in ("sg13_lv_nmos", "sg13_lv_pmos"):
            leaf = mos_key(kind, rest)
        elif kind == "resistor":
            leaf = res_key(res_ohms(rest))
        elif kind == "capacitor":
            leaf = cap_key(cap_pf(rest))
        else:
            raise RuntimeError(kind)
        out.append((name, map_nodes(kind, nodes), leaf, leaf_pins(kind)))
    return out


def main() -> int:
    cells = parse_inc(INC)
    build_leaves(cells)
    print("=== rx_tia_core ===", flush=True)
    Parent().build(
        "rx_tia_core",
        parent_insts(cells["rx_tia_core"]),
        ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"],
    )
    print("=== rx_aaf ===", flush=True)
    Parent().build(
        "rx_aaf",
        parent_insts(cells["rx_aaf"]),
        ["inp", "inn", "outp", "outn", "vss"],
    )
    # AAF vdd is unused in the schematic and is not a layout pin.
    one = [
        ("tia", ["inp", "inn", "tp", "tn", "vdd", "vss", "gain0", "gain1"],
         "rx_tia_core",
         ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"]),
        ("aaf", ["tp", "tn", "outp", "outn", "vss"],
         "rx_aaf", ["inp", "inn", "outp", "outn", "vss"]),
    ]
    print("=== rx_tia_aaf ===", flush=True)
    Parent().build(
        "rx_tia_aaf", one,
        ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"],
    )
    both = [
        ("tiai", ["inpi", "inni", "tpi", "tni", "vdd", "vss", "gain0", "gain1"],
         "rx_tia_core",
         ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"]),
        ("aafi", ["tpi", "tni", "outpi", "outni", "vss"],
         "rx_aaf", ["inp", "inn", "outp", "outn", "vss"]),
        ("tiaq", ["inpq", "innq", "tpq", "tnq", "vdd", "vss", "gain0", "gain1"],
         "rx_tia_core",
         ["inp", "inn", "outp", "outn", "vdd", "vss", "gain0", "gain1"]),
        ("aafq", ["tpq", "tnq", "outpq", "outnq", "vss"],
         "rx_aaf", ["inp", "inn", "outp", "outn", "vss"]),
    ]
    print("=== rx_tia_aaf_iq ===", flush=True)
    Parent().build(
        "rx_tia_aaf_iq", both,
        ["inpi", "inni", "outpi", "outni", "inpq", "innq", "outpq", "outnq",
         "vdd", "vss", "gain0", "gain1"],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
