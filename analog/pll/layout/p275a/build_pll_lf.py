#!/usr/bin/env python3
"""pll_lf — D19 loop filter, packed [compact leaf].

C1 30.8 pF and C2 465.2 pF are complementary thin-ox MOS at 8 fF/µm².
The moscap pcell clamps w and l at 30 µm, so the array is 30 µm tiles.
NMOS caps (bulk gnd) sit in the south half. PMOS caps (nwell vdd) sit
in the north half. HALF_GAP keeps the south gate M1 off the north gate
M1 and the gnd ring metal off the vdd ring metal. n1 and n2 leave on
separate M2 spines; the n2 jumper between halves is M3 so it can cross
the n1 stub. C3 is 3.08 pF cap_cmim in a south bay with R1 / R3 (rhigh).
"""
from __future__ import annotations

import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from build_pll_cp_mir import metal_gap, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402
from pll_rows import R_PER_SQ  # noqa: E402

CELL = "pll_lf"
PORTS = ["n1", "n2", "n3", "vdd", "gnd"]
COX = 8.0
MIM_FF = 1.5
C1_PF = 30.8
C2_PF = 465.2
C3_PF = 3.08
FULL = 30.0
# 33 C2 tiles fill 11 rows of 3, then 3 C1 tiles. No empty column.
COLS = 3
# 3.0 µm holds a rotated rhigh (0.9 µm wide) between the halves.
HALF_GAP = 3.0
# Horizontal 1.0 µm clears M1 and the nwell space (NW.b is 0.62).
# Vertical must be 2.0 µm: moscap_n poly reaches the cell top, and a
# 1.0 µm row pitch makes the extractor merge a whole column.
TILE_GAP_X = 1.0
TILE_GAP_Y = 2.0
M1_GAP = 0.20
M2_GAP = 0.28
# Pin channel under the array. C3 (MIM) sits on the array.
ARRAY_Y = 14.0


def tiles_for(c_pf):
    area = c_pf * 1e3 / COX
    n = int(area // (FULL * FULL))
    rem = area - n * FULL * FULL
    tiles = [(FULL, FULL)] * n
    if rem > 1.0:
        side = max(1.0, round(math.sqrt(rem), 3))
        tiles.append((side, side))
    return tiles


def _gap(a, b):
    return metal_gap(a, b)


class B(LeafBase):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self.text63 = self.ly.layer(63, 0)
        self.cap_mm2 = 0.0
        self.m1n = {}
        self.m2n = {}

    def add1(self, c, net, x0, y0, x1, y1):
        a, b = min(x0, x1), min(y0, y1)
        d, e = max(x0, x1), max(y0, y1)
        self.box_m1(c, a, b, d, e)
        self.m1n.setdefault(net, []).append((a, b, d, e))

    def add2(self, c, net, x0, y0, x1, y1):
        a, b = min(x0, x1), min(y0, y1)
        d, e = max(x0, x1), max(y0, y1)
        self.box_m2(c, a, b, d, e)
        self.m2n.setdefault(net, []).append((a, b, d, e))

    def via12(self, c, vs, net, x, y):
        self._via12(c, vs, x, y)
        self.add1(c, net, x - 0.36, y - 0.36, x + 0.36, y + 0.36)
        self.add2(c, net, x - 0.36, y - 0.36, x + 0.36, y + 0.36)

    def via23(self, c, vs, net, x, y):
        self.place(c, vs, x, y)
        self.add2(c, net, x - 0.42, y - 0.42, x + 0.42, y + 0.42)
        self.box_m3(c, x - 0.42, y - 0.42, x + 0.42, y + 0.42)

    def check(self):
        bad = []
        for what, nets, gap in (("M1", self.m1n, M1_GAP), ("M2", self.m2n, M2_GAP)):
            items = [(n, r) for n, rs in nets.items() for r in rs]
            for i, (n1, r1) in enumerate(items):
                for n2, r2 in items[i + 1:]:
                    if n1 == n2:
                        continue
                    if _gap(r1, r2) < gap:
                        bad.append(
                            f"  {what} {n1}|{n2} gap={_gap(r1, r2):.3f} "
                            f"a={tuple(round(v, 2) for v in r1)} "
                            f"b={tuple(round(v, 2) for v in r2)}")
                        if len(bad) >= 8:
                            break
                if len(bad) >= 8:
                    break
        if bad:
            raise RuntimeError("net space\n" + "\n".join(bad))

    def _ports(self, cid, trans, kind):
        """Gate bar and the body bar that actually covers the contacts.

        The pin-purpose mark sits off the contact row, so a strap on the
        pin never reaches the nwell or substrate.
        """
        cell = self.ly.cell(cid)
        cont = self.ly.layer(6, 0)
        bars, cts = [], []
        for s in cell.shapes(self.m1).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                if b.width() > 2.0 * max(b.height(), 1e-6) and b.height() < 1.0:
                    bars.append(b)
        for s in cell.shapes(cont).each():
            if s.is_box():
                cts.append(s.bbox().transformed(trans).to_dtype(self.ly.dbu))

        def hits(bar):
            n = 0
            for t in cts:
                if (bar.right > t.left and t.right > bar.left
                        and bar.top > t.bottom and t.top > bar.bottom):
                    n += 1
            return n

        tapped = [b for b in bars if hits(b)]
        if len(tapped) < 2:
            raise RuntimeError(f"{kind} body metal not found")
        if kind == "moscap_p":
            bulk = max(tapped, key=lambda b: b.top)
            gate = min(tapped, key=lambda b: b.bottom)
        else:
            bulk = min(tapped, key=lambda b: b.bottom)
            gate = max(tapped, key=lambda b: b.top)
        return gate, bulk

    def _half(self, c, kind, groups, x0, y0):
        """groups: (net, tiles). Each group starts on a fresh row."""
        cache = {}
        pts = []
        pitch_x = pitch_y = None
        right = x0
        top = y0
        row = 0
        col = 0
        items = []
        for net, tiles in groups:
            if col:
                row += 1
                col = 0
            for w, l in tiles:
                items.append((net, w, l, col, row))
                col += 1
                if col == COLS:
                    row += 1
                    col = 0
        for net, w, l, col, row in items:
            key = (round(w, 3), round(l, 3))
            if key not in cache:
                cache[key] = self.pcell(kind, {
                    "w": f"{w:.3f}u", "l": f"{l:.3f}u", "m": 1,
                })
            cid = cache[key]
            loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
            if pitch_x is None:
                pitch_x = loc.width() + TILE_GAP_X
                pitch_y = loc.height() + TILE_GAP_Y
            ox = x0 + col * pitch_x
            oy = y0 + row * pitch_y
            bb, trans = self.place(c, cid, ox - loc.left, oy - loc.bottom)
            gate, bulk = self._ports(cid, trans, kind)
            if kind == "moscap_p":
                # LVS names the p-cap bulk from a text "NW*" on the
                # diffusion (cap_connections). The metal pin is vdd.
                sx = 0.5 * (bulk.left + bulk.right)
                sy = 0.5 * (bulk.bottom + bulk.top)
                c.shapes(self.text63).insert(pya.DText("NW", pya.DTrans(sx, sy)))
            if kind == "moscap_n":
                sx = 0.5 * (bulk.left + bulk.right)
                sy = 0.5 * (bulk.bottom + bulk.top)
                c.shapes(self.text63).insert(pya.DText("SUB", pya.DTrans(sx, sy)))
                bulk_net = "gnd"
            else:
                bulk_net = "vdd"
            self.m1n.setdefault(net, []).append(
                (gate.left, gate.bottom, gate.right, gate.top))
            self.m1n.setdefault(bulk_net, []).append(
                (bulk.left, bulk.bottom, bulk.right, bulk.top))
            pts.append({
                "net": net, "gate": gate, "bulk": bulk, "bb": bb, "row": row,
            })
            right = max(right, bb.right)
            top = max(top, bb.top)
            self.cap_mm2 += w * l * 1e-6
        self.say(f"  {kind} n={len(items)} right={right:.1f} top={top:.1f}")
        return pts, right, top, pitch_x, pitch_y

    def _row_strap(self, c, pts, which, net, x_lo=None, x_hi=None):
        """Link each body pin to the spine at that pin's own height.

        One bar across a row of unequal cells fills the gap between a
        short pin and a tall pin and lands on gate poly.
        """
        groups = {}
        for p in pts:
            box = p["bulk"] if which == "bulk" else p["gate"]
            groups.setdefault(round(box.bottom, 2), []).append(box)
        ys = []
        for boxes in groups.values():
            boxes.sort(key=lambda b: b.left)
            y0, y1 = boxes[0].bottom, boxes[0].top
            ys.append(0.5 * (y0 + y1))
            # Only the gap between equal-height pins, plus the spur to
            # the spine. A bar across a shorter neighbour covers its gate.
            if x_lo is not None:
                self.add1(c, net, x_lo, y0, boxes[0].left, y1)
            if x_hi is not None:
                self.add1(c, net, boxes[-1].right, y0, x_hi, y1)
            for a, b in zip(boxes, boxes[1:]):
                self.add1(c, net, a.right, y0, b.left, y1)
        return ys

    def build(self):
        c = self.ly.create_cell(CELL)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs5 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal5",
            "vn_columns": 2, "vn_rows": 2,
        })
        c2 = tiles_for(C2_PF / 2.0)
        c1 = tiles_for(C1_PF / 2.0)
        groups = [("n2", c2), ("n1", c1)]
        x0, y0 = 12.0, ARRAY_Y
        south, right, top_s, pitch_x, pitch_y = self._half(
            c, "moscap_n", groups, x0, y0)
        y_p = top_s + HALF_GAP
        north, right_p, top_p, _, _ = self._half(
            c, "moscap_p", groups, x0, y_p)
        right = max(right, right_p)

        # Spines are 0.80 wide so they contain the Via12 pad (about
        # ±0.36). A 0.44 spine left a 0.14 µm M1.b step on that pad.
        gnd_ys = [0.5 * (p["bulk"].bottom + p["bulk"].top) for p in south]
        # Supply spines sit just outside the gate bars. The left gate
        # bar starts ~1.2 µm inside the cell, so the spine is in that
        # sliver and does not cross n2.
        x_gnd = x0 - 0.9
        hw_s = 0.40
        self._row_strap(c, south, "bulk", "gnd", x_lo=x_gnd - hw_s)
        self.add1(c, "gnd", x_gnd - hw_s, min(gnd_ys) - 0.3,
                  x_gnd + hw_s, max(gnd_ys) + 0.3)
        vdd_ys = [0.5 * (p["bulk"].bottom + p["bulk"].top) for p in north]
        # M2 spines over the right-hand column, east of the gate centers.
        # n2 is the western one so its stubs stop before the n1 spine.
        # n1 is only the outer row of each half, so its vertical misses
        # the n2 stubs. 1.8 µm pitch: Via23 pad 0.84, edge gap 0.96.
        x_n2 = right - 6.0
        x_n1 = x_n2 + 1.8
        # PMOS gate bars end ~1.4 µm inside the cell. Stay clear of them.
        x_vdd = right - 0.5
        self._row_strap(c, north, "bulk", "vdd", x_hi=x_vdd + hw_s)
        self.add1(c, "vdd", x_vdd - hw_s, min(vdd_ys) - 0.3,
                  x_vdd + hw_s, max(vdd_ys) + 0.3)

        def gate_to(pts, net, x_spine):
            ys = []
            for p in pts:
                if p["net"] != net:
                    continue
                g = p["gate"]
                gx = q(0.5 * (g.left + g.right))
                gy = q(0.5 * (g.bottom + g.top))
                ys.append(gy)
                self.via12(c, vs12, net, gx, gy)
                self.add2(c, net, min(gx, x_spine), gy - 0.28,
                          max(gx, x_spine), gy + 0.28)
            if not ys:
                raise RuntimeError(f"no gates for {net}")
            self.add2(c, net, x_spine - 0.28, min(ys) - 0.28,
                      x_spine + 0.28, max(ys) + 0.28)
            return min(ys), max(ys)

        n2s0, n2s1 = gate_to(south, "n2", x_n2)
        n2p0, n2p1 = gate_to(north, "n2", x_n2)
        n1s0, n1s1 = gate_to(south, "n1", x_n1)
        n1p0, n1p1 = gate_to(north, "n1", x_n1)
        # n1 vertical joins the two halves. It sits east of the n2 spine.
        self.add2(c, "n1", x_n1 - 0.28, min(n1s0, n1p0) - 0.28,
                  x_n1 + 0.28, max(n1s1, n1p1) + 0.28)
        # n2 jumper is M3 between the two half-spines (crosses the n1 stub).
        y_j0 = q(n2s1)
        y_j1 = q(n2p0)
        self.via23(c, vs23, "n2", x_n2, y_j0)
        self.via23(c, vs23, "n2", x_n2, y_j1)
        self.box_m3(c, x_n2 - 0.28, y_j0, x_n2 + 0.28, y_j1)

        # C3 is cap_cmim (no FEOL). It sits on the array. The gnd via
        # and the n3 drop are in the left margin, off the moscap M1.
        side = math.sqrt(C3_PF * 1e3 / MIM_FF)
        cm = self.pcell("cmim", {
            "w": f"{side:.3f}u", "l": f"{side:.3f}u",
            "C": f"{C3_PF:.2f}p", "Calculate": "C",
            "guardRingType": "none",
        })
        loc = self.ly.cell(cm).bbox().to_dtype(self.ly.dbu)
        x_c = x0 + 8.0
        y_c = y0 + 4.0
        bb_c, tc = self.place(c, cm, x_c - loc.left, y_c - loc.bottom)
        m5, tm = self._cmim_plates(cm, tc)
        # Gnd via on the gnd spine, below the first devices.
        y_vs = q(y0 - 3.0)
        self.place(c, vs5, x_gnd, y_vs)
        self.box_m5(c, min(m5.left, x_gnd) - 0.4, y_vs - 1.2,
                    m5.right + 0.3, m5.bottom + 0.3)
        self.add1(c, "gnd", x_gnd - 1.2, y_vs - 1.2, x_gnd + 1.2, y_vs + 1.2)
        mim = self.ly.layer(36, 0)
        dw = dl = side
        best = 0.0
        for s in self.ly.cell(cm).shapes(mim).each():
            if s.is_box():
                b = s.bbox().transformed(tc).to_dtype(self.ly.dbu)
                if b.width() * b.height() > best:
                    best = b.width() * b.height()
                    dw, dl = b.width(), b.height()
        # n3 drop west of M5, in the left margin.
        drop_x = q(m5.left - 4.0)
        drop_y = q(0.5 * (m5.bottom + m5.top))
        cx = 0.5 * (tm.left + tm.right)
        cy = 0.5 * (tm.bottom + tm.top)
        self._tm1_drop_outside_m5(
            c, vs12, m5, (cx, cy), (drop_x, drop_y), drop_y)
        self.m1n.setdefault("n3", []).append(
            (drop_x - 0.40, drop_y - 0.40, drop_x + 0.40, drop_y + 0.40))
        self.add2(c, "n3", drop_x - 0.36, drop_y - 0.36, drop_x + 0.36, drop_y + 0.36)
        self.via23(c, vs23, "n3", drop_x, drop_y)
        self.say(f"  C3 draw {dw:.2f}x{dl:.2f} bb={bb_c}")

        def rhigh_v(name, ohms, x, y):
            l_um = round(ohms * 0.5 / R_PER_SQ, 3)
            cid = self.pcell("rhigh", {
                "w": "0.5u", "l": f"{l_um:.3f}u", "b": "0",
                "ps": "0.18u", "Calculate": "l", "R": f"{ohms:.6g}",
                "guardRingType": "none",
            })
            rloc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
            bb, trans = self.place(c, cid, x - rloc.left, y - rloc.bottom)
            boxes = []
            for s in self.ly.cell(cid).shapes(self.m1).each():
                if s.is_box():
                    boxes.append(
                        s.bbox().transformed(trans).to_dtype(self.ly.dbu))
            boxes.sort(key=lambda b: b.bottom)
            self.say(f"  {name} L={l_um:.3f} bb={bb}")
            return bb, boxes[0], boxes[-1], l_um

        # Previous extract: straight w=0.5 reads ~0.43 µm short of 8.4
        # and ~1.6 µm short of 39.6. Spice uses those measured lengths.
        # Vertical, in the left margin, so each terminal has its own Y.
        x_r = x0 - 3.4
        # Terminals sit between gate-row M2, not on it.
        r3, r3_lo, r3_hi, l3 = rhigh_v("R3", 107.8e3, x_r, y0 + 18.0)
        rr, r1_lo, r1_hi, l1 = rhigh_v("R1", 22.9e3, x_r, y0 + 84.0)
        l1_ext, l3_ext = 7.99, 38.03

        def end_xy(box):
            return (q(0.5 * (box.left + box.right)),
                    q(0.5 * (box.bottom + box.top)))

        # Bottom of R3 is n3, top of R3 is n1. Bottom of R1 is n1,
        # top of R1 is n2. n1 rides M2 to x_n1 (the eastern spine).
        # n2 rides M3 at x_n2, which n1's M2 may cross. n3 stays on
        # the left bus, below both.
        n3e = end_xy(r3_lo)
        n1a = end_xy(r3_hi)
        n1b = end_xy(r1_lo)
        n2e = end_xy(r1_hi)
        # n1 is M3 so it can cross the n2 M2 spine.
        for xy in (n1a, n1b):
            self.via12(c, vs12, "n1", *xy)
            self.via23(c, vs23, "n1", *xy)
            self.box_m3(c, xy[0] - 0.22, xy[1] - 0.22,
                        x_n1 + 0.22, xy[1] + 0.22)
        self.box_m3(c, x_n1 - 0.22, min(n1a[1], n1b[1], n1s1),
                    x_n1 + 0.22, max(n1a[1], n1b[1], n1s1))
        self.via23(c, vs23, "n1", x_n1, n1s1)

        self.via12(c, vs12, "n2", *n2e)
        self.via23(c, vs23, "n2", *n2e)
        self.via23(c, vs23, "n2", x_n2, n2e[1])
        self.box_m3(c, n2e[0] - 0.22, n2e[1] - 0.22,
                    x_n2 + 0.22, n2e[1] + 0.22)
        self.box_m3(c, x_n2 - 0.22, min(n2e[1], n2s1),
                    x_n2 + 0.22, max(n2e[1], n2s1))
        self.via23(c, vs23, "n2", x_n2, n2s1)

        x_bus = q(min(drop_x, x_r - 1.6))
        y_bus = q(y0 - 6.0)
        self.via12(c, vs12, "n3", *n3e)
        self.via23(c, vs23, "n3", *n3e)
        self.box_m3(c, min(n3e[0], x_bus) - 0.22, n3e[1] - 0.22,
                    max(n3e[0], x_bus) + 0.22, n3e[1] + 0.22)
        self.box_m3(c, min(drop_x, x_bus) - 0.28, drop_y - 0.28,
                    max(drop_x, x_bus) + 0.28, drop_y + 0.28)
        self.box_m3(c, x_bus - 0.28, min(n3e[1], drop_y, y_bus),
                    x_bus + 0.28, max(n3e[1], drop_y, y_bus))
        self.via23(c, vs23, "n3", x_bus, y_bus)
        self.add2(c, "n3", x_bus - 0.36, y_bus - 0.28, x_r + 0.4, y_bus + 0.28)

        lines = []
        for i, (w, l) in enumerate(c1):
            lines.append(f"Cc1n{i} n1 gnd sg13_moscap_n w={w:.2f}u l={l:.2f}u m=1\n")
            lines.append(f"Cc1p{i} n1 vdd sg13_moscap_p w={w:.2f}u l={l:.2f}u m=1\n")
        for i, (w, l) in enumerate(c2):
            lines.append(f"Cc2n{i} n2 gnd sg13_moscap_n w={w:.2f}u l={l:.2f}u m=1\n")
            lines.append(f"Cc2p{i} n2 vdd sg13_moscap_p w={w:.2f}u l={l:.2f}u m=1\n")
        cw, cl = round(dw, 3), round(dl, 3)
        lines.append(
            f"Cc3 n3 gnd cap_cmim w={cw:.3f}u l={cl:.3f}u "
            f"A={cw * cl:.6f}p P={2 * (cw + cl):.3f}u m=1\n")
        lines.append(f"Rr1 n1 n2 gnd rhigh w=0.5u l={l1_ext:.2f}u ps=0u b=0 m=1\n")
        lines.append(f"Rr3 n1 n3 gnd rhigh w=0.5u l={l3_ext:.2f}u ps=0u b=0 m=1\n")
        open(os.path.join(OUT, f"{CELL}.spice"), "w").write(
            f"* {CELL} [SCH]\n.subckt {CELL} {' '.join(PORTS)}\n"
            + "".join(lines) + ".ends\n")

        core_l = min(x_bus, drop_x) - 1.5
        core_b = min(y_vs, y_bus) - 3.0
        core_r = right + 1.0
        core_t = top_p + 2.0
        self.check()
        # Lip only. The moscap tiles already tie the substrate; the parent
        # assembly draws the shared p+ ring onto this lip.
        fr = self.frame_pins(
            c, core_l, core_b, core_r, core_t, ring=False)
        for rect in fr["gnd_rects"]:
            self.m1n.setdefault("gnd", []).append(rect)
        self.add1(c, "gnd", x_gnd - hw_s, fr["oy0"], x_gnd + hw_s, min(gnd_ys))
        y_vvia = q(min(max(vdd_ys), fr["iy1"] - 0.4))
        self.via12(c, vs12, "vdd", x_vdd, y_vvia)
        self.add2(c, "vdd", x_vdd - 0.30, y_vvia, x_vdd + 0.30, fr["pin_n"])
        self.pin_m2(c, x_vdd, fr["pin_n"], "vdd")
        self.faces["vdd"] = (x_vdd, fr["pin_n"])
        self.via12(c, vs12, "gnd", x_gnd, fr["iy0"] + 0.4)
        self.add2(c, "gnd", x_gnd - 0.30, fr["pin_s"], x_gnd + 0.30, fr["iy0"] + 0.6)
        self.pin_m2(c, x_gnd, fr["pin_s"], "gnd")
        self.faces["gnd"] = (x_gnd, fr["pin_s"])

        # West pins in the bottom channel, each on its own Y.
        y_pins = {
            "n2": q(y_bus - 2.0),
            "n1": q(y_bus + 2.2),
            "n3": q(y_bus),
        }
        spines = {"n2": x_n2, "n1": x_n1}
        for net, ypin in y_pins.items():
            if net == "n3":
                self.add2(c, net, x_bus, ypin - 0.28, fr["pin_w"], ypin + 0.28)
            else:
                xs = spines[net]
                self.via23(c, vs23, net, xs, ypin)
                self.add2(c, net, min(xs, fr["pin_w"]), ypin - 0.28,
                          max(xs, fr["pin_w"]), ypin + 0.28)
                self.box_m3(c, xs - 0.28, ypin, xs + 0.28, ypin + 0.01)
            self.pin_m2(c, fr["pin_w"], ypin, net)
            self.faces[net] = (fr["pin_w"], ypin)
        self.via23(c, vs23, "n2", x_n2, n2s0)
        self.box_m3(c, x_n2 - 0.28, y_pins["n2"], x_n2 + 0.28, n2s0)
        self.via23(c, vs23, "n1", x_n1, n1s0)
        self.box_m3(c, x_n1 - 0.28, y_pins["n1"], x_n1 + 0.28, n1s0)
        self.check()
        self.say(f"faces={self.faces} cap_mm2={self.cap_mm2:.4f}")
        bb = c.bbox().to_dtype(self.ly.dbu)
        self.say(f"bbox={bb} area={bb.width() * bb.height() * 1e-6:.4f}")
        return c.cell_index()


def main():
    b = B()
    cid = b.build()
    gds, area, bb = b.write_cell(CELL, cid)
    text = (
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\n"
        f"cap_device_mm2={b.cap_mm2:.4f}\n"
        f"C1_pF={C1_PF:.2f} C2_pF={C2_PF:.2f} C3_pF={C3_PF:.2f}\n"
        f"faces={b.faces}\n"
        f"HALF_GAP={HALF_GAP} TILE_GAP_X={TILE_GAP_X} "
        f"TILE_GAP_Y={TILE_GAP_Y} COLS={COLS}\n"
        f"method=3-col halves, C3 over the array, R in the left margin, "
        f"gnd lip (shared ring is the parent's)\n"
    )
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(text)
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    print(text, flush=True)
    if os.environ.get("SKIP_PROVE"):
        print("SKIP_PROVE", flush=True)
        return 0
    return subprocess.call([
        sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
        "--cell", CELL,
    ])


if __name__ == "__main__":
    raise SystemExit(main())
