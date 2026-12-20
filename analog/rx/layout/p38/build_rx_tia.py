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
        # East room is the bulk tap plus the ring. The parent supply
        # rise is on TopMetal2 at the pin, so the leaf does not need
        # the old 12 um pad.
        fr = self.frame_pins(
            c, bb.left - 2.0, min(bb.bottom, h["dy"], gy) - 3.0,
            tap_right + 8.0, max(bb.top, h["sy"], gy) + 3.0, ring=True)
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
        bx = L.q(sx_pin + 4.0)
        if bx > fr["ox1"] - 4.2:
            bx = L.q(sx_pin - 4.0)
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
        # Both terminals and the body pin sit on the north face. The
        # old 17 um east pad was for an 8 um supply column.
        # Three north pins at 4 um. The old 17 um pad held an 8 um
        # supply column; the TopMetal2 rise does not need that pad.
        fr = self.frame_pins(
            c, bb.left - 1.0, bb.bottom - 1.0, bb.right + 10.0, bb.top + 1.0,
            ring=True)
        # Both terminals on the north face. A south terminal tied to a
        # supply took an 8 um column in the parent gap.
        ax = L.q(xb - 4.0)
        if ax < fr["ox0"] + 4.2:
            ax = L.q(xb + 8.0)
        self.box_m2(c, xb - 0.25, fr["pin_s"] - 0.25, xb + 0.25, yb + 0.25)
        self.box_m2(c, ax - 0.25, fr["pin_s"] - 0.25, xb + 0.25, fr["pin_s"] + 0.25)
        self.box_m2(c, ax - 0.25, fr["pin_s"] - 0.25, ax + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, ax, fr["pin_n"], "a")
        self.faces["a"] = (ax, fr["pin_n"])
        self.box_m2(c, xt - 0.25, yt - 0.25, xt + 0.25, fr["pin_n"] + 0.25)
        self.pin_m2(c, xt, fr["pin_n"], "b")
        self.faces["b"] = (xt, fr["pin_n"])
        # Body pin on the north face, clear of the a and b risers.
        gx = L.q(xt + 4.0)
        if gx > fr["ox1"] - 4.2 or abs(gx - ax) < 3.5:
            gx = L.q(max(xt, ax) + 4.0)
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
        vs24 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal4",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs2tm2 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "TopMetal2",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 1, "vt1_rows": 1,
        })
        vs45 = self.pcell("via_stack", {
            "b_layer": "Metal4", "t_layer": "Metal5",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs5tm2 = self.pcell("via_stack", {
            "b_layer": "Metal5", "t_layer": "TopMetal2",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 1, "vt1_rows": 1,
        })
        m4 = self.ly.layer(50, 0)
        m5 = self.ly.layer(67, 0)
        tm2 = self.ly.layer(134, 0)

        def box_m4(x0, y0, x1, y1):
            c.shapes(m4).insert(pya.DBox(min(x0, x1), min(y0, y1),
                                        max(x0, x1), max(y0, y1)))

        def box_m5(x0, y0, x1, y1):
            c.shapes(m5).insert(pya.DBox(min(x0, x1), min(y0, y1),
                                        max(x0, x1), max(y0, y1)))

        def box_tm2(x0, y0, x1, y1):
            c.shapes(tm2).insert(pya.DBox(min(x0, x1), min(y0, y1),
                                         max(x0, x1), max(y0, y1)))

        supply = {"vdd", "vss"}
        leaf_box = {}
        leaf_pin = {}
        for _name, _nodes, leaf, _pins in insts:
            if leaf in leaf_box:
                continue
            self.ly.read(os.path.join(OUT, f"{leaf}.gds"))
            bb = self.ly.cell(leaf).bbox().to_dtype(self.ly.dbu)
            leaf_box[leaf] = (bb.width(), bb.height(), bb.bottom, bb.top)
            leaf_pin[leaf] = self._load_pins(leaf)

        def pin_is_north(leaf, pin):
            _w, h, bottom, top = leaf_box[leaf]
            _px, py = leaf_pin[leaf][pin]
            return h >= 6.0 and (py - bottom) >= h - 6.0

        # Gap holds one sideways escape. A leaf with pins off the north
        # face needs a lane for each of those pins.
        gaps = []
        for _name, _nodes, leaf, pin_names in insts:
            n_side = sum(1 for pin in pin_names if not pin_is_north(leaf, pin))
            gaps.append(L.q(3.0 + 0.8 * n_side))

        sum_a = 0.0
        max_w = 0.0
        for (_n, _nodes, leaf, _pins), gap in zip(insts, gaps):
            w, h, _b, _t = leaf_box[leaf]
            sum_a += w * h
            max_w = max(max_w, w)
        span = 32.0 + sum(
            leaf_box[leaf][0] + gap
            for (_n, _nodes, leaf, _pins), gap in zip(insts, gaps))
        # Keep the row near a square of the leaf area, and inside the
        # 2.6 mm die. A short row repeats the track channel.
        target = max(max_w + 8.0, (sum_a ** 0.5) * 1.6)
        if span <= 2500.0 and span <= max(target, 900.0):
            row_w_limit = max(max_w + 8.0, span)
        else:
            row_w_limit = max(max_w + 8.0, min(2500.0, max(target, 700.0)))

        # Simulate the rows so each row gap holds that row's Metal4 tracks.
        sim_rows = []
        x = 16.0
        row = []
        for (name, nodes, leaf, pin_names), gap in zip(insts, gaps):
            w, h, _b, _t = leaf_box[leaf]
            if row and x + w > row_w_limit:
                sim_rows.append(row)
                row = []
                x = 16.0
            row.append((name, nodes, leaf, pin_names, w, h, gap))
            x = L.q(x + w + gap)
        if row:
            sim_rows.append(row)

        pitch = 0.90
        row_nets = []
        row_gaps = []
        for row in sim_rows:
            nets = []
            for _name, nodes, _leaf, _pins, _w, _h, _g in row:
                for net in nodes:
                    if net not in supply and net not in nets:
                        nets.append(net)
            row_nets.append(nets)
            # Tracks sit above the row. The next row starts above the
            # last track, both 4 um TopMetal2 supply straps, and 3 um
            # of clearance. A 6 um reserve put the vss strap inside the
            # next row and shorted the core.
            stack = 2.2 + max(len(nets), 1) * pitch + 3.2 + 6.4 + 2.0 + 3.0
            row_gaps.append(L.q(stack))

        spice = [f"* {cell_name} P3.9f", f".subckt {cell_name} " + " ".join(ports)]
        placed = []
        pin_pts = []
        x = 16.0
        y = 16.0
        row_h = 0.0
        row_i = 0
        in_row = 0
        for (name, nodes, leaf, pin_names), gap in zip(insts, gaps):
            pins = leaf_pin[leaf]
            w, h, dx, dy = self._put(c, leaf, x, y)
            for net, pin in zip(nodes, pin_names):
                px, py = pins[pin]
                pin_pts.append((
                    net, L.q(px + dx), L.q(py + dy), x, y, w, h, leaf, pin))
            spice.append(f"X{name} " + " ".join(nodes) + f" {leaf}")
            placed.append((x, y, w, h))
            x = L.q(x + w + gap)
            row_h = max(row_h, h)
            in_row += 1
            if in_row == len(sim_rows[row_i]):
                y = L.q(y + row_h + row_gaps[row_i])
                x = 16.0
                row_h = 0.0
                row_i += 1
                in_row = 0

        row_top = {}
        for _x, y0, _w, h in placed:
            row_top[y0] = max(row_top.get(y0, 0.0), y0 + h)
        # Map each placed row origin to the simulated net list, in order.
        origins = []
        for _x, y0, _w, _h in placed:
            if y0 not in origins:
                origins.append(y0)
        row_track = {}
        for y0, nets in zip(origins, row_nets):
            track0 = L.q(row_top[y0] + 2.2)
            row_track[y0] = {
                net: L.q(track0 + i * pitch) for i, net in enumerate(nets)
            }

        core_r = max(px + w for px, _py, w, _h in placed)
        # One Metal4 column per signal net, east of the rows.
        sig_nets = []
        for _name, nodes, _leaf, _pins in insts:
            for net in nodes:
                if net not in supply and net not in sig_nets:
                    sig_nets.append(net)
        join_x = {}
        join0 = L.q(core_r + 4.0)
        for i, net in enumerate(sig_nets):
            join_x[net] = L.q(join0 + i * 1.2)

        # Supply straps on TopMetal2, one y per row, above the signal tracks.
        sup_y = {}
        for y0 in origins:
            tracks = row_track[y0]
            top_sig = max(tracks.values()) if tracks else row_top[y0] + 2.2
            sup_y[y0] = {
                "vdd": L.q(top_sig + 3.2),
                "vss": L.q(top_sig + 3.2 + 6.4),
            }

        hw_m2 = 0.20
        hw_m4 = 0.20
        for net, px, py, x0, y0, w, h, leaf, pin in pin_pts:
            if net in supply:
                continue
            ty = row_track[y0][net]
            north = h >= 6.0 and py >= y0 + h - 6.0
            if north:
                # The Metal4 stack pad is 0.29 by 0.20. A 0.40 um rise
                # that stops on the pad edge left a 0.14 um Metal2 gap.
                self.box_m2(c, px - 0.25, py - 0.25, px + 0.25, ty + 0.25)
                self.place(c, vs24, px, ty)
            else:
                # Leave the leaf on the nearer side, then rise in the gap.
                west = px <= x0 + w * 0.5
                ex = L.q(x0 - 1.2) if west else L.q(x0 + w + 1.2)
                self.box_m2(c, min(px, ex) - hw_m2, py - hw_m2,
                            max(px, ex) + hw_m2, py + hw_m2)
                self.box_m2(c, ex - hw_m2, min(py, ty) - hw_m2,
                            ex + hw_m2, max(py, ty) + hw_m2)
                self.place(c, vs24, ex, ty)
                px = ex
            gx = join_x[net]
            # Stop on this net's column. A Metal4 vertical here crossed
            # every other track and shorted the core.
            box_m4(min(px, gx) - hw_m4, ty - hw_m4,
                   max(px, gx) + hw_m4, ty + hw_m4)
            self.place(c, vs45, gx, ty)

        for net, gx in join_x.items():
            ys = [row_track[y0][net] for y0 in origins if net in row_track[y0]]
            if len(ys) >= 2:
                box_m5(gx - 0.22, min(ys) - 0.22, gx + 0.22, max(ys) + 0.22)
            elif ys:
                box_m5(gx - 0.22, ys[0] - 0.22, gx + 0.22, ys[0] + 0.22)

        # TopMetal2 supply. Each supply pin rises on its own stack.
        sup_join = {
            "vdd": L.q(join0 + len(sig_nets) * 1.2 + 6.0),
            "vss": L.q(join0 + len(sig_nets) * 1.2 + 14.0),
        }
        for net, px, py, x0, y0, w, h, leaf, pin in pin_pts:
            if net not in supply:
                continue
            sy = sup_y[y0][net]
            north = h >= 6.0 and py >= y0 + h - 6.0
            if north:
                self.box_m2(c, px - 0.4, py - 0.3, px + 0.4, sy + 0.4)
                self.place(c, vs2tm2, px, sy)
                rx = px
            else:
                west = px <= x0 + w * 0.5
                ex = L.q(x0 - 1.4) if west else L.q(x0 + w + 1.4)
                self.box_m2(c, min(px, ex) - 0.3, py - 0.3,
                            max(px, ex) + 0.3, py + 0.3)
                self.box_m2(c, ex - 0.4, min(py, sy) - 0.3,
                            ex + 0.4, max(py, sy) + 0.3)
                self.place(c, vs2tm2, ex, sy)
                rx = ex
            jx = sup_join[net]
            # Strap stops on its own join. A TopMetal2 vertical here
            # crossed the other supply strap and shorted vdd to vss.
            box_tm2(min(rx, jx) - 2.0, sy - 2.0, max(rx, jx) + 2.0, sy + 2.0)
            self.place(c, vs5tm2, jx, sy)
        for net, jx in sup_join.items():
            ys = [sup_y[y0][net] for y0 in origins]
            if len(ys) >= 2:
                box_m5(jx - 1.0, min(ys) - 1.0, jx + 1.0, max(ys) + 1.0)
            elif ys:
                box_m5(jx - 1.0, ys[0] - 1.0, jx + 1.0, ys[0] + 1.0)

        top_track = max(row_top.values())
        for y0 in origins:
            if row_track[y0]:
                top_track = max(top_track, max(row_track[y0].values()))
            top_track = max(top_track, sup_y[y0]["vss"])
        core_r = max(core_r, max(join_x.values()) if join_x else core_r)
        core_r = max(core_r, sup_join["vss"]) + 6.0
        top = top_track + 8.0 + 1.1 * len(ports) + 16.0
        fr = self.frame_pins(c, 6.0, 6.0, core_r, top, ring=True)

        port_x = []
        px = L.q(fr["ox0"] + 8.0)
        for i, port in enumerate(ports):
            if i:
                prev = ports[i - 1]
                step = 10.0 if (port in supply or prev in supply) else 6.0
                px = L.q(px + step)
            port_x.append(px)
        for i, port in enumerate(ports):
            px = port_x[i]
            self.pin_m2(c, px, fr["pin_n"], port)
            self.faces[port] = (px, fr["pin_n"])
            if port in supply:
                # Signal port straps sit just above top_track. A supply
                # stack at top_track+4 landed on the outp strap and
                # shorted outp to vdd and vss.
                sy = L.q(top_track + 4.0 + 1.1 * len(ports) + 4.0
                         + (0.0 if port == "vdd" else 6.4))
                self.box_m2(c, px - 0.5, sy - 0.4, px + 0.5, fr["pin_n"] + 0.4)
                self.place(c, vs2tm2, px, sy)
                jx = sup_join[port]
                box_tm2(min(px, jx) - 2.0, sy - 2.0, max(px, jx) + 2.0, sy + 2.0)
                self.place(c, vs5tm2, jx, sy)
                ys = [sup_y[y0][port] for y0 in origins]
                if ys:
                    box_m5(jx - 1.0, min(min(ys), sy) - 1.0,
                           jx + 1.0, max(max(ys), sy) + 1.0)
                continue
            if port not in join_x:
                continue
            ys = [row_track[y0][port] for y0 in origins if port in row_track[y0]]
            if not ys:
                continue
            strap = L.q(top_track + 2.0 + 1.1 * i)
            self.box_m2(c, px - 0.25, strap - 0.25, px + 0.25, fr["pin_n"] + 0.25)
            self.place(c, vs24, px, strap)
            gx = join_x[port]
            box_m4(min(px, gx) - hw_m4, strap - hw_m4,
                   max(px, gx) + hw_m4, strap + hw_m4)
            self.place(c, vs45, gx, strap)
            box_m5(gx - 0.22, min(min(ys), strap) - 0.22,
                   gx + 0.22, max(max(ys), strap) + 0.22)

        spice.append(".ends")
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
