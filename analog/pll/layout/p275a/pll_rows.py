#!/usr/bin/env python3
"""Row placer for compact PLL analog leaves [join rule].

NMOS sit in a west row, PMOS in an east row, so a riser never runs
through the other polarity. Signal nets meet on M3 above the devices.
Supplies are M1. Face pins are M2. One p+ ring (or a gnd lip when
ring=False). Parent assemblies do not use this cell's Via12.

Straight rhigh uses R = 1360 * L / w [PDK CbResCalc, b=0].
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_pll_cp_mir import Route, metal_gap, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402

R_PER_SQ = 1360.0  # Ohm, rhigh b=0 [PDK]
M2_HW = 0.28
M3_HW = 0.32
GAP_X = 8.0
ROW_GAP = 6.0
TRACK = 2.0
X_EDGE = 6.0
SPACE = 0.30


def rhigh_l(ohms, w_um, bends=0):
    """Segment length for a target resistance. b=0 is closed form."""
    if bends:
        raise RuntimeError("folded rhigh is solved in the container")
    return round(float(ohms) * float(w_um) / R_PER_SQ, 3)


class Rows(LeafBase):
    def __init__(self):
        super().__init__()
        self.m1r = Route()
        self.rt2 = Route()
        self.rt3 = Route()
        self.faces = {}
        self.tracks = {}
        self.dev = {}
        self.extras = []

    def add_m1(self, net, x0, y0, x1, y1):
        self.m1r.add(net, x0, y0, x1, y1)
        self.box_m1(self._c, x0, y0, x1, y1)

    def m1_h(self, net, x0, x1, y, hw=0.22):
        self.add_m1(net, min(x0, x1), y - hw, max(x0, x1), y + hw)

    def m1_v(self, net, x, y0, y1, hw=0.18):
        self.add_m1(net, x - hw, min(y0, y1), x + hw, max(y0, y1))

    def _m1_block(self, net, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self.m1r.blocks.setdefault(net, []).append(r)

    def via23(self, net, x, y):
        x, y = q(x), q(y)
        e = 0.42
        self.box_m2(self._c, x - e, y - e, x + e, y + e)
        self.box_m3(self._c, x - e, y - e, x + e, y + e)
        self.place(self._c, self._vs23, x, y)
        self.rt2.via(net, x, y, e=e)
        self.rt3.add(net, x - e, y - e, x + e, y + e)
        self._bridges.append((net, x, y))

    def _space(self, route, what):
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
                if metal_gap(r1, r2) < SPACE:
                    bad.append(f"  {n1} vs {n2} gap={metal_gap(r1, r2):.3f}")
                    if len(bad) >= 8:
                        break
            if len(bad) >= 8:
                break
        if bad:
            raise RuntimeError(what + " spacing\n" + "\n".join(bad))

    def _clear(self, net, rects):
        items = []
        for n2, rs in self.rt2.nets.items():
            if n2 == net:
                continue
            items.extend(rs)
        for n2, rs in self.rt2.blocks.items():
            if n2 == net:
                continue
            items.extend(rs)
        for r in rects:
            for r2 in items:
                if metal_gap(r, r2) < SPACE:
                    return False
        return True

    def _prop_rects(self, x0, y0, x1, y1):
        hw = M2_HW
        e = 0.45
        rects = []
        if abs(x0 - x1) > 0.02:
            rects.append((q(min(x0, x1) - hw), q(y0 - hw),
                          q(max(x0, x1) + hw), q(y0 + hw)))
        rects.append((q(x1 - hw), q(min(y0, y1) - hw),
                      q(x1 + hw), q(max(y0, y1) + hw)))
        rects.append((q(x1 - e), q(y1 - e), q(x1 + e), q(y1 + e)))
        return rects

    def rise(self, net, x, y, x_pref=None):
        """M2 from a device via (x, y) up to this net's M3 track.

        The riser stays near x_pref. A long jog would cross every other
        riser, so the search is only a couple of microns.
        """
        if net not in self.tracks:
            raise RuntimeError(f"{net} has no track")
        y1 = self.tracks[net]
        # A tall resistor ends above the track band. The riser may run
        # down to the track as well as up from a device.
        if abs(y1 - y) < 1.0:
            raise RuntimeError(
                f"{net} track {y1:.2f} too close to via at {y:.2f}")
        pref = x if x_pref is None else x_pref
        cands = [pref, q(pref - 1.3), q(pref + 1.3), q(pref - 2.6),
                 q(pref + 2.6), x]
        rx = None
        for cand in cands:
            if self._clear(net, self._prop_rects(x, y, cand, y1)):
                rx = cand
                break
        if rx is None:
            raise RuntimeError(
                f"no riser {net} from ({x:.2f},{y:.2f}) pref {pref:.2f}")
        if abs(rx - x) > 0.02:
            self.rt2.h(net, x, rx, y, hw=M2_HW)
        self.rt2.v(net, rx, min(y, y1), max(y, y1), hw=M2_HW)
        self.via23(net, rx, y1)
        self._m3x.setdefault(net, []).append(rx)
        return rx

    def _rise_term(self, h, which):
        """Upper S/D rises on its via X. The lower one steps 2.4 µm off
        the column so the two 0.56 µm risers clear the 0.51 µm S/D pitch.
        """
        if which == "D":
            net, x, y, other = h["nd"], h["dx"], h["dy"], h["sy"]
        elif which == "S":
            net, x, y, other = h["ns"], h["sx"], h["sy"], h["dy"]
        else:
            net, x, y, other = h["ngate"], h["gx"], h["gy"], h["dy"]
        if net in ("vdd", "gnd"):
            return
        if which != "G" and y < other - 0.3:
            # PMOS drain is the lower terminal; step west, away from the
            # east gate. NMOS source is lower; step east, away from the
            # west gate.
            step = -2.4 if h["kind"] == "pmos" else 2.4
            self.rise(net, x, y, x_pref=q(x + step))
        else:
            self.rise(net, x, y, x_pref=x)

    def _place_mos(self, kind, name, w, l, ng, x, y, nd, ngate, ns):
        cid = self.pcell(kind, {
            "w": f"{w:g}u", "l": f"{l:g}u", "ng": int(ng), "m": 1,
            "guardRingType": "none",
        })
        loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        _bb, trans = self.place(self._c, cid, x - loc.left, y - loc.bottom)
        if kind == "nmos":
            h = self._nmos_hooks(self._c, self._vs12, cid, trans)
            side = "west"
        else:
            h = self._pmos_hooks(self._c, self._vs12, cid, trans)
            side = "east"
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        uniq = {}
        for g in h["gates"]:
            uniq[round(0.5 * (g.left + g.right), 3)] = g
        gates = [uniq[k] for k in sorted(uniq)]
        if len(gates) < 1:
            raise RuntimeError(f"{name} has no gate poly")
        gx, gy = self._gate_off_activ(
            self._c, gates, h["at"], h["al"], h["ar"], side)
        gx, gy = q(gx), q(gy)
        self._via12(self._c, self._vs12, gx, gy)
        h.update({
            "name": name, "kind": kind, "w": w, "l": l, "ng": int(ng),
            "nd": nd, "ngate": ngate, "ns": ns,
            "gx": gx, "gy": gy, "bb": _bb, "cid": cid, "trans": trans,
        })
        self._record_m1(h)
        if int(ng) > 1:
            # Hook stubs on multi-finger PMOS leave a 0.09 µm M1 step
            # (M1.b notch). One rectangle over each stub swallows it.
            self.box_m1(
                self._c, h["al"] - 0.30, h["dy"] - 0.70,
                h["ar"] + 0.30, h["dy"] + 0.50)
            self.box_m1(
                self._c, h["al"] - 0.30, h["sy"] - 0.50,
                h["ar"] + 0.30, h["sy"] + 0.70)
        sup_g = ngate in ("vdd", "gnd")
        (self.m1r.add if sup_g else self._m1_block)(
            ngate, gx - 0.34, gy - 0.34, gx + 0.34, gy + 0.34)
        self.rt2.via(ngate, gx, gy, connect=not sup_g)
        self.rt2.via(nd, h["dx"], h["dy"], connect=nd not in ("vdd", "gnd"))
        self.rt2.via(ns, h["sx"], h["sy"], connect=ns not in ("vdd", "gnd"))
        self.dev[name] = h
        self.say(
            f"  {name:8} {kind:4} ng={ng:<3} D={nd:8} G={ngate:8} S={ns:8} "
            f"dx={h['dx']:.2f} sx={h['sx']:.2f} gx={gx:.2f}")
        return h

    def _record_m1(self, h):
        # Columns are spacing blocks. Supply connectivity is the rail
        # drawn in _rails / _finish, which overlaps the hook via.
        cols = self.m1_cols(h["cid"], h["trans"])
        dr, sr = self._route_mos_sd(self._c, cols, True)
        for col in dr:
            self._m1_block(h["nd"], col.left, col.bottom, col.right, col.top)
        for col in sr:
            self._m1_block(h["ns"], col.left, col.bottom, col.right, col.top)
        e = 0.34
        self._m1_block(h["nd"], h["dx"] - e, h["dy"] - e, h["dx"] + e, h["dy"] + e)
        self._m1_block(h["ns"], h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)

    def _rails(self):
        nm = [h for h in self.dev.values() if h["kind"] == "nmos" and h["ns"] == "gnd"]
        pm = [h for h in self.dev.values() if h["kind"] == "pmos" and h["ns"] == "vdd"]
        if nm:
            y_gnd = q(min(h["sy"] for h in nm) - 2.6)
            x0 = min(h["sx"] for h in nm)
            x1 = max(h["sx"] for h in nm)
            self.m1_h("gnd", x0, x1, y_gnd, hw=0.22)
            for h in nm:
                self.m1_v("gnd", h["sx"], h["sy"], y_gnd, hw=0.16)
            self._y_gnd = y_gnd
            self._gnd_x = q(nm[0]["sx"])
        else:
            self._y_gnd = q(min(h["ab"] for h in self.dev.values()) - 4.0)
            self._gnd_x = q(min(h["sx"] for h in self.dev.values()))
            self.m1_h("gnd", self._gnd_x - 2, self._gnd_x + 2, self._y_gnd)
        if pm:
            y_vdd = q(max(h["sy"] for h in pm) + 2.6)
            xs = [h["sx"] for h in pm]
            self._y_vdd_dev = y_vdd
            self._vdd_xs = xs
        else:
            self._y_vdd_dev = None
            self._vdd_xs = []
        for h in self.dev.values():
            if h["ngate"] == "gnd":
                self.m1_v("gnd", h["gx"], h["gy"], self._y_gnd, hw=0.16)
            if h["ns"] == "gnd" and h["kind"] == "pmos":
                self.m1_v("gnd", h["sx"], h["sy"], self._y_gnd, hw=0.16)
        pm_all = [h for h in self.dev.values() if h["kind"] == "pmos"]
        if not pm_all:
            self._tap = None
            return
        x0 = min(h["al"] for h in pm_all) - 1.0
        x1 = max(h["ar"] for h in pm_all) + 1.0
        y0 = min(h["ab"] for h in pm_all) - 0.6
        y1 = max(h["at"] for h in pm_all) + 1.4
        if self._y_vdd_dev is not None:
            y1 = max(y1, self._y_vdd_dev + 0.8)
        # Tap sits east of the row. On the device it lands on a drain.
        tx = q(max(h["ar"] for h in pm_all) + 4.0)
        ty = q(0.5 * (min(h["ab"] for h in pm_all) + max(h["at"] for h in pm_all)))
        x1 = max(x1, tx + 1.4)
        self._c.shapes(self.nw).insert(pya.DBox(x0, y0, x1, y1))
        self._nw_vin_tap(self._c, tx - 0.45, ty - 0.40, tx + 0.45, ty + 0.40)
        self.m1r.add("vdd", tx - 0.45, ty - 0.40, tx + 0.45, ty + 0.40)
        self._tap = (tx, ty)
        self.say(f"  rails gnd_y={self._y_gnd:.2f} tap={self._tap}")

    def _sig_nets(self, mos, resistors, ports, cmims=None):
        nets = []
        seen = set()

        def add(n):
            if n in ("vdd", "gnd") or n in seen:
                return
            seen.add(n)
            nets.append(n)

        for p in ports:
            add(p)
        for spec in mos:
            _nm, _k, d, g, s, _b, _w, _l, _ng = spec
            add(d)
            add(g)
            add(s)
        for spec in resistors:
            add(spec[1])
            add(spec[2])
        for spec in cmims or []:
            add(spec[1])
            add(spec[2])
        return nets

    def _tie_ends(self, cid, trans, neta, netb):
        boxes = []
        for s in self.ly.cell(cid).shapes(self.m1).each():
            if s.is_box():
                boxes.append(s.bbox().transformed(trans).to_dtype(self.ly.dbu))
        if len(boxes) < 2:
            raise RuntimeError("rhigh has fewer than 2 M1 ends")
        vert = (max(b.top for b in boxes) - min(b.bottom for b in boxes)
                > max(b.right for b in boxes) - min(b.left for b in boxes))
        boxes.sort(key=(lambda b: 0.5 * (b.bottom + b.top)) if vert
                   else (lambda b: 0.5 * (b.left + b.right)))
        # The two ends of a straight rhigh share an X. Step the risers
        # apart so the verticals do not stack.
        for i, (net, box) in enumerate(((neta, boxes[0]), (netb, boxes[-1]))):
            cx = q(0.5 * (box.left + box.right))
            cy = q(0.5 * (box.bottom + box.top))
            self._via12(self._c, self._vs12, cx, cy)
            if net in ("vdd", "gnd"):
                self.m1r.add(net, cx - 0.34, cy - 0.34, cx + 0.34, cy + 0.34)
                self.rt2.via(net, cx, cy, connect=False)
                if net == "gnd":
                    # Off the resistor axis: a vertical on cx runs through
                    # the other end.
                    side = q(cx + 3.0)
                    self.m1_h("gnd", cx, side, cy, hw=0.18)
                    self.m1_v("gnd", side, cy, self._y_gnd, hw=0.18)
                else:
                    self._vdd_extra.append((cx, cy))
            else:
                self._m1_block(net, cx - 0.40, cy - 0.40, cx + 0.40, cy + 0.40)
                self.rt2.via(net, cx, cy)
                pref = q(cx - 2.2) if i == 0 else q(cx + 2.2)
                self.rise(net, cx, cy, x_pref=pref)

    def _folded_l(self, ohms, w_um, bends):
        from sg13g2_pycell_lib.ihp.utility_functions import CbResCalc
        lo, hi = 1.0, 800.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            got = float(CbResCalc("R", 0, mid, w_um, int(bends), 0.18, "rhigh"))
            if got < ohms:
                lo = mid
            else:
                hi = mid
        return round(hi, 3)

    def _place_r(self, name, a, b, ohms, w_um, x, y, bends=0):
        bends = int(bends)
        l_um = self._folded_l(ohms, w_um, bends) if bends else rhigh_l(ohms, w_um)
        cid = self.pcell("rhigh", {
            "w": f"{w_um:g}u", "l": f"{l_um:g}u", "b": str(bends),
            "ps": "0.18u", "Calculate": "l", "R": f"{ohms:.6g}",
            "guardRingType": "none",
        })
        loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        bb, trans = self.place(self._c, cid, x - loc.left, y - loc.bottom)
        self._tie_ends(cid, trans, a, b)
        self.extras.append(bb)
        # Extractor reports l = CbResCalc L + 0.08 µm and ps=0 on a
        # straight device (hold 5.00 → 5.08). LVS spice follows that.
        if bends:
            spice = (f"R{name} {a} {b} gnd rhigh w={w_um:g}u l={l_um:.3f}u "
                     f"ps=0.18u b={bends} m=1\n")
        elif w_um >= 2.0:
            # Wide straight device: extract is CbResCalc + 0.08 µm (hold).
            l_ext = round(l_um + 0.08, 3)
            spice = (f"R{name} {a} {b} gnd rhigh w={w_um:g}u l={l_ext:.3f}u "
                     f"ps=0u b=0 m=1\n")
        else:
            spice = (f"R{name} {a} {b} gnd rhigh w={w_um:g}u l={l_um:.3f}u "
                     f"ps=0u b=0 m=1\n")
        self.say(f"  R{name} {a}-{b} {ohms:.4g} Ohm l={l_um:.3f}u")
        return bb.right + GAP_X, spice

    def _place_cmim(self, name, top, bot, c_ff, x, y):
        """Small cmim. Bottom plate to gnd (or a signal); top plate to top."""
        import math
        side = math.sqrt(float(c_ff) / 1.5)
        cid = self.pcell("cmim", {
            "w": f"{side:.3f}u", "l": f"{side:.3f}u",
            "C": f"{c_ff:.3f}f" if c_ff < 1000 else f"{c_ff / 1000.0:.3f}p",
            "Calculate": "w&l", "guardRingType": "none",
        })
        loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        bb, trans = self.place(self._c, cid, x - loc.left, y - loc.bottom)
        m5, tm = self._cmim_plates(cid, trans)
        if not hasattr(self, "_vs5"):
            self._vs5 = self.pcell("via_stack", {
                "b_layer": "Metal1", "t_layer": "Metal5",
                "vn_columns": 1, "vn_rows": 1,
            })
        mx = q(0.5 * (m5.left + m5.right))
        y_vs = q(m5.bottom - 1.6)
        self.place(self._c, self._vs5, mx, y_vs)
        self.box_m5(self._c, m5.left - 0.2, y_vs - 1.0, m5.right + 0.2, m5.bottom + 0.2)
        self.box_m1(self._c, mx - 0.8, y_vs - 0.8, mx + 0.8, y_vs + 0.4)
        if bot == "gnd":
            self.m1_v("gnd", mx, y_vs, self._y_gnd, hw=0.22)
        else:
            self._m1_block(bot, mx - 0.5, y_vs - 0.5, mx + 0.5, y_vs + 0.5)
            self.rt2.via(bot, mx, y_vs)
            self.rise(bot, mx, y_vs, x_pref=mx)
        drop_x = q(m5.right + 4.0)
        drop_y = q(max(m5.bottom + 2.0, min(self.tracks.get(top, m5.top), m5.top - 2.0)))
        cx = 0.5 * (tm.left + tm.right)
        cy = 0.5 * (tm.bottom + tm.top)
        self._tm1_drop_outside_m5(
            self._c, self._vs12, m5, (cx, cy), (drop_x, drop_y), drop_y)
        self.rt2.via(top, drop_x, drop_y, e=0.40)
        self.rise(top, drop_x, drop_y, x_pref=drop_x)
        self.extras.append(bb)
        mim = self.ly.layer(36, 0)
        dw = dl = side
        best = 0.0
        for s in self.ly.cell(cid).shapes(mim).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                if b.width() * b.height() > best:
                    best = b.width() * b.height()
                    dw, dl = b.width(), b.height()
        spice = (f"C{name} {top} {bot} cap_cmim w={dw:.2f}u l={dl:.2f}u m=1\n")
        self.say(f"  C{name} {top}-{bot} {c_ff:.3f} fF draw={dw:.2f}")
        return max(bb.right, drop_x) + GAP_X, spice

    def build(self, cell_name, mos, ports, resistors=None, ring=True, cmims=None):
        """mos: (name, kind, d, g, s, b, w, l, ng).

        resistors: (name, a, b, ohms, w) or with bends as a 6th field.
        cmims: (name, top, bot, c_ff).
        """
        resistors = list(resistors or [])
        cmims = list(cmims or [])
        self.ring = ring
        self.cell_name = cell_name
        self.ports = list(ports)
        c = self.ly.create_cell(cell_name)
        self._c = c
        self._bridges = []
        self._m3x = {}
        self._vdd_extra = []
        self._vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        x_n = 20.0
        y_n = 24.0
        right_n = x_n
        for spec in mos:
            name, kind, d, g, s, _b, w, l, ng = spec
            if kind != "nmos":
                continue
            h = self._place_mos(kind, name, w, l, ng, x_n, y_n, d, g, s)
            x_n = h["bb"].right + GAP_X
            right_n = h["bb"].right
        x_p = right_n + 14.0
        y_p = y_n
        if not any(spec[1] == "nmos" for spec in mos):
            x_p = 20.0
        for spec in mos:
            name, kind, d, g, s, _b, w, l, ng = spec
            if kind != "pmos":
                continue
            h = self._place_mos(kind, name, w, l, ng, x_p, y_p, d, g, s)
            x_p = h["bb"].right + GAP_X
        self._rails()
        sigs = self._sig_nets(mos, resistors, ports, cmims)
        top = max(h["gy"] for h in self.dev.values())
        top = max(top, max(h["dy"] for h in self.dev.values()))
        top = max(top, max(h["sy"] for h in self.dev.values()))
        y0 = q(top + 4.0)
        for i, net in enumerate(sigs):
            self.tracks[net] = q(y0 + i * TRACK)
        self._y_tracks_top = self.tracks[sigs[-1]] if sigs else y0
        self.say(f"  tracks {len(sigs)} from {y0:.2f}")
        for h in self.dev.values():
            self._rise_term(h, "D")
            self._rise_term(h, "S")
            if h["ngate"] == h["nd"] and h["ngate"] not in ("vdd", "gnd"):
                # Diode: strap the gate via onto the drain via. The drain
                # riser already reaches the track.
                self.rt2.h(h["nd"], h["gx"], h["dx"], h["gy"], hw=0.22)
                self.rt2.v(h["nd"], h["dx"], min(h["gy"], h["dy"]),
                           max(h["gy"], h["dy"]), hw=0.20)
            else:
                self._rise_term(h, "G")
        spice_r = []
        rx = max(h["bb"].right for h in self.dev.values()) + 12.0
        ry = y_n
        for spec in resistors:
            name, a, b, ohms, w_um = spec[:5]
            bends = spec[5] if len(spec) > 5 else 0
            rx, line = self._place_r(name, a, b, ohms, w_um, rx, ry, bends)
            spice_r.append(line)
        spice_c = []
        for spec in cmims:
            name, top, bot, c_ff = spec
            rx, line = self._place_cmim(name, top, bot, c_ff, rx, ry)
            spice_c.append(line)
        for net in sigs:
            xs = list(self._m3x.get(net, []))
            if net in ports:
                xs.append(X_EDGE)
                self.via23(net, X_EDGE, self.tracks[net])
            if len(xs) < 2:
                if net in ports:
                    raise RuntimeError(f"{net} never reached a device")
                if len(xs) == 0:
                    raise RuntimeError(f"{net} has no connection")
                continue
            self.rt3.h(net, min(xs), max(xs), self.tracks[net], hw=M3_HW)
        self._finish(sigs)
        self.m1r.check()
        self._space(self.rt2, "M2")
        self._space(self.rt3, "M3")
        self.rt2.paint(self, c)
        for rects in self.rt3.nets.values():
            for x0, y0, x1, y1 in rects:
                self.box_m3(c, x0, y0, x1, y1)
        self.spice_lines = self._spice_mos(mos) + spice_r + spice_c
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def _spice_mos(self, mos):
        lines = []
        for name, kind, d, g, s, b, w, l, ng in mos:
            model = "sg13_lv_nmos" if kind == "nmos" else "sg13_lv_pmos"
            lines.append(
                f"M{name} {d} {g} {s} {b} {model} "
                f"w={w:g}u l={l:g}u ng={int(ng)}\n")
        return lines

    def _supply_up(self, h, xk, yk, y_rail):
        """M1 from a supply drain up to the vdd rail.

        The other S/D terminal sits 0.51 µm away, so a strap on the
        contact X would touch it. Step away from that terminal first.
        An NMOS drain is the upper contact; the riser leaves upward
        and can stay on the contact.
        """
        x, y = h[xk], h[yk]
        other = h["sx"] if xk == "dx" else h["dx"]
        if h["kind"] == "nmos" and yk == "dy":
            step = 0.0
        else:
            step = -1.6 if other > x else 1.6
        x2 = q(x + step)
        if abs(step) > 0.05:
            self.m1_h("vdd", x, x2, y, hw=0.36)
        self.m1_v("vdd", x2, y, y_rail, hw=0.22)
        return x2

    def _supply_down(self, h, xk, yk):
        x, y = h[xk], h[yk]
        other = h["sx"] if xk == "dx" else h["dx"]
        if h["kind"] == "pmos" and yk == "dy":
            step = 0.0
        else:
            step = -1.6 if other > x else 1.6
        x2 = q(x + step)
        if abs(step) > 0.05:
            self.m1_h("gnd", x, x2, y, hw=0.36)
        self.m1_v("gnd", x2, y, self._y_gnd, hw=0.22)

    def _extend_gnd_rail(self):
        """The NMOS rail does not reach PMOS gates tied to gnd or a
        resistor body strap further east. Extend it so those verticals join.
        """
        xs = [self._gnd_x]
        for h in self.dev.values():
            if h["ns"] == "gnd":
                xs.append(h["sx"])
            if h["ngate"] == "gnd":
                xs.append(h["gx"])
        for bb in self.extras:
            xs.append(bb.right + 4.0)
        self.m1_h("gnd", min(xs) - 1.0, max(xs) + 1.0, self._y_gnd, hw=0.22)

    def _finish(self, sigs):
        c = self._c
        self._extend_gnd_rail()
        xs = [h["gx"] for h in self.dev.values()]
        xs += [h["dx"] for h in self.dev.values()]
        xs += [h["sx"] for h in self.dev.values()]
        ys = [h["gy"] for h in self.dev.values()]
        ys += [h["dy"] for h in self.dev.values()]
        ys += [h["sy"] for h in self.dev.values()]
        core_l = q(min(X_EDGE - 2.0, min(xs) - 3.0))
        core_r = q(max(xs) + 4.0)
        core_b = q(min(self._y_gnd, min(ys)) - 2.0)
        core_t = q(self._y_tracks_top + 3.0)
        for bb in self.extras:
            core_l = min(core_l, q(bb.left - 2))
            core_r = max(core_r, q(bb.right + 2))
            core_b = min(core_b, q(bb.bottom - 2))
            core_t = max(core_t, q(bb.top + 2))
        if self._y_vdd_dev is not None:
            core_t = max(core_t, q(self._y_vdd_dev + 3.0))
        # vdd rail after the track band so it clears M3.
        y_rail = q(core_t - 1.2)
        if self._vdd_xs or self._tap or self._vdd_extra or any(
                h["nd"] == "vdd" or (h["ns"] == "vdd" and h["kind"] == "nmos")
                for h in self.dev.values()):
            vx = list(self._vdd_xs)
            if self._tap:
                tx, ty = self._tap
                self.m1_v("vdd", tx, ty, y_rail, hw=0.18)
                vx.append(tx)
            for h in self.dev.values():
                if h["kind"] == "pmos" and h["ns"] == "vdd":
                    self.m1_v("vdd", h["sx"], h["sy"], y_rail, hw=0.16)
                    vx.append(h["sx"])
                # A drain on vdd (transmission gate) is not the source rail.
                if h["nd"] == "vdd":
                    vx.append(self._supply_up(h, "dx", "dy", y_rail))
                if h["ns"] == "vdd" and h["kind"] == "nmos":
                    vx.append(self._supply_up(h, "sx", "sy", y_rail))
                if h["nd"] == "gnd":
                    self._supply_down(h, "dx", "dy")
            for x, y in self._vdd_extra:
                self.m1_v("vdd", x, y, y_rail, hw=0.16)
                vx.append(x)
            if vx:
                self.m1_h("vdd", min(vx), max(vx), y_rail, hw=0.22)
                self._vdd_pin_x = q(0.5 * (min(vx) + max(vx)))
            else:
                self._vdd_pin_x = q(0.5 * (core_l + core_r))
        else:
            self._vdd_pin_x = q(0.5 * (core_l + core_r))
        core_t = q(max(core_t, y_rail + 1.5))
        self._y_rail = y_rail
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=self.ring)
        for rect in fr["gnd_rects"]:
            self.m1r.add("gnd", *rect)
        pin_w, pin_n, pin_s = fr["pin_w"], fr["pin_n"], fr["pin_s"]
        self.m1_v("gnd", self._gnd_x, fr["oy0"] + 0.2, self._y_gnd + 0.3, hw=0.16)
        for net in sigs:
            if net not in self.ports:
                continue
            y = self.tracks[net]
            self.rt2.h(net, pin_w, X_EDGE, y, hw=M2_HW)
            self.pin_m2(c, pin_w, y, net)
            self.faces[net] = (pin_w, y)
        self._via12(c, self._vs12, self._vdd_pin_x, y_rail)
        self.m1r.add("vdd", self._vdd_pin_x - 0.34, y_rail - 0.34,
                     self._vdd_pin_x + 0.34, y_rail + 0.34)
        self.rt2.v("vdd", self._vdd_pin_x, y_rail, pin_n, hw=0.30)
        self.rt2.via("vdd", self._vdd_pin_x, y_rail)
        self.pin_m2(c, self._vdd_pin_x, pin_n, "vdd")
        self.faces["vdd"] = (self._vdd_pin_x, pin_n)
        gnd_via_y = q(fr["oy0"] - 0.75) if self.ring else pin_s
        self._via12(c, self._vs12, self._gnd_x, gnd_via_y)
        self.m1_v("gnd", self._gnd_x, pin_s, fr["iy0"] - 0.05, hw=0.22)
        self.m1r.add("gnd", self._gnd_x - 0.34, gnd_via_y - 0.34,
                     self._gnd_x + 0.34, gnd_via_y + 0.34)
        self.rt2.v("gnd", self._gnd_x, gnd_via_y, pin_s, hw=0.30)
        self.rt2.via("gnd", self._gnd_x, gnd_via_y)
        self.pin_m2(c, self._gnd_x, pin_s, "gnd")
        self.faces["gnd"] = (self._gnd_x, pin_s)
        self.say(f"faces={self.faces}")


def write_spice(cell, ports, lines):
    text = (f"* {cell} [SCH]\n.subckt {cell} {' '.join(ports)}\n"
            + "".join(lines) + ".ends\n")
    path = os.path.join(HERE, "out", f"{cell}.spice")
    open(path, "w").write(text)
    return path


def expect_ng(mos):
    return sorted(int(spec[8]) for spec in mos)
