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
        bb, t = self.place(c, dev, 6.0, 6.0)
        if pcell == "nmos":
            h = self._nmos_hooks(c, vs12, dev, t)
        else:
            h = self._pmos_hooks(c, vs12, dev, t)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = L.q(h[k])
        side = "west"
        gx, gy = self._gate_off_activ(
            c, h["gates"], h["at"], h["al"], h["ar"], side)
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
        # No leaf ring. The parent draws the substrate ring and ties the
        # leaf gnd lip. The TopMetal2 supply rise sits on the pin.
        # The west lip must stay left of the gate contact. The contact
        # sits about 2.5 um west of Activ, and the lip is 0.55 um.
        fr = self.frame_pins(
            c, min(bb.left - 1.2, gx - 1.4), min(bb.bottom, h["dy"], gy) - 1.6,
            max(tap_right + 2.4, bb.left + 12.0),
            max(bb.top, h["sy"], gy) + 1.6, ring=False)
        # The west lip is gnd. A gate Via1 on that lip shorts the gate.
        gx = L.q(max(gx, fr["ix0"] + 0.45))
        self._via12(c, vs12, gx, gy)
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
            self.box_m2(c, h["sx"] - 0.45, h["sy"] - 0.45, h["sx"] + 0.45, y_jog + 0.45)
            self.box_m2(c, min(h["sx"], sx_pin) - 0.45, y_jog - 0.45,
                        max(h["sx"], sx_pin) + 0.45, y_jog + 0.45)
            self.box_m2(c, sx_pin - 0.45, y_jog - 0.45, sx_pin + 0.45, fr["pin_n"] + 0.45)
        else:
            # A 0.50 um source riser is tens of ohms on the bias mirrors.
            # A 0.90 um strap beside the gate Via1 pad left 0.09 um, below
            # the 0.21 um Metal2 space. Widen only clear of that pad.
            hw = 0.45
            # The device gate hook is not at the later gate via. A 0.90 um
            # strap stays 0.50 um wherever existing Metal2 is closer than
            # the 0.21 um space.
            sx = h["sx"]
            narrow = pya.DBox(sx - 0.25, h["sy"] - 0.25, sx + 0.25, fr["pin_n"] + 0.25)
            cuts = []
            m2 = self.ly.layer(10, 0)
            it = c.begin_shapes_rec(m2)
            while not it.at_end():
                b = it.shape().bbox().transformed(it.trans()).to_dtype(self.ly.dbu)
                it.next()
                if b.right < sx - hw - 0.21 or b.left > sx + hw + 0.21:
                    continue
                if not (b & narrow).empty():
                    continue
                cuts.append((b.bottom - 0.21, b.top + 0.21))
            cuts.sort()
            merged = []
            for lo, hi in cuts:
                if merged and lo <= merged[-1][1]:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
                else:
                    merged.append((lo, hi))
            y = h["sy"] - hw
            y_end = fr["pin_n"] + hw
            for lo, hi in merged:
                lo = max(lo, h["sy"])
                hi = min(hi, fr["pin_n"])
                if hi <= lo:
                    continue
                if lo > y:
                    self.box_m2(c, sx - hw, y, sx + hw, lo)
                self.box_m2(c, sx - 0.25, lo - 0.25, sx + 0.25, hi + 0.25)
                y = hi
            if y < y_end:
                self.box_m2(c, sx - hw, y, sx + hw, y_end)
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
        bb, t = self.place(c, dev, 4.0, 4.0)
        bot, top = self._r_terms(dev, t)
        xb = L.q(0.5 * (bot.left + bot.right))
        yb = L.q(0.5 * (bot.bottom + bot.top))
        xt = L.q(0.5 * (top.left + top.right))
        yt = L.q(0.5 * (top.bottom + top.top))
        self._via12(c, vs12, xb, yb)
        self._via12(c, vs12, xt, yt)
        # Both terminals and the body pin sit on the north face. The
        # parent ring replaces the leaf ring.
        # Three north pins need about 12 um. The lip frame is otherwise tight.
        fr = self.frame_pins(
            c, bb.left - 0.8, bb.bottom - 0.8,
            max(bb.right + 3.2, bb.left + 12.0), bb.top + 0.8,
            ring=False)
        # Both terminals on the north face. A south terminal tied to a
        # supply took an 8 um column in the parent gap.
        ax = L.q(xb - 4.0)
        if ax < fr["ox0"] + 4.2:
            ax = L.q(xb + 8.0)
        # 0.50 um terminal straps on the 1.875 kohm bias resistor added
        # several ohms in series with the reference current.
        hw_r = 0.45 if ohms < 5000.0 else 0.25
        self.box_m2(c, xb - hw_r, fr["pin_s"] - hw_r, xb + hw_r, yb + hw_r)
        self.box_m2(c, min(ax, xb) - hw_r, fr["pin_s"] - hw_r,
                    max(ax, xb) + hw_r, fr["pin_s"] + hw_r)
        self.box_m2(c, ax - hw_r, fr["pin_s"] - hw_r, ax + hw_r, fr["pin_n"] + hw_r)
        self.pin_m2(c, ax, fr["pin_n"], "a")
        self.faces["a"] = (ax, fr["pin_n"])
        self.box_m2(c, xt - hw_r, yt - hw_r, xt + hw_r, fr["pin_n"] + hw_r)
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
        bb, t = self.place(c, dev, 4.0, 4.0)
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
            c, bb.left - 1.0, bb.bottom - 1.0, bb.right + 1.0, bb.top + 1.0,
            ring=False)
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
        vs3tm2 = self.pcell("via_stack", {
            "b_layer": "Metal3", "t_layer": "TopMetal2",
            "vn_columns": 2, "vn_rows": 2,
            "vt1_columns": 1, "vt1_rows": 1,
        })
        vs35 = self.pcell("via_stack", {
            "b_layer": "Metal3", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        m3 = self.ly.layer(30, 0)
        m4 = self.ly.layer(50, 0)
        m5 = self.ly.layer(67, 0)
        tm2 = self.ly.layer(134, 0)

        def box_m4(x0, y0, x1, y1):
            c.shapes(m4).insert(pya.DBox(min(x0, x1), min(y0, y1),
                                        max(x0, x1), max(y0, y1)))

        def box_m5(x0, y0, x1, y1):
            c.shapes(m5).insert(pya.DBox(min(x0, x1), min(y0, y1),
                                        max(x0, x1), max(y0, y1)))

        def box_m3(x0, y0, x1, y1):
            c.shapes(m3).insert(pya.DBox(min(x0, x1), min(y0, y1),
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
            # Short leaves put every pin within 6 um of the top. Only a
            # pin on the north face may rise at its own x.
            return (py - bottom) >= h - 1.6

        # Side pins leave on a Metal2 jog in the gap. Leaves with no side
        # pin sit 1.6 um apart.
        gaps = []
        for _name, _nodes, leaf, pin_names in insts:
            n_side = sum(1 for pin in pin_names if not pin_is_north(leaf, pin))
            gap = L.q(2.2 + 0.9 * n_side)
            # The IQ supply rise needs a TopMetal channel between the
            # core and the anti-alias filter. A 2 um gap put that rise
            # on the filter and shorted the parent.
            if cell_name == "rx_tia_aaf_iq" and leaf == "rx_tia_core":
                gap = L.q(max(gap, 16.0))
            gaps.append(gap)

        # A cell that already has Metal4 or Metal5 cannot carry a parent
        # Metal4 track. Those cells keep their tracks above the row.
        leaf_block = {}
        leaf_plate = {}
        for leaf in leaf_box:
            cell = self.ly.cell(leaf)
            blocked = False
            plate = None
            for layer, _dt in ((50, 0), (67, 0), (126, 0)):
                reg = pya.Region(cell.begin_shapes_rec(self.ly.layer(layer, 0)))
                if reg.is_empty():
                    continue
                blocked = True
                bb5 = reg.bbox().to_dtype(self.ly.dbu)
                if plate is None:
                    plate = [bb5.left, bb5.bottom, bb5.right, bb5.top]
                else:
                    plate[0] = min(plate[0], bb5.left)
                    plate[1] = min(plate[1], bb5.bottom)
                    plate[2] = max(plate[2], bb5.right)
                    plate[3] = max(plate[3], bb5.top)
            leaf_block[leaf] = blocked
            leaf_plate[leaf] = None if plate is None else tuple(plate)
        # A parent strap may cross a leaf on TopMetal2 only where that leaf
        # has no TopMetal2 of its own. The bottom 8 um is the usual free band.
        leaf_tm2 = {}
        for leaf in leaf_box:
            cell = self.ly.cell(leaf)
            reg = pya.Region(cell.begin_shapes_rec(self.ly.layer(134, 0)))
            if reg.is_empty():
                leaf_tm2[leaf] = None
            else:
                tb = reg.bbox().to_dtype(self.ly.dbu)
                leaf_tm2[leaf] = (tb.left, tb.bottom, tb.right, tb.top)

        # Plates first. Clear leaves fill the width beside a plate, so a
        # tall MIM row is not left half empty. A row with any plate keeps
        # its tracks above the row.
        order = [i for i, inst in enumerate(insts) if leaf_block[inst[2]]]
        order += [i for i, inst in enumerate(insts) if not leaf_block[inst[2]]]
        insts_ord = [insts[i] for i in order]
        gaps_ord = [gaps[i] for i in order]

        sum_a = 0.0
        max_w = 0.0
        for (_n, _nodes, leaf, _pins), gap_i in zip(insts_ord, gaps_ord):
            w, h, _b, _t = leaf_box[leaf]
            sum_a += w * h
            max_w = max(max_w, w)
        span = 32.0 + sum(
            leaf_box[leaf][0] + gap_i
            for (_n, _nodes, leaf, _pins), gap_i in zip(insts_ord, gaps_ord))
        target = max(max_w + 8.0, (sum_a ** 0.5) * 1.25)
        # Fit-to-box row widths. A 300 um cap made the TIA core taller and
        # larger, so the TIA core keeps the pack that measured 0.2073 mm2.
        # The CTSD cap is kept: that parent measured 0.4088 mm2 against
        # 0.4288 mm2 before this pack. A miss is reported after the write.
        # The rectangle is not grown.
        row_cap = {
            "rx_ctsd": 480.0,
            "rx_ctsd_ota": 200.0,
            "rx_ctsd_cmp": 240.0,
            # Side-by-side I and Q put the next row's vdd strap in the
            # lower core vss rise and shorted the supplies. One leaf per
            # row lets the core vss pad land on the following AAF strap,
            # the same path that passes on rx_tia_aaf.
            "rx_tia_aaf_iq": 470.0,
        }.get(cell_name)
        row_floor = {
            "rx_tia_core": 240.0,
            "rx_aaf": 180.0,
            "rx_tia_aaf": 360.0,
            "rx_tia_aaf_iq": 500.0,
        }.get(cell_name, 220.0)
        if row_cap is not None:
            target = max(max_w + 8.0, min(target, row_cap))
            row_floor = min(row_floor, row_cap)
        if span <= 2500.0 and span <= max(target, row_floor):
            row_w_limit = max(max_w + 8.0, span)
        else:
            row_w_limit = max(max_w + 8.0, min(2500.0, max(target, row_floor)))

        sim_rows = []
        x = 16.0
        row = []
        row_blocked = False
        for (name, nodes, leaf, pin_names), gap_i in zip(insts_ord, gaps_ord):
            w, h, _b, _t = leaf_box[leaf]
            blocked = leaf_block[leaf]
            if row and x + w > row_w_limit:
                sim_rows.append(row)
                row = []
                x = 16.0
            if not row:
                row_blocked = blocked
            row_blocked = row_blocked or blocked
            row.append((name, nodes, leaf, pin_names, w, h, gap_i, blocked))
            x = L.q(x + w + gap_i)
        if row:
            sim_rows.append(row)

        pitch = 0.70
        # Clock and DAC bit nets measured hundreds of ohms on the 0.40 um
        # tracks. Those nets use a wider track and a wider pitch.
        fast = {"clk", "clkb", "bit", "bitb", "out", "outb", "dq", "dqb"}
        # Signal tracks of a clear row sit over the leaves. Supplies leave
        # on a Metal3 bus in a 3.6 um gap, so the row gap is not a TopMetal2
        # strap channel. A plate row still keeps its tracks above the MIM.
        row_nets = []
        row_gaps = []
        row_pitches = []
        row_is_block = []
        row_strap_in = []
        for row in sim_rows:
            nets = []
            blocked = False
            row_h = 0.0
            strap_in = row_h_ok = True
            for _name, nodes, leaf, _pins, _w, h, _g, blk in row:
                blocked = blocked or blk
                row_h = max(row_h, h)
                for net in nodes:
                    if net not in supply and net not in nets:
                        nets.append(net)
                tm2_box = leaf_tm2[leaf]
                bottom = leaf_box[leaf][2]
                if (tm2_box is not None and tm2_box[1] < bottom + 7.90
                        and tm2_box[3] > bottom + 1.30):
                    strap_in = False
                # The standard-cell flop is shorter than the strap band, and
                # a strap across it tied an internal node to vdd.
                if leaf.startswith("sg13g2_"):
                    strap_in = False
            if row_h < 9.0:
                strap_in = False
                row_h_ok = False
            row_nets.append(nets)
            row_is_block.append(blocked)
            row_strap_in.append(strap_in and row_h_ok)
            row_pitch = 1.40 if any(net in fast for net in nets) else pitch
            row_pitches.append(row_pitch)
            if strap_in and row_h_ok:
                # Straps sit in the free TopMetal2 band of the row.
                # The gap holds the tracks of a plate row, or the buses.
                if blocked:
                    row_gaps.append(L.q(3.2 + max(len(nets), 1) * row_pitch + 1.6))
                else:
                    need = 1.0 + max(len(nets), 1) * row_pitch + 0.6
                    spill = max(0.0, need - row_h)
                    row_gaps.append(L.q(3.2 + spill))
            elif blocked:
                row_gaps.append(L.q(5.4 + 3.2 + max(len(nets), 1) * row_pitch + 1.6))
            else:
                need = 1.0 + max(len(nets), 1) * row_pitch + 0.6
                spill = max(0.0, need - row_h)
                row_gaps.append(L.q(5.4 + 3.6 + spill))

        spice = [f"* {cell_name} P3.9h", f".subckt {cell_name} " + " ".join(ports)]
        placed = []
        placed_leaf = []
        pin_pts = []
        x = 16.0
        y = 16.0
        row_h = 0.0
        row_i = 0
        in_row = 0
        flat = []
        for row in sim_rows:
            flat.extend(row)
        for name, nodes, leaf, pin_names, _w0, _h0, gap_i, _blk in flat:
            pins = leaf_pin[leaf]
            w, h, dx, dy = self._put(c, leaf, x, y)
            for net, pin in zip(nodes, pin_names):
                px, py = pins[pin]
                pin_pts.append((
                    net, L.q(px + dx), L.q(py + dy), x, y, w, h, leaf, pin))
            spice.append(f"X{name} " + " ".join(nodes) + f" {leaf}")
            placed.append((x, y, w, h))
            placed_leaf.append((leaf, dx, dy))
            x = L.q(x + w + gap_i)
            row_h = max(row_h, h)
            in_row += 1
            if in_row == len(sim_rows[row_i]):
                y = L.q(y + row_h + row_gaps[row_i])
                x = 16.0
                row_h = 0.0
                row_i += 1
                in_row = 0

        keep = []
        for leaf, dx, dy in placed_leaf:
            box = leaf_plate[leaf]
            if box is None:
                continue
            keep.append((
                box[0] + dx - 0.9, box[1] + dy - 0.9,
                box[2] + dx + 0.9, box[3] + dy + 0.9))

        def hits_keep(x0, y0, x1, y1):
            xa, xb = min(x0, x1), max(x0, x1)
            ya, yb = min(y0, y1), max(y0, y1)
            for kx0, ky0, kx1, ky1 in keep:
                if xa < kx1 and xb > kx0 and ya < ky1 and yb > ky0:
                    return True
            return False

        row_top = {}
        row_bot = {}
        row_right = {}
        for x0, y0, w, h in placed:
            row_top[y0] = max(row_top.get(y0, 0.0), y0 + h)
            row_bot[y0] = y0
            row_right[y0] = max(row_right.get(y0, 0.0), x0 + w)
        origins = []
        for _x, y0, _w, _h in placed:
            if y0 not in origins:
                origins.append(y0)
        row_track = {}
        for y0, nets, gap_i, blocked, row_pitch in zip(
                origins, row_nets, row_gaps, row_is_block, row_pitches):
            tracks = {}
            if blocked:
                y_try = L.q(row_top[y0] + 2.8)
            else:
                y_try = L.q(row_bot[y0] + 1.0)
            y_lim = L.q(row_top[y0] + gap_i - 1.4)
            x_hi = L.q(row_right[y0] + 2.0)
            for net in nets:
                placed_track = False
                y_scan = y_try
                half = 0.55 if net in fast else 0.25
                while y_scan <= y_lim + 1e-6:
                    if not hits_keep(14.0, y_scan - half, x_hi, y_scan + half):
                        tracks[net] = y_scan
                        placed_track = True
                        y_try = L.q(y_scan + row_pitch)
                        break
                    y_scan = L.q(y_scan + 0.35)
                if not placed_track:
                    raise RuntimeError(
                        f"{cell_name} no Metal4 track for {net} on row {y0:.1f}")
            row_track[y0] = tracks

        core_r = max(px + w for px, _py, w, _h in placed)
        sig_nets = []
        for _name, nodes, _leaf, _pins in insts:
            for net in nodes:
                if net not in supply and net not in sig_nets:
                    sig_nets.append(net)
        join_x = {}
        join0 = L.q(core_r + 4.0)
        join_step = 2.40 if any(net in fast for net in sig_nets) else 1.20
        for i, net in enumerate(sig_nets):
            join_x[net] = L.q(join0 + i * join_step)

        # Metal3 supply buses sit just above each row. One stack per row
        # rises to the cell TopMetal2 straps, east of the join columns.
        bus_y = {}
        for y0 in origins:
            bus_y[y0] = {
                "vdd": L.q(row_top[y0] + 0.70),
                "vss": L.q(row_top[y0] + 1.50),
            }

        hw_m2 = 0.20
        hw_m4 = 0.20
        # Signal Metal5 columns cross the supply-bus height. A supply
        # stack on one of those columns shorts the supply to the signal.
        keep_x = []
        for net, px, py, x0, y0, w, h, leaf, pin in pin_pts:
            if net in supply:
                continue
            ty = row_track[y0][net]
            wide = net in fast
            hw2 = 0.45 if wide else hw_m2
            # A 1.40 um rise on the flop clock pin left 0.10 um to the
            # 2 um supply riser 1.80 um away. 0.80 um keeps the space.
            hw_rise = 0.40 if wide else 0.25
            hw4 = 0.55 if wide else hw_m4
            hw5 = 0.55 if wide else 0.16
            north = py >= y0 + h - 1.6
            if north:
                rx = px
            else:
                west = px <= x0 + w * 0.5
                rx = L.q(x0 - 1.1) if west else L.q(x0 + w + 1.1)
                self.box_m2(c, min(px, rx) - hw2, py - hw2,
                            max(px, rx) + hw2, py + hw2)
            keep_x.append(rx)
            escape = L.q(row_top[y0] + row_gaps[origins.index(y0)] - 1.0)
            # Rise above the row on Metal2, then drop on Metal5 to the
            # Metal4 track. A Metal4 drop would cross the other tracks.
            self.box_m2(c, rx - hw_rise, min(py, escape) - hw_rise,
                        rx + hw_rise, max(py, escape) + hw_rise)
            self.place(c, vs24, rx, escape)
            self.place(c, vs45, rx, escape)
            if abs(escape - ty) > 0.05:
                if hits_keep(rx - hw5, min(escape, ty), rx + hw5, max(escape, ty)):
                    raise RuntimeError(
                        f"{cell_name} Metal5 drop {net} crosses a plate")
                box_m5(rx - hw5, min(escape, ty) - hw5,
                       rx + hw5, max(escape, ty) + hw5)
                self.place(c, vs45, rx, ty)
            gx = join_x[net]
            if hits_keep(min(rx, gx), ty - hw4, max(rx, gx), ty + hw4):
                raise RuntimeError(
                    f"{cell_name} Metal4 track {net} at {ty:.2f} crosses a plate")
            box_m4(min(rx, gx) - hw4, ty - hw4,
                   max(rx, gx) + hw4, ty + hw4)
            self.place(c, vs45, gx, ty)

        for net, gx in join_x.items():
            ys = [row_track[y0][net] for y0 in origins if net in row_track[y0]]
            keep_x.append(gx)
            hw5j = 0.70 if net in fast else 0.22
            if len(ys) >= 2:
                box_m5(gx - hw5j, min(ys) - hw5j, gx + hw5j, max(ys) + hw5j)
            elif ys:
                box_m5(gx - hw5j, ys[0] - hw5j, gx + hw5j, ys[0] + hw5j)

        # Supply pins rise on Metal2 to the row Metal3 bus. The bus ends
        # east of the signal joins, then TopMetal2 ties the rows.
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        sup_join = {
            "vdd": L.q(join0 + len(sig_nets) * join_step + 6.0),
            "vss": L.q(join0 + len(sig_nets) * join_step + 12.0),
        }
        bus_x0 = {}
        for net, px, py, x0, y0, w, h, leaf, pin in pin_pts:
            if net not in supply:
                continue
            by = bus_y[y0][net]
            north = py >= y0 + h - 1.6
            if north:
                rx = px
            else:
                west = px <= x0 + w * 0.5
                rx = L.q(x0 - 1.0) if west else L.q(x0 + w + 1.0)
                self.box_m2(c, min(px, rx) - 0.3, py - 0.3,
                            max(px, rx) + 0.3, py + 0.3)
            # A short leaf on a tall row climbs more than 100 um. A 0.50 um
            # Metal2 riser on that climb is tens of ohms.
            # Bias-row climbs are under 8 um, and a 0.50 um riser still
            # adds several ohms at the mirror sources. Start at 2 um and
            # let the close-pin clamp shrink it.
            hw_sup = 1.00
            # A 2 um riser on the flop VDD pin covered the D pin 1.0 um away
            # and tied an internal node to vdd.
            for _n2, px2, py2, x02, y02, _w2, _h2, leaf2, _p2 in pin_pts:
                if leaf2 != leaf or abs(y02 - y0) > 0.05:
                    continue
                if abs(px2 - px) < 0.05 and abs(py2 - py) < 0.05:
                    continue
                if abs(px2 - rx) < 1.80:
                    hw_sup = 0.25
            self.box_m2(c, rx - hw_sup, min(py, by) - hw_sup,
                        rx + hw_sup, max(py, by) + hw_sup)
            self.place(c, vs23, rx, by)
            bus_x0[(y0, net)] = min(bus_x0.get((y0, net), rx), rx)
        for y0 in origins:
            for net in supply:
                if (y0, net) not in bus_x0:
                    continue
                by = bus_y[y0][net]
                jx = sup_join[net]
                box_m3(bus_x0[(y0, net)] - 0.2, by - 0.2, jx + 0.2, by + 0.2)
                self.place(c, vs3tm2, jx, by)
        # TopMetal2 straps run beside each row and drop to the Metal3 bus.
        # vdd straps stop at the vdd join. vss straps are fed from a west
        # vertical so they do not cross the vdd vertical.
        vss_west = 8.0
        strap_vss_ys = []
        for y0 in origins:
            x0s = [bus_x0[(y0, net)] for net in supply if (y0, net) in bus_x0]
            if not x0s:
                continue
            x_left = min(x0s)
            row_i = origins.index(y0)
            row_h = row_top[y0] - row_bot[y0]
            if row_strap_in[row_i]:
                # Straps cross the leaves on TopMetal2. Leaves stop at Metal3.
                straps = {
                    "vdd": L.q(row_bot[y0] + 2.40),
                    "vss": L.q(row_bot[y0] + 6.80),
                }
            else:
                straps = {
                    "vdd": L.q(row_top[y0] + 3.40),
                    "vss": L.q(row_top[y0] + 7.80),
                }

            plate_x = []
            if row_is_block[row_i]:
                for leaf, dx, dy in placed_leaf:
                    box = leaf_plate[leaf]
                    if box is None:
                        continue
                    top = box[3] + dy
                    bot = box[1] + dy
                    if top < row_bot[y0] or bot > row_top[y0]:
                        continue
                    plate_x.append((box[0] + dx - 1.6, box[2] + dx + 1.6))

            def clear_drop(x, lo, hi, taken):
                x = min(max(x, lo), hi)
                for _step in range(40):
                    jump = None
                    for px0, px1 in plate_x:
                        if px0 < x < px1:
                            jump = px1 if (px1 - x) <= (x - px0) else px0
                            break
                    hit = None
                    if jump is None:
                        for kx in keep_x:
                            if abs(x - kx) < 2.20:
                                hit = kx
                                break
                    if jump is None and hit is None:
                        for tx in taken:
                            if abs(x - tx) < 6.0:
                                hit = tx
                                break
                    if jump is None and hit is None:
                        return L.q(x)
                    if jump is not None:
                        x = jump + 1.60 if jump >= x else jump - 1.60
                    else:
                        x = hit + 1.40
                        if x > hi:
                            x = hit - 1.40
                    if x < lo or x > hi:
                        return None
                return None

            drops = {}
            # A vss drop beside the vdd join stack shorted the supplies.
            for net, lo, hi in (
                ("vdd", bus_x0.get((y0, "vdd"), 0.0) + 1.2,
                 sup_join["vdd"] - 4.0),
                ("vss", bus_x0.get((y0, "vss"), 0.0) + 1.2,
                 min(sup_join["vss"] - 4.0, sup_join["vdd"] - 4.0)
                 if bus_x0.get((y0, "vss"), 0.0) < sup_join["vdd"] - 8.0
                 else sup_join["vss"] - 4.0),
            ):
                if (y0, net) not in bus_x0 or hi - lo < 4.0:
                    drops[net] = []
                    continue
                raw = [lo + 1.0]
                x = lo + 40.0
                while x < hi - 4.0:
                    raw.append(x)
                    x += 40.0
                raw.append(hi - 1.0)
                pts = []
                for cand in raw:
                    got = clear_drop(cand, lo, hi, pts)
                    if got is not None and all(abs(got - p) >= 6.0 for p in pts):
                        pts.append(got)
                drops[net] = pts
            # The vdd strap stays continuous. A vss drop crosses that
            # height on Metal5, so the TopMetal2 strap is not cut.
            placed_vdd = []
            if (y0, "vdd") in bus_x0:
                sy = straps["vdd"]
                vdd_lo = bus_x0[(y0, "vdd")]
                box_tm2(vdd_lo, sy - 1.05, sup_join["vdd"], sy + 1.05)
                placed_vdd = []
                for cand in drops.get("vdd", []):
                    xv = clear_drop(cand, vdd_lo + 1.2, sup_join["vdd"] - 1.2,
                                    placed_vdd)
                    if xv is None:
                        continue
                    placed_vdd.append(xv)
                    # Metal5 carries the drop. A TopMetal2 riser from the
                    # bus would cross the vss strap that sits over the row.
                    self.place(c, vs35, xv, bus_y[y0]["vdd"])
                    box_m5(xv - 1.00, min(bus_y[y0]["vdd"], sy) - 1.00,
                           xv + 1.00, max(bus_y[y0]["vdd"], sy) + 1.00)
                    self.place(c, vs5tm2, xv, sy)
            if (y0, "vss") in bus_x0:
                sy = straps["vss"]
                strap_vss_ys.append(sy)
                xa, xb = vss_west, max(x_left, row_right[y0])
                box_tm2(xa, sy - 1.05, xb, sy + 1.05)
                vss_taken = list(placed_vdd)
                for cand in drops["vss"]:
                    xv = clear_drop(
                        cand, bus_x0[(y0, "vss")] + 1.2,
                        min(sup_join["vss"], sup_join["vdd"]) - 1.2,
                        vss_taken)
                    if xv is None:
                        continue
                    # Keep the Metal3 via pad off the vdd drop beside it.
                    if any(abs(xv - px) < 2.40 for px in placed_vdd):
                        xv = clear_drop(
                            xv + 2.60, bus_x0[(y0, "vss")] + 1.2,
                            min(sup_join["vss"], sup_join["vdd"]) - 1.2,
                            vss_taken)
                    if xv is None or any(abs(xv - px) < 2.40 for px in placed_vdd):
                        continue
                    vss_taken.append(xv)
                    self.place(c, vs35, xv, bus_y[y0]["vss"])
                    box_m5(xv - 1.00, min(bus_y[y0]["vss"], sy) - 1.00,
                           xv + 1.00, max(bus_y[y0]["vss"], sy) + 1.00)
                    self.place(c, vs5tm2, xv, sy)
                if (cell_name == "rx_tia_core" and row_h > 120.0
                        and (y0, "vdd") in bus_x0):
                    # The bias capacitor row kept one supply drop, at the
                    # join. The bias resistor and one mirror then sat on a
                    # 0.40 um Metal3 bus tens of ohms from the strap.
                    # Columns 310 and 316 are clear of Metal2-Metal5 from
                    # the strap up to the bus, and clear of the plates.
                    for net, xv, sy_x in (
                        ("vdd", 310.0, straps["vdd"]),
                        ("vss", 316.0, straps["vss"]),
                    ):
                        self.place(c, vs35, xv, bus_y[y0][net])
                        box_m5(xv - 1.00, min(bus_y[y0][net], sy_x) - 1.00,
                               xv + 1.00, max(bus_y[y0][net], sy_x) + 1.00)
                        self.place(c, vs5tm2, xv, sy_x)
        # A 0.40 um Metal3 bus is about 88 ohm across a long row.
        # Widen vdd on the free side of the bus on every parent.
        # vss cannot widen into the via pads above it, so a Metal5
        # strap beside the vss bus carries the return on the core.
        m2_reg = pya.Region(c.begin_shapes_rec(self.ly.layer(10, 0)))
        m4_reg = pya.Region(c.begin_shapes_rec(m4))
        m5_reg = pya.Region(c.begin_shapes_rec(m5))
        for y0 in origins:
            vdd_span = (
                sup_join["vdd"] - bus_x0[(y0, "vdd")]
                if (y0, "vdd") in bus_x0 else 0.0)
            if vdd_span > 80.0:
                by = bus_y[y0]["vdd"]
                # A 3.20 um drop on the CTSD OTA left 0.155 um to the
                # leaf Metal3. M3.b needs 0.21 um.
                drop = 3.00 if cell_name == "rx_ctsd_ota" else 3.20
                box_m3(bus_x0[(y0, "vdd")] - 0.2, by - drop,
                       sup_join["vdd"] + 0.2, by + 0.20)
        if cell_name == "rx_tia_core":
            for y0 in origins:
                vss_span = (
                    sup_join["vss"] - bus_x0[(y0, "vss")]
                    if (y0, "vss") in bus_x0 else 0.0)
                if vss_span <= 80.0:
                    continue
                # Jog stitches are only for the bias rows. Other long rows
                # already have their supply drops, and a via beside a drop
                # violates metal and via spacing.
                row_h_here = row_top[y0] - y0
                by = bus_y[y0]["vss"]
                bus_box = pya.DBox(
                    bus_x0[(y0, "vss")] - 0.4, by - 0.25,
                    sup_join["vss"] + 0.4, by + 0.25).to_itype(self.ly.dbu)
                risers = []
                for poly in (m2_reg & pya.Region(bus_box)).each():
                    bb = poly.bbox().to_dtype(self.ly.dbu)
                    # The bus clip cuts the riser to the bus height, so
                    # the overlap is wide enough and short.
                    if bb.width() < 3.0:
                        risers.append(L.q(0.5 * (bb.left + bb.right)))
                risers = sorted(set(x for x in risers if x <= 340.0))
                if len(risers) < 2:
                    continue
                x0s, x1s = risers[0], risers[-1]
                strap = None
                for step in range(8):
                    cand = L.q(by + 1.70 + 0.20 * step)
                    strap_box = pya.DBox(
                        x0s - 0.6, cand - 0.40, x1s + 0.6, cand + 0.40)
                    hit = m5_reg & pya.Region(strap_box.to_itype(self.ly.dbu))
                    if hit.is_empty():
                        strap = cand
                        break
                if strap is None:
                    # A signal Metal5 column can block the west end. Keep
                    # the strap on the east bias devices when that band is clear.
                    risers = [x for x in risers if x >= 200.0]
                    if len(risers) >= 2:
                        x0s, x1s = risers[0], risers[-1]
                        for step in range(8):
                            cand = L.q(by + 1.70 + 0.20 * step)
                            strap_box = pya.DBox(
                                x0s - 0.6, cand - 0.40,
                                x1s + 0.6, cand + 0.40)
                            hit = m5_reg & pya.Region(
                                strap_box.to_itype(self.ly.dbu))
                            if hit.is_empty():
                                strap = cand
                                break
                if strap is None:
                    print(
                        f"{cell_name} skip vss Metal5 strap above {by:.2f}",
                        flush=True)
                    continue
                box_m5(x0s - 0.40, strap - 0.40, x1s + 0.40, strap + 0.40)
                # Signal Metal5 columns end just under the strap and share
                # the riser x. A stitch on that x shorts the signal, so the
                # via jogs onto a clear column and the bus carries the jog.
                stitched = []

                def clear_col(x, jog):
                    if not jog:
                        col = pya.DBox(
                            x - 0.45, by + 0.30, x + 0.45, strap - 0.45)
                        hit = m5_reg & pya.Region(col.to_itype(self.ly.dbu))
                        return hit.is_empty()
                    # A jogged via is not on a supply riser. Keep its
                    # Metal4 and Metal5 off the signal columns and drops.
                    # The rise is Metal5 only. Metal4 of the via stack
                    # sits at the bus. Signal columns are 1.48 um apart,
                    # so the keep-out is the drawn half width plus space.
                    # Stop below the strap. The strap is already drawn,
                    # and a check that reaches it rejects every jog.
                    rise = pya.DBox(
                        x - 0.64, by + 0.20, x + 0.64, strap - 0.45)
                    pad = pya.DBox(
                        x - 0.64, by - 0.45, x + 0.64, by + 0.55)
                    return (
                        m5_reg & pya.Region(rise.to_itype(self.ly.dbu))
                    ).is_empty() and (
                        m4_reg & pya.Region(pad.to_itype(self.ly.dbu))
                    ).is_empty()

                def stitch(x):
                    if any(abs(x - s) < 1.60 for s in stitched):
                        return False
                    self.place(c, vs35, x, by)
                    box_m5(x - 0.40, by, x + 0.40, strap)
                    stitched.append(x)
                    return True

                for xr in risers:
                    steps = (0.0,) if not (250.0 < by < 290.0) else (
                        0.0, 0.9, -0.9, 1.4, -1.4, 1.9, -1.9, 2.4, -2.4)
                    for dx in steps:
                        xj = L.q(xr + dx)
                        if xj < x0s or xj > x1s:
                            continue
                        if not clear_col(xj, abs(dx) > 0.05):
                            continue
                        if abs(dx) > 0.05:
                            box_m3(
                                min(xr, xj) - 0.55, by - 0.20,
                                max(xr, xj) + 0.55, by + 0.20)
                        stitch(xj)
                        break
                if 250.0 < by < 290.0 and stitched:
                    # The Metal5 strap is on vss, but its resistance did
                    # not enter the RC extract. A Metal3 strap above the
                    # via pads is extracted with the bus.
                    sy3 = L.q(by + 1.70)
                    # The strap has to reach the row join. Stopping at the
                    # last bias riser left the east bus as the return path.
                    x_east = sup_join["vss"]
                    box_m3(x0s - 0.40, sy3 - 0.50, x_east + 0.40, sy3 + 1.15)
                    for xr in stitched:
                        box_m3(xr - 0.40, by, xr + 0.40, sy3)
                    box_m3(x_east - 0.50, by, x_east + 0.50, sy3)
        # Long supply climbs are still 2 um. Widen each climb into the
        # free Metal2 beside it, and keep the 0.21 um space.
        m2_lay = self.ly.layer(10, 0)
        climbs = []
        for s in c.shapes(m2_lay).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(self.ly.dbu)
            if b.height() > 40.0 and 1.6 <= b.width() <= 2.2:
                climbs.append(b)
        for b in climbs:
            obstacles = pya.Region(c.begin_shapes_rec(m2_lay))
            # Drop the climb itself so it does not block its own widen.
            own = pya.Region(b.to_itype(self.ly.dbu))
            obstacles = obstacles - own
            span = pya.DBox(
                b.left - 3.0, b.bottom + 0.4, b.right + 3.0, b.top - 0.4)
            near = obstacles & pya.Region(span.to_itype(self.ly.dbu))
            left = b.left - 2.4
            right = b.right + 2.4
            for poly in near.each():
                ob = poly.bbox().to_dtype(self.ly.dbu)
                if ob.right <= b.left + 0.01:
                    left = max(left, ob.right + 0.21)
                elif ob.left >= b.right - 0.01:
                    right = min(right, ob.left - 0.21)
                else:
                    left = b.left
                    right = b.right
                    break
            left = L.q(max(left, b.left - 2.4))
            right = L.q(min(right, b.right + 2.4))
            if right - left > b.width() + 0.15:
                self.box_m2(c, left, b.bottom, right, b.top)
                print(
                    f"widen climb x {0.5 * (b.left + b.right):.2f} "
                    f"{b.width():.2f} -> {right - left:.2f}",
                    flush=True)
        if strap_vss_ys:
            box_tm2(vss_west - 1.05, min(strap_vss_ys) - 1.05,
                    vss_west + 1.05, max(strap_vss_ys) + 1.05)
        top_track_guess = max(row_top.values())
        for y0 in origins:
            if row_track[y0]:
                top_track_guess = max(top_track_guess, max(row_track[y0].values()))
            top_track_guess = max(top_track_guess, bus_y[y0]["vss"])
        strap_y = {
            "vdd": L.q(top_track_guess + 4.0),
            "vss": L.q(top_track_guess + 8.6),
        }
        for net, jx in sup_join.items():
            ys = [bus_y[y0][net] for y0 in origins if (y0, net) in bus_x0]
            if not ys:
                continue
            sy = strap_y[net]
            # The vertical alone ties the row stacks. A full-width strap
            # crossed the other supply vertical and shorted vdd to vss.
            box_tm2(jx - 1.2, min(ys) - 1.2, jx + 1.2, sy + 1.2)
            # The west vss pin connection is drawn after the supply pin
            # straps. A strap at this height crosses the vdd vertical.

        top_track = max(row_top.values())
        for y0 in origins:
            if row_track[y0]:
                top_track = max(top_track, max(row_track[y0].values()))
            top_track = max(top_track, bus_y[y0]["vss"])
        top_track = max(top_track, strap_y["vss"])
        core_r = max(core_r, max(join_x.values()) if join_x else core_r)
        core_r = max(core_r, sup_join["vss"]) + 6.0
        port_pitch = 1.80 if any(port in fast for port in ports) else 1.10
        top = top_track + 8.0 + port_pitch * len(ports) + 10.0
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
                sy = L.q(top_track + 4.0 + port_pitch * len(ports) + 4.0
                         + (0.0 if port == "vdd" else 6.4))
                # A 1 um pin drop carried the core current and dropped
                # about 20 mV. Supply pins are 10 um apart.
                self.box_m2(c, px - 1.5, sy - 0.4, px + 1.5, fr["pin_n"] + 0.4)
                self.place(c, vs2tm2, px, sy)
                # One TopMetal2 stack still dropped about 12 ohm from
                # the pin to the row join. A second stack sits in the
                # gap toward the next pin. Supply pins are 10 um apart.
                # TopMetal1 pads are 1.9 um; 3.4 um centers left a
                # 1.50 um gap against TM1.b 1.64 um.
                px2 = L.q(px + 3.7)
                self.box_m2(c, px, sy - 0.5, px2 + 1.0, sy + 0.5)
                self.box_m2(c, px2 - 1.0, sy - 0.4, px2 + 1.0, sy + 1.2)
                self.place(c, vs2tm2, px2, sy)
                jx = sup_join[port]
                box_tm2(min(px, jx) - 1.2, sy - 1.2, max(px, jx) + 1.2, sy + 1.2)
                box_tm2(jx - 1.2, min(strap_y[port], sy) - 1.2,
                        jx + 1.2, max(strap_y[port], sy) + 1.2)
                continue
            if port not in join_x:
                continue
            ys = [row_track[y0][port] for y0 in origins if port in row_track[y0]]
            if not ys:
                continue
            strap = L.q(top_track + 2.0 + port_pitch * i)
            hw_port = 0.70 if port in fast else 0.25
            hw_port4 = 0.55 if port in fast else hw_m4
            hw_port5 = 0.70 if port in fast else 0.22
            self.box_m2(c, px - hw_port, strap - hw_port, px + hw_port, fr["pin_n"] + hw_port)
            self.place(c, vs24, px, strap)
            gx = join_x[port]
            box_m4(min(px, gx) - hw_port4, strap - hw_port4,
                   max(px, gx) + hw_port4, strap + hw_port4)
            self.place(c, vs45, gx, strap)
            box_m5(gx - hw_port5, min(min(ys), strap) - hw_port5,
                   gx + hw_port5, max(max(ys), strap) + hw_port5)

        if "vss" in ports and strap_vss_ys:
            # Pin strap height of vss sits above the vdd vertical.
            sy_pin = L.q(top_track + 4.0 + port_pitch * len(ports) + 4.0 + 6.4)
            box_tm2(vss_west - 1.05, max(strap_vss_ys) - 1.05,
                    vss_west + 1.05, sy_pin + 1.05)
            box_tm2(vss_west - 1.05, sy_pin - 1.05,
                    sup_join["vss"] + 1.2, sy_pin + 1.05)

        if cell_name in ("rx_tia_aaf", "rx_tia_aaf_iq"):
            # The core supply pins sat about 140 ohm from the parent pins.
            # The row TopMetal2 straps did not reach those pins. vss rises
            # on TopMetal2 to the row strap. vdd cannot cross that rise, so
            # it leaves the pin on TopMetal1 and joins the top vdd strap.
            tm1 = self.ly.layer(126, 0)
            vs2tm1 = self.pcell("via_stack", {
                "b_layer": "Metal2", "t_layer": "TopMetal1",
                "vn_columns": 2, "vn_rows": 2,
                "vt1_columns": 2, "vt1_rows": 2,
            })
            vstt = self.pcell("via_stack", {
                "b_layer": "TopMetal1", "t_layer": "TopMetal2",
                "vn_columns": 2, "vn_rows": 2,
            })
            cores = {}
            for net, px, py, x0, y0, w, h, leaf, _pin in pin_pts:
                if leaf != "rx_tia_core":
                    continue
                slot = cores.setdefault((x0, y0), {"right": x0 + w, "top": y0 + h})
                if net == "vdd":
                    slot["vdd"] = (px, py)
                elif net == "vss":
                    slot["vss"] = (px, py)
            if not cores or any("vdd" not in slot or "vss" not in slot
                                for slot in cores.values()):
                raise RuntimeError(f"{cell_name} core supply pin missing")
            for slot in cores.values():
                core_vdd = slot["vdd"]
                core_vss = slot["vss"]
                # The widened vdd Metal3 bus sits on the core pin row. A via
                # stack on the pin lands on that bus, so the rise stays on
                # Metal2 until the channel above the Metal4 tracks.
                y_via = L.q(slot["top"] + 8.5)
                y_h = L.q(core_vdd[1] + 2.4)
                # The single TIA parent keeps the verified 12 um rise.
                # On the IQ parent the anti-alias filter starts 16 um
                # past the core, so the rise sits 8 um past the edge.
                rise = 12.0
                x_tm = L.q(slot["right"] + rise)
                self.box_m2(c, core_vss[0] - 0.6, core_vss[1],
                            core_vss[0] + 0.6, y_via + 0.6)
                self.place(c, vs2tm2, core_vss[0], y_via)
                box_tm2(core_vss[0] - 1.6, y_via - 1.0,
                        core_vss[0] + 1.6, y_via + 10.25)
                self.box_m2(c, core_vdd[0] - 0.6, core_vdd[1],
                            core_vdd[0] + 0.6, y_via + 0.6)
                self.place(c, vs2tm1, core_vdd[0], y_via)
                c.shapes(tm1).insert(pya.DBox(
                    core_vdd[0] - 1.6, y_h,
                    core_vdd[0] + 1.6, y_via + 1.0))
                # TopMetal1 width must be at least 1.64 um, and the strap
                # must stay 1.64 um off the vss via TopMetal1 pad.
                c.shapes(tm1).insert(pya.DBox(
                    core_vdd[0] - 1.6, y_h, x_tm + 2.0, y_h + 1.8))
                c.shapes(tm1).insert(pya.DBox(
                    x_tm - 2.0, y_h, x_tm + 2.0, strap_y["vdd"] + 1.0))
                self.place(c, vstt, x_tm, strap_y["vdd"])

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
        box = {
            "rx_tia_aaf_iq": (500.0, 540.0, 0.270),
            "rx_ctsd": (500.0, 300.0, 0.150),
            "rx_ctsd_ota": (340.0, 90.0, 0.030),
        }.get(cell_name)
        if box is not None:
            ly2 = pya.Layout()
            ly2.read(gds)
            bb = ly2.cell(cell_name).bbox().to_dtype(ly2.dbu)
            area_mm = bb.width() * bb.height() * 1e-6
            over_x = max(0.0, bb.width() - box[0])
            over_y = max(0.0, bb.height() - box[1])
            over_a = max(0.0, area_mm - box[2])
            print(
                f"fit-to-box {cell_name} {bb.width():.1f} x {bb.height():.1f} "
                f"um, {area_mm:.4f} mm2 against {box[0]:.0f} x {box[1]:.0f} "
                f"um, {box[2]:.3f} mm2; over width {over_x:.1f} um, "
                f"over height {over_y:.1f} um, over area {over_a:.4f} mm2",
                flush=True,
            )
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
