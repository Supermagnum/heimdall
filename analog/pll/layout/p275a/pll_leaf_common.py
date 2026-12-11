#!/usr/bin/env python3
"""Shared leaf helpers for P2.7.5a pll_cp leaves [join rule].

Pins on M2 faces; Via12 inside clear of ring; closed p+ tap ring with gnd M1.
Imports Base from VR_LO builders (same PDK pcell / layer setup).
"""
from __future__ import annotations

import gzip
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

VR = os.path.abspath(os.path.join(HERE, "..", "..", "..", "vco", "layout", "p27_vr_lo"))
sys.path.insert(0, VR)
from build_vr_lo import B as VrBase  # noqa: E402
import pya  # noqa: E402


class LeafBase(VrBase):
    def __init__(self):
        super().__init__()
        self.faces = {}
        self.log = []

    def say(self, s=""):
        print(s, flush=True)
        self.log.append(s)

    def _ptap_ring_m1(self, cell, x0, y0, x1, y1, ring=1.0, gap=3.0):
        ox0, oy0 = x0 - gap - ring, y0 - gap - ring
        ox1, oy1 = x1 + gap + ring, y1 + gap + ring
        ix0, iy0 = x0 - gap, y0 - gap
        ix1, iy1 = x1 + gap, y1 + gap
        for a, b, c_, d in (
            (ox0, oy0, ox1, iy0), (ox0, iy1, ox1, oy1),
            (ox0, iy0, ix0, iy1), (ix1, iy0, ox1, iy1),
        ):
            cell.shapes(self.activ).insert(pya.DBox(a, b, c_, d))
            cell.shapes(self.psd).insert(
                pya.DBox(a - 0.05, b - 0.05, c_ + 0.05, d + 0.05))
            self.box_m1(cell, a, b, c_, d)
            if abs(c_ - a) >= abs(d - b):
                x, y = a + 0.2, 0.5 * (b + d) - 0.08
                while x < c_ - 0.3:
                    cell.shapes(self.cont).insert(
                        pya.DBox(x, y, x + 0.16, y + 0.16))
                    x += 1.0
            else:
                y, x = b + 0.2, 0.5 * (a + c_) - 0.08
                while y < d - 0.3:
                    cell.shapes(self.cont).insert(
                        pya.DBox(x, y, x + 0.16, y + 0.16))
                    y += 1.0
        return ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1

    def frame_pins(self, cell, core_l, core_b, core_r, core_t, ring=True,
                   gap=3.0, ring_w=1.0):
        """Closed p+ ring, or a gnd M1 lip when the ring is deferred.

        ring=True matches the historical leaf: p+ gap 3 µm, pins 2 µm
        outside the ring. ring=False draws only a 0.55 µm gnd M1 lip on
        the outer edge (no Activ). Pins sit on that lip so a parent p+
        bar overlapped 0.45 µm ties gnd without reaching the vdd rail.
        Returns the pin coordinates and the gnd M1 rectangles.
        """
        def qq(v):
            return round(float(v), 3)

        if ring:
            ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1 = self._ptap_ring_m1(
                cell, core_l, core_b, core_r, core_t, ring=ring_w, gap=gap)
            rects = (
                (ox0, oy0, ox1, iy0), (ox0, iy1, ox1, oy1),
                (ox0, iy0, ix0, iy1), (ix1, iy0, ox1, iy1),
            )
            out = {
                "ring": True,
                "ox0": ox0, "oy0": oy0, "ox1": ox1, "oy1": oy1,
                "ix0": ix0, "iy0": iy0, "ix1": ix1, "iy1": iy1,
                "pin_w": qq(ox0 - 2.0), "pin_e": qq(ox1 + 2.0),
                "pin_n": qq(oy1 + 2.0), "pin_s": qq(oy0 - 2.0),
                "gnd_rects": rects,
            }
            self.say(
                f"ring outer=({ox0:.2f},{oy0:.2f})-({ox1:.2f},{oy1:.2f})")
            return out
        # Lip only. Parent draws Activ+Cont. 1.2 µm keeps the lip off the
        # devices; 0.55 µm is thicker than the 0.45 µm parent overlap.
        lip = 0.55
        m = 1.2
        ol, ob = qq(core_l - m), qq(core_b - m)
        orr, ot = qq(core_r + m), qq(core_t + m)
        rects = (
            (ol, ob, orr, qq(ob + lip)),
            (ol, qq(ot - lip), orr, ot),
            (ol, ob, qq(ol + lip), ot),
            (qq(orr - lip), ob, orr, ot),
        )
        for a, b, c_, d in rects:
            self.box_m1(cell, a, b, c_, d)
        pin_in = 0.30
        out = {
            "ring": False,
            "ox0": ol, "oy0": ob, "ox1": orr, "oy1": ot,
            "ix0": qq(ol + lip), "iy0": qq(ob + lip),
            "ix1": qq(orr - lip), "iy1": qq(ot - lip),
            "pin_w": qq(ol + pin_in), "pin_e": qq(orr - pin_in),
            "pin_n": qq(ot - pin_in), "pin_s": qq(ob + pin_in),
            "gnd_rects": rects,
        }
        self.say(
            f"ring deferred lip={lip} "
            f"outer=({ol:.2f},{ob:.2f})-({orr:.2f},{ot:.2f})")
        return out

    def ptap_bar(self, cell, x0, y0, x1, y1):
        """One p+ / M1 substrate bar. Contacts along the bar. No Via12.

        Shared-ring parents draw these in the channel between leaves and
        as the outer frame. Overlap the bar onto a leaf gnd M1 lip to tie
        the substrate to gnd. CP leaves keep _ptap_ring_m1 (gap=3) as-is.
        """
        a, b = min(x0, x1), min(y0, y1)
        c_, d = max(x0, x1), max(y0, y1)
        if c_ - a < 0.15 or d - b < 0.15:
            raise RuntimeError(f"ptap bar too small ({a},{b})-({c_},{d})")
        cell.shapes(self.activ).insert(pya.DBox(a, b, c_, d))
        cell.shapes(self.psd).insert(
            pya.DBox(a - 0.05, b - 0.05, c_ + 0.05, d + 0.05))
        self.box_m1(cell, a, b, c_, d)
        if (c_ - a) >= (d - b):
            x, y = a + 0.20, 0.5 * (b + d) - 0.08
            if x >= c_ - 0.30:
                x = 0.5 * (a + c_) - 0.08
            while x < c_ - 0.20:
                cell.shapes(self.cont).insert(
                    pya.DBox(x, y, x + 0.16, y + 0.16))
                x += 1.0
        else:
            y, x = b + 0.20, 0.5 * (a + c_) - 0.08
            if y >= d - 0.30:
                y = 0.5 * (b + d) - 0.08
            while y < d - 0.20:
                cell.shapes(self.cont).insert(
                    pya.DBox(x, y, x + 0.16, y + 0.16))
                y += 1.0
        return a, b, c_, d

    def _gate_off_activ(self, c, gates, at, al, ar, side="west"):
        g0, g1 = gates[0], gates[-1]
        y0, y1 = at + 0.08, at + 0.55
        c.shapes(self.poly).insert(pya.DBox(g0.left, y0, g1.right, y1))
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            c.shapes(self.poly).insert(
                pya.DBox(gx - half, g.top - 0.05, gx + half, y1))
        if side == "west":
            x_g = al - 2.5
            c.shapes(self.poly).insert(
                pya.DBox(x_g - 0.20, y0, g0.left + 0.05, y1))
        else:
            x_g = ar + 2.5
            c.shapes(self.poly).insert(
                pya.DBox(g1.right - 0.05, y0, x_g + 0.20, y1))
        c.shapes(self.poly).insert(
            pya.DBox(x_g - 0.30, y0, x_g + 0.30, y0 + 0.55))
        y_ct = y0 + 0.20
        c.shapes(self.cont).insert(
            pya.DBox(x_g - 0.08, y_ct, x_g + 0.08, y_ct + 0.16))
        self.box_m1(c, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        return x_g, y0 + 0.40

    def _nmos_hooks(self, c, vs12, cid, t):
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sstub = ab - 1.20
        for col in sr:
            self.box_m1(c, col.left, y_sstub, col.right, col.bottom + 0.05)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = 0.5 * (sr[0].left + sr[-1].right)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        y_dstub = at + 1.20
        for col in dr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_dstub + 0.40)
        self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
        dx = 0.5 * (dr[0].left + dr[-1].right)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        return {
            "sx": sx, "sy": y_sstub + 0.20,
            "dx": dx, "dy": y_dstub + 0.20,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": self.poly_gates(cid, t),
        }

    def _pmos_hooks(self, c, vs12, cid, t):
        cols = self.m1_cols(cid, t)
        dr, sr = self._route_mos_sd(c, cols, True)
        at = self.activ_top(cid, t)
        ab = self.activ_bottom(cid, t)
        al = self.activ_left(cid, t)
        ar = max(col.right for col in cols)
        y_sstub = at + 1.20
        for col in sr:
            self.box_m1(c, col.left, col.top - 0.05, col.right, y_sstub + 0.40)
        self.box_m1(c, sr[0].left, y_sstub, sr[-1].right, y_sstub + 0.40)
        sx = 0.5 * (sr[0].left + sr[-1].right)
        self._via12(c, vs12, sx, y_sstub + 0.20)
        y_dstub = ab - 1.20
        for col in dr:
            self.box_m1(c, col.left, y_dstub, col.right, col.bottom + 0.05)
        self.box_m1(c, dr[0].left, y_dstub, dr[-1].right, y_dstub + 0.40)
        dx = 0.5 * (dr[0].left + dr[-1].right)
        self._via12(c, vs12, dx, y_dstub + 0.20)
        return {
            "sx": sx, "sy": y_sstub + 0.20,
            "dx": dx, "dy": y_dstub + 0.20,
            "al": al, "ar": ar, "at": at, "ab": ab,
            "gates": self.poly_gates(cid, t),
        }

    def face_pin_m2(self, c, vs12, name, x, y, via_x=None, via_y=None):
        """M2 face pin; optional Via12 inside (clear of ring)."""
        if via_x is not None and via_y is not None:
            self._via12(c, vs12, via_x, via_y)
            self.box_m2(c, min(via_x, x) - 0.35, min(via_y, y) - 0.10,
                        max(via_x, x) + 0.35, max(via_y, y) + 0.40)
        self.pin_m2(c, x, y, name)
        self.faces[name] = (x, y)

    def write_cell(self, name, cid):
        gds = os.path.join(OUT, f"{name}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as fh, gzip.open(gds + ".gz", "wb") as go:
            shutil.copyfileobj(fh, go)
        bb = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"wrote {gds} bbox={bb} area={area:.4f} mm2")
        return gds, area, bb

    def share_neighbour_rings(self, top, placed, max_sep=4.0, cover=0.55):
        """One p+ ring where neighbouring leaves face across a short gap.

        ``placed`` is a list of (name, cell, dx, dy, bbox) in top microns,
        R0 placement (local + (dx, dy) = top). A side is stripped when at
        least ``cover`` of it faces another leaf and the bbox gap is under
        ``max_sep``. The replacement Activ+psd+Cont+M1 bridge is a child
        cell so the top cell stays free of M1 (join rule: parent M2/M3
        only, no parent Via12).

        Device gnd M1 that ran into a stripped wall still meets the bridge:
        stubs that extend into the core are left in place and the bridge
        overlaps the old wall.
        """
        frames = []
        for name, cell, dx, dy, bb in placed:
            frame = _ptap_frame(cell, self.activ, self.ly.dbu)
            if frame is None:
                self.say(f"  ring {name}: no frame")
                continue
            frames.append({
                "name": name, "cell": cell, "dx": dx, "dy": dy,
                "bb": bb, "frame": frame,
            })
        bridges = []
        for i, a in enumerate(frames):
            for b in frames[i + 1:]:
                hit = _facing(a, b, max_sep, cover)
                if hit is None:
                    continue
                side_a, side_b, overlap = hit
                self.say(
                    f"  share {a['name']}.{side_a} / {b['name']}.{side_b} "
                    f"overlap={overlap:.1f}")
                strip_a = _side_cover(a, side_a, overlap) >= cover
                strip_b = _side_cover(b, side_b, overlap) >= cover
                if strip_a:
                    _strip_side(a["cell"], a["frame"], side_a, self)
                if strip_b:
                    _strip_side(b["cell"], b["frame"], side_b, self)
                bridges.append(
                    _bridge_rects(a, side_a, strip_a, b, side_b, strip_b))
        if not bridges:
            self.say("  shared rings: none")
            return None
        ring = self.ly.create_cell("pll_cp_ptap")
        for rects in bridges:
            for x0, y0, x1, y1 in rects:
                _paint_ptap_bar(ring, self, x0, y0, x1, y1)
        top.insert(pya.CellInstArray(
            ring.cell_index(), pya.Trans(pya.Trans.R0, 0, 0)))
        self.say(f"  shared rings: {len(bridges)} bridge(s) on pll_cp_ptap")
        return ring

    def write_spice_file(self, name, ports, mos_lines):
        ports_sp = " ".join(ports)
        text = (
            f"* {name} P2.7.5a leaf [SCH]\n"
            f".subckt {name} {ports_sp}\n"
            + "".join(mos_lines)
            + ".ends\n"
        )
        open(os.path.join(OUT, f"{name}.spice"), "w").write(text)


def _ptap_frame(cell, activ, dbu):
    """Local p+ frame: four long Activ bars, min side <= 1.35 µm."""
    bars = []
    for s in cell.shapes(activ).each():
        if not s.is_box():
            continue
        b = s.bbox().to_dtype(dbu)
        if min(b.width(), b.height()) <= 1.35 and max(b.width(), b.height()) >= 12.0:
            bars.append(b)
    if len(bars) < 4:
        return None
    ox0 = min(b.left for b in bars)
    oy0 = min(b.bottom for b in bars)
    ox1 = max(b.right for b in bars)
    oy1 = max(b.top for b in bars)
    sides = {"W": [], "E": [], "S": [], "N": []}
    for b in bars:
        if b.width() >= b.height():
            if b.bottom <= oy0 + 0.4:
                sides["S"].append(b)
            else:
                sides["N"].append(b)
        else:
            if b.left <= ox0 + 0.4:
                sides["W"].append(b)
            else:
                sides["E"].append(b)
    if not all(sides[k] for k in sides):
        return None
    return {"ox0": ox0, "oy0": oy0, "ox1": ox1, "oy1": oy1, "sides": sides}


def _facing(a, b, max_sep, _cover):
    """Return (side_on_a, side_on_b, overlap_um) when the bboxes face."""
    del _cover
    ba, bb = a["bb"], b["bb"]
    ox = min(ba.right, bb.right) - max(ba.left, bb.left)
    oy = min(ba.top, bb.top) - max(ba.bottom, bb.bottom)
    if ox > 12.0 and ba.top <= bb.bottom + 0.05:
        gap = bb.bottom - ba.top
        if 0 <= gap <= max_sep:
            return "N", "S", ox
    if ox > 12.0 and bb.top <= ba.bottom + 0.05:
        gap = ba.bottom - bb.top
        if 0 <= gap <= max_sep:
            return "S", "N", ox
    if oy > 12.0 and ba.right <= bb.left + 0.05:
        gap = bb.left - ba.right
        if 0 <= gap <= max_sep:
            return "E", "W", oy
    if oy > 12.0 and bb.right <= ba.left + 0.05:
        gap = ba.left - bb.right
        if 0 <= gap <= max_sep:
            return "W", "E", oy
    return None


def _side_len(leaf, side):
    f = leaf["frame"]
    if side in ("N", "S"):
        return f["ox1"] - f["ox0"]
    return f["oy1"] - f["oy0"]


def _side_cover(leaf, side, overlap):
    length = _side_len(leaf, side)
    if length <= 0:
        return 0.0
    return overlap / length


def _strip_side(cell, frame, side, bld):
    bands = frame["sides"][side]
    layers = (bld.activ, bld.psd, bld.cont, bld.m1)
    dbu = bld.ly.dbu
    n = 0
    for li in layers:
        doomed = []
        for s in cell.shapes(li).each():
            if not s.is_box():
                continue
            b = s.bbox().to_dtype(dbu)
            if any(_inside_band(b, band) for band in bands):
                doomed.append(s)
        for s in doomed:
            cell.shapes(li).erase(s)
            n += 1
    return n


def _inside_band(b, band, slop=0.30):
    """True when b sits in the ring band and does not run off into the core."""
    return (
        b.left >= band.left - slop and b.right <= band.right + slop
        and b.bottom >= band.bottom - slop and b.top <= band.top + slop
    )


def _wall_top(leaf, side):
    """Full wall rectangle in top microns."""
    f = leaf["frame"]
    dx, dy = leaf["dx"], leaf["dy"]
    if side == "S":
        return (f["ox0"] + dx, f["oy0"] + dy, f["ox1"] + dx, f["oy0"] + 1.0 + dy)
    if side == "N":
        return (f["ox0"] + dx, f["oy1"] - 1.0 + dy, f["ox1"] + dx, f["oy1"] + dy)
    if side == "W":
        return (f["ox0"] + dx, f["oy0"] + dy, f["ox0"] + 1.0 + dx, f["oy1"] + dy)
    if side == "E":
        return (f["ox1"] - 1.0 + dx, f["oy0"] + dy, f["ox1"] + dx, f["oy1"] + dy)
    raise RuntimeError(side)


def _bridge_rects(a, side_a, strip_a, b, side_b, strip_b):
    """Redraw stripped walls and a bar across the gap between them.

    The bar spans the overlap, from one wall's outer edge to the other's,
    so it lands on a wall that was kept as well as on a wall that was
    redrawn here.
    """
    wa = _wall_top(a, side_a)
    wb = _wall_top(b, side_b)
    rects = []
    if strip_a:
        rects.append(wa)
    if strip_b:
        rects.append(wb)
    if side_a in ("N", "S"):
        x0 = max(wa[0], wb[0])
        x1 = min(wa[2], wb[2])
        y0 = min(wa[1], wb[1])
        y1 = max(wa[3], wb[3])
        if x1 - x0 > 1.0:
            rects.append((x0, y0, x1, y1))
    else:
        y0 = max(wa[1], wb[1])
        y1 = min(wa[3], wb[3])
        x0 = min(wa[0], wb[0])
        x1 = max(wa[2], wb[2])
        if y1 - y0 > 1.0:
            rects.append((x0, y0, x1, y1))
    return rects


def _paint_ptap_bar(cell, bld, x0, y0, x1, y1):
    if x1 - x0 < 0.4 or y1 - y0 < 0.4:
        return
    cell.shapes(bld.activ).insert(pya.DBox(x0, y0, x1, y1))
    cell.shapes(bld.psd).insert(pya.DBox(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05))
    bld.box_m1(cell, x0, y0, x1, y1)
    if (x1 - x0) >= (y1 - y0):
        x, y = x0 + 0.25, 0.5 * (y0 + y1) - 0.08
        while x < x1 - 0.35:
            cell.shapes(bld.cont).insert(pya.DBox(x, y, x + 0.16, y + 0.16))
            x += 1.0
    else:
        y, x = y0 + 0.25, 0.5 * (x0 + x1) - 0.08
        while y < y1 - 0.35:
            cell.shapes(bld.cont).insert(pya.DBox(x, y, x + 0.16, y + 0.16))
            y += 1.0
