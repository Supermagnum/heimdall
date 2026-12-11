#!/usr/bin/env python3
"""Assemble pll_pfd from pll_pfd_buf, two pll_pfd_dff, and pll_pfd_rst.

Parent signal metal is M2 and M3 only. No parent Via12. Leaves sit
LEAF_GAP_UM apart. Flat LVS spice is step2 pfd() with porb as a port
(68 MOS, all ng=1).

LEAF_GAP_UM is 2.0, not the M2/M3 minimum space (Mn.b 0.21, Mn.e 0.24
for these 0.56-wide wires). A Via23 center has to sit 0.80 um off a
leaf, so the narrowest channel that can hold one via is 1.60 um. 2.0 um
puts that via 1.0 um off each leaf and still stacks one M2 net over one
M3 net. Two side-by-side M2 tracks do not fit at Mn.e, so the router
does not try to go tighter.

Leaves are built with Dig(ring=False): no per-leaf p+ ring. The parent
draws one shared p+ / M1 frame plus one wall in each neighbour channel
(buf|dff, the two DFFs, dff|rst). Each wall overlaps the leaf gnd M1
lip by 0.45 um. CP leaves still call _ptap_ring_m1(gap=3).

    west                 east
    [ pll_pfd_buf ] 2um [ pll_pfd_dff fu ] 2um [ pll_pfd_rst ]
                         2um
                        [ pll_pfd_dff fd ]
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCH = os.path.abspath(os.path.join(HERE, "..", "..", "sch"))
sys.path.insert(0, HERE)
sys.path.insert(0, SCH)

import pfd_netlist as nl  # noqa: E402
from build_pll_cp_assemble import (  # noqa: E402
    _face_of,
    _iter_pins,
    _layers_interact,
    _outside,
    _pinmap,
    _point_rect_dist,
    _sep_box,
)
from build_pll_cp_mir import metal_gap, q  # noqa: E402
from build_pll_pfd_logic import build_buf, build_dff, build_rst  # noqa: E402
from pll_leaf_common import LeafBase  # noqa: E402

# See the module docstring. 2.0 um is the parent route channel.
LEAF_GAP_UM = 2.0
HW = 0.28
VIA_E = 0.45
VIA_CLEAR = 0.80
SPACE_MIN = 0.28   # above Mn.e (0.24) for 0.56-wide M2/M3
PIN_CLEAR = 0.35
# Shared p+ bar: 0.45 um into the leaf (onto the 0.40 gnd lip) and
# 0.75 um outside the bbox. One bar replaces two rings plus two gaps.
RING_IN = 0.45
RING_OUT = 0.75
# Point this far outside a leaf before a via or a turn. 1.0 > VIA_CLEAR.
OUT_D = 1.0
CELL = "pll_pfd"
PORTS = ["ref0", "div0", "porb", "up", "dn", "vdd", "gnd"]


def _alias(pins, mapping):
    return {parent: pins[leaf] for parent, leaf in mapping.items()}


class B(LeafBase):
    def __init__(self):
        super().__init__()
        self.keep = frozenset(PORTS)
        self._parent_via12 = 0
        self._placed = {}
        self._rects = []
        self._vias = []
        self.top = None
        self.vs23 = None

    def _via12(self, c, vs12, x, y):
        self._parent_via12 += 1
        raise RuntimeError(
            f"parent Via12 forbidden at ({x:.3f},{y:.3f}) [join rule]")

    def _strip_labels(self, cell):
        for li in self.ly.layer_indices():
            info = self.ly.get_info(li)
            if info.layer == 63 or info.datatype != 25:
                continue
            for s in list(cell.shapes(li).each()):
                if s.is_text() and s.text.string not in self.keep:
                    cell.shapes(li).erase(s)
        for inst in cell.each_inst():
            ch = self.ly.cell(inst.cell_index)
            if ch.name.startswith("pll_pfd"):
                self._strip_labels(ch)

    def _import(self, name, builder):
        self.say(f"import {name}")
        lb = builder()
        src = lb._c
        cell = self.ly.create_cell(name)
        cell.copy_tree(src)
        self._strip_labels(cell)
        bb = cell.bbox().to_dtype(self.ly.dbu)
        area = bb.width() * bb.height() * 1e-6
        self.say(f"  bbox={bb} area={area:.4f} faces={dict(lb.faces)}")
        return cell, dict(lb.faces), bb

    def _add(self, net, layer, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self._rects.append((net, layer, r))
        return r

    def _wire(self, net, layer, x0, y0, x1, y1):
        x0, y0, x1, y1 = q(x0), q(y0), q(x1), q(y1)
        box = self._add(
            net, layer,
            min(x0, x1) - HW, min(y0, y1) - HW,
            max(x0, x1) + HW, max(y0, y1) + HW,
        )
        if layer == "m2":
            self.box_m2(self.top, *box)
        elif layer == "m3":
            self.box_m3(self.top, *box)
        else:
            raise RuntimeError(layer)

    def route(self, net, layer, pts):
        for a, b in zip(pts, pts[1:]):
            self._wire(net, layer, a[0], a[1], b[0], b[1])

    def via(self, net, x, y):
        x, y = q(x), q(y)
        for name, (bb, _) in self._placed.items():
            if bb.left <= x <= bb.right and bb.bottom <= y <= bb.top:
                raise RuntimeError(f"via23 {net} inside {name}")
            d = _point_rect_dist(x, y, (bb.left, bb.bottom, bb.right, bb.top))
            if d < VIA_CLEAR:
                raise RuntimeError(
                    f"via23 {net} at ({x},{y}) is {d:.2f} um from {name}")
        ok = self._via23_place(self.top, self.vs23, x, y)
        if ok is False:
            raise RuntimeError(f"via23 {net} skipped at ({x},{y})")
        self._add(net, "both", x - VIA_E, y - VIA_E, x + VIA_E, y + VIA_E)
        self._vias.append((net, x, y))

    def mark(self, net, x, y):
        x, y = q(x), q(y)
        if net in self.keep:
            self.pin_m2(self.top, x, y, net)
        else:
            self.box_m2(self.top, x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self._add(net, "m2", x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self.faces[net] = (x, y)

    def _check_leaves(self):
        names = list(self._placed.items())
        for i, (na, (ba, _)) in enumerate(names):
            for nb, (bb, _) in names[i + 1:]:
                sep = _sep_box(ba, bb)
                if sep < LEAF_GAP_UM - 0.05:
                    raise RuntimeError(
                        f"leaf gap {na}/{nb} = {sep:.2f} < {LEAF_GAP_UM}")

    def _check_routes(self):
        items = self._rects
        bad = []
        for i, (n1, l1, r1) in enumerate(items):
            for n2, l2, r2 in items[i + 1:]:
                if n1 == n2 or not _layers_interact(l1, l2):
                    continue
                g = metal_gap(r1, r2)
                if g < SPACE_MIN:
                    bad.append(
                        f"  {n1}/{l1} vs {n2}/{l2} gap={g:.3f} {r1} {r2}")
                    if len(bad) >= 12:
                        break
            if len(bad) >= 12:
                break
        if bad:
            raise RuntimeError("parent metal spacing\n" + "\n".join(bad))

        for net, layer, r in items:
            x0, y0, x1, y1 = r
            for name, (bb, pins) in self._placed.items():
                ix0, iy0 = max(x0, bb.left), max(y0, bb.bottom)
                ix1, iy1 = min(x1, bb.right), min(y1, bb.top)
                if ix1 - ix0 < 0.02 or iy1 - iy0 < 0.02:
                    continue
                cx, cy = 0.5 * (ix0 + ix1), 0.5 * (iy0 + iy1)
                owns = pins.get(net) or []
                if not any(
                    (abs(cx - ox) <= 0.9 and abs(cy - oy) <= 0.9)
                    for ox, oy in owns
                ):
                    raise RuntimeError(
                        f"{net} {layer} enters {name} at ({cx:.2f},{cy:.2f})")
            for _, (_, pins) in self._placed.items():
                for pname, ox, oy in _iter_pins(pins):
                    if pname == net:
                        continue
                    d = _point_rect_dist(ox, oy, r)
                    if d < PIN_CLEAR:
                        raise RuntimeError(
                            f"{net} {layer} is {d:.2f} um from pin {pname} "
                            f"at ({ox:.2f},{oy:.2f})")

        by_net = {}
        for net, layer, r in items:
            by_net.setdefault(net, []).append((layer, r))
        for _name, (_, pins) in self._placed.items():
            for pname, px, py in _iter_pins(pins):
                if pname not in by_net:
                    continue
                by_net[pname].append(
                    ("m2", (px - 0.22, py - 0.22, px + 0.22, py + 0.22)))
        broken = []
        for net, rects in by_net.items():
            n = len(rects)
            parent = list(range(n))

            def find(i, parent=parent):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i

            def unite(i, j, parent=parent):
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri

            for i in range(n):
                for j in range(i + 1, n):
                    if not _layers_interact(rects[i][0], rects[j][0]):
                        continue
                    if metal_gap(rects[i][1], rects[j][1]) <= 0.02:
                        unite(i, j)
            if len({find(i) for i in range(n)}) != 1:
                broken.append(f"  {net} has multiple pieces")
        if broken:
            raise RuntimeError("parent net open\n" + "\n".join(broken))
        self.say(
            f"route_check ok rects={len(items)} vias={len(self._vias)} "
            f"parent_via12={self._parent_via12}")

    def _put(self, cell, x_left, y_bot, faces):
        bb0 = cell.bbox().to_dtype(self.ly.dbu)
        dx = x_left - bb0.left
        dy = y_bot - bb0.bottom
        bb, _tr = self.place(self.top, cell.cell_index(), dx, dy)
        pins = {k: (q(dx + x), q(dy + y)) for k, (x, y) in faces.items()}
        return bb, pins

    def _out(self, net, pin, bb, layer="m2"):
        """Jog from a face pin to a point OUT_D um outside the leaf."""
        x, y = pin
        face = _face_of(pin, bb)
        if face == "N":
            p2 = (q(x), q(bb.top + OUT_D))
        elif face == "S":
            p2 = (q(x), q(bb.bottom - OUT_D))
        elif face == "W":
            p2 = (q(bb.left - OUT_D), q(y))
        elif face == "E":
            p2 = (q(bb.right + OUT_D), q(y))
        else:
            raise RuntimeError(face)
        self.route(net, layer, [(q(x), q(y)), p2])
        return p2

    def _shared_rings(self):
        """p+ frame plus one wall on each face where two leaves actually meet.

        The wall overlaps each leaf by RING_IN onto the gnd M1 lip.
        No Via12. CP leaves are untouched.
        """
        boxes = [bb for bb, _pins in self._placed.values()]
        left = min(bb.left for bb in boxes)
        bot = min(bb.bottom for bb in boxes)
        right = max(bb.right for bb in boxes)
        top = max(bb.top for bb in boxes)
        self.ptap_bar(
            self.top, left - RING_OUT, bot - RING_OUT,
            right + RING_OUT, bot + RING_IN)
        self.ptap_bar(
            self.top, left - RING_OUT, top - RING_IN,
            right + RING_OUT, top + RING_OUT)
        self.ptap_bar(
            self.top, left - RING_OUT, bot - RING_OUT,
            left + RING_IN, top + RING_OUT)
        self.ptap_bar(
            self.top, right - RING_IN, bot - RING_OUT,
            right + RING_OUT, top + RING_OUT)
        names = list(self._placed.items())
        n_wall = 0
        for i, (na, (ba, _)) in enumerate(names):
            for nb, (bb, _) in names[i + 1:]:
                if ba.right <= bb.left + 0.01:
                    gap, lo, hi = bb.left - ba.right, ba, bb
                    vertical = True
                elif bb.right <= ba.left + 0.01:
                    gap, lo, hi = ba.left - bb.right, bb, ba
                    vertical = True
                elif ba.top <= bb.bottom + 0.01:
                    gap, lo, hi = bb.bottom - ba.top, ba, bb
                    vertical = False
                elif bb.top <= ba.bottom + 0.01:
                    gap, lo, hi = ba.bottom - bb.top, bb, ba
                    vertical = False
                else:
                    continue
                if gap > LEAF_GAP_UM + 0.25:
                    continue
                if vertical:
                    y0 = max(lo.bottom, hi.bottom)
                    y1 = min(lo.top, hi.top)
                    if y1 - y0 < 0.5:
                        continue
                    self.ptap_bar(
                        self.top, lo.right - RING_IN, y0,
                        hi.left + RING_IN, y1)
                    kind = "vertical"
                else:
                    x0 = max(lo.left, hi.left)
                    x1 = min(lo.right, hi.right)
                    if x1 - x0 < 0.5:
                        continue
                    self.ptap_bar(
                        self.top, x0, lo.top - RING_IN,
                        x1, hi.bottom + RING_IN)
                    kind = "horizontal"
                n_wall += 1
                self.say(
                    f"shared wall {na}|{nb} {kind} gap={gap:.2f}")
        self.shared_walls = n_wall
        self.say(
            f"shared_ring frame=({left:.2f},{bot:.2f})-({right:.2f},{top:.2f}) "
            f"walls={n_wall} in={RING_IN} out={RING_OUT}")
        return n_wall

    def build(self):
        c = self.ly.create_cell(CELL)
        self.top = c
        self._via23_pts = []
        self.vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.say(f"LEAF_GAP_UM={LEAF_GAP_UM}")
        self.say(
            "parent_signal=M2/M3 parent_via12=forbidden "
            "shared_ptap=M1 [join rule]")

        buf_c, buf_f, buf0 = self._import(
            "pll_pfd_buf", lambda: build_buf(ring=False))
        dff_c, dff_f, dff0 = self._import(
            "pll_pfd_dff", lambda: build_dff(ring=False))
        rst_c, rst_f, rst0 = self._import(
            "pll_pfd_rst", lambda: build_rst(ring=False))

        gap = LEAF_GAP_UM
        # Lower DFF, upper DFF stacked on it. Buf west, reset east.
        bb_d, pdraw = self._put(dff_c, 0.0, 0.0, dff_f)
        bb_u, puraw = self._put(dff_c, bb_d.left, bb_d.top + gap, dff_f)

        div_off = buf_f["div"][1] - buf0.bottom
        y_buf = pdraw["ck"][1] - div_off
        x_buf = bb_d.left - gap - buf0.width()
        bb_b, pbraw = self._put(buf_c, x_buf, y_buf, buf_f)

        up_off = rst_f["up"][1] - rst0.bottom
        y_rst = puraw["q"][1] - up_off
        x_rst = bb_u.right + gap
        bb_r, prraw = self._put(rst_c, x_rst, y_rst, rst_f)

        pb = _alias(pbraw, {
            "ref0": "ref0", "div0": "div0", "ref": "ref", "div": "div",
            "vdd": "vdd", "gnd": "gnd",
        })
        pu = _alias(puraw, {
            "ref": "ck", "rst": "r", "up": "q", "vdd": "vdd", "gnd": "gnd",
        })
        pd = _alias(pdraw, {
            "div": "ck", "rst": "r", "dn": "q", "vdd": "vdd", "gnd": "gnd",
        })
        pr = _alias(prraw, {
            "up": "up", "dn": "dn", "porb": "porb", "rst": "rst",
            "vdd": "vdd", "gnd": "gnd",
        })
        self._placed = {
            "buf": (bb_b, _pinmap(pb)),
            "fu": (bb_u, _pinmap(pu)),
            "fd": (bb_d, _pinmap(pd)),
            "rst": (bb_r, _pinmap(pr)),
        }
        for n, (bb, pins) in self._placed.items():
            self.say(f"place {n}={bb}")
            self.say(f"  pins {pins}")
        self._check_leaves()
        if abs(pb["div"][1] - pd["div"][1]) > 0.05:
            raise RuntimeError(
                f"div Y {pb['div'][1]:.2f} vs {pd['div'][1]:.2f}")
        if abs(pu["up"][1] - pr["up"][1]) > 0.05:
            raise RuntimeError(
                f"up Y {pu['up'][1]:.2f} vs {pr['up'][1]:.2f}")
        self._shared_rings()

        left = min(bb.left for bb, _p in self._placed.values())
        bot = min(bb.bottom for bb, _p in self._placed.values())
        right = max(bb.right for bb, _p in self._placed.values())
        top = max(bb.top for bb, _p in self._placed.values())
        # Supply buses sit 2 um outside the leaves, past the 0.75 um
        # ring overhang. y_low is an M3 trunk under the gnd bus.
        y_vdd = q(top + 2.0)
        y_gnd = q(bot - 2.0)
        y_low = q(bot - 4.6)
        y_port = q(y_vdd + 1.6)
        x_bd = q(0.5 * (bb_b.right + bb_d.left))
        x_dr = q(0.5 * (bb_u.right + bb_r.left))
        x_m3w = q(left - 2.6)    # reset trunk, west of the block
        x_vddw = q(left - 1.3)   # lower-dff vdd spine
        x_e1 = q(right + 1.3)    # reset trunk, east
        x_e2 = q(right + 2.6)    # dn port spine
        self.say(
            f"channels x_bd={x_bd:.2f} x_dr={x_dr:.2f} "
            f"y_vdd={y_vdd:.2f} y_gnd={y_gnd:.2f} y_low={y_low:.2f}")

        # div: straight M2. Y is aligned by placement.
        self.route("div", "m2", [pb["div"], pd["div"]])

        # ref climbs on M2 through the lower-dff vdd M3 (y of the
        # inter-DFF gap), then M2 east above that wire, then M3 up
        # into the upper ck pin. The reset trunk is M3 one track below.
        p_ref = self._out("ref", pb["ref"], bb_b)
        y_ref = q(pu["rst"][1] + 1.6)
        self.route("ref", "m2", [p_ref, (p_ref[0], y_ref), (x_bd, y_ref)])
        self.via("ref", x_bd, y_ref)
        self.route("ref", "m3", [(x_bd, y_ref), (x_bd, pu["ref"][1])])
        self.via("ref", x_bd, pu["ref"][1])
        self.route("ref", "m2", [(x_bd, pu["ref"][1]), pu["ref"]])

        # up: straight M2 across the dff/rst channel. The port leaves
        # north on M3 so it can cross the vdd bus.
        self.route("up", "m2", [pu["up"], pr["up"]])
        self.via("up", x_dr, pu["up"][1])
        self.route("up", "m3", [(x_dr, pu["up"][1]), (x_dr, y_port)])
        self.via("up", x_dr, y_port)
        self.mark("up", x_dr, y_port)

        # dn: east under the reset leaf on M3 (the gnd drops there are
        # M2), up the east spine, then west onto rst.dn.
        p_dn = self._out("dn", pd["dn"], bb_d)
        x_dnvia = q(p_dn[0] + 4.0)
        # M2 only while crossing the reset spine (x_e1). West of that
        # the run is M3 so it can cross the reset leaf's M2 gnd drop.
        x_dnjog = q(x_e1 - 1.2)
        self.route("dn", "m2", [p_dn, (x_dnvia, p_dn[1])])
        self.via("dn", x_dnvia, p_dn[1])
        y_dn = q(bb_r.top + OUT_D)
        self.route("dn", "m3", [(x_dnvia, p_dn[1]), (x_dnjog, p_dn[1])])
        self.via("dn", x_dnjog, p_dn[1])
        self.route("dn", "m2", [(x_dnjog, p_dn[1]), (x_e2, p_dn[1])])
        self.via("dn", x_e2, p_dn[1])
        self.route("dn", "m3", [(x_e2, p_dn[1]), (x_e2, y_port)])
        self.route("dn", "m3", [(x_e2, y_dn), (pr["dn"][0], y_dn)])
        self.via("dn", pr["dn"][0], y_dn)
        self.route("dn", "m2", [(pr["dn"][0], y_dn), pr["dn"]])
        self.via("dn", x_e2, y_port)
        self.mark("dn", x_e2, y_port)

        # rst: M3 trunk around the south and west. Upper r is above the
        # buffer, so the last hop is M2. Lower r vias to M2 above the
        # gnd bus, in the buf/dff channel (gnd does not use that channel).
        p_rst = self._out("rst", pr["rst"], bb_r)
        self.route("rst", "m2", [p_rst, (x_e1, p_rst[1])])
        self.via("rst", x_e1, p_rst[1])
        self.route("rst", "m3", [
            (x_e1, p_rst[1]), (x_e1, y_low), (x_m3w, y_low),
            (x_m3w, pu["rst"][1]),
        ])
        # M2 across the lower-dff vdd spine, then M3 again to the channel.
        self.via("rst", x_m3w, pu["rst"][1])
        x_past = q(x_vddw + 3.4)
        self.route("rst", "m2", [
            (x_m3w, pu["rst"][1]), (x_past, pu["rst"][1]),
        ])
        self.via("rst", x_past, pu["rst"][1])
        self.route("rst", "m3", [
            (x_past, pu["rst"][1]), (x_bd, pu["rst"][1]),
        ])
        self.via("rst", x_bd, pu["rst"][1])
        self.route("rst", "m2", [(x_bd, pu["rst"][1]), pu["rst"]])
        # 0.90 um under the leaf (via clear is 0.80) and 0.37 um
        # above the gnd-bus metal.
        y_rvia = q(bot - 0.90)
        self.route("rst", "m3", [
            (x_m3w, y_low), (x_bd, y_low), (x_bd, y_rvia),
        ])
        self.via("rst", x_bd, y_rvia)
        self.route("rst", "m2", [
            (x_bd, y_rvia), (x_bd, pd["rst"][1]), pd["rst"],
        ])

        # vdd. North pins rise on M2 onto one bus. The lower DFF pin
        # faces the inter-DFF gap: M3 west (gnd takes M2 east from the
        # other pin), then up a spine clear of the reset trunk.
        for pin, bb in (
            (pb["vdd"], bb_b), (pu["vdd"], bb_u), (pr["vdd"], bb_r),
        ):
            p = self._out("vdd", pin, bb)
            self.route("vdd", "m2", [p, (p[0], y_vdd)])
        p_vd = self._out("vdd", pd["vdd"], bb_d)
        self.via("vdd", *p_vd)
        self.route("vdd", "m3", [
            p_vd, (x_vddw, p_vd[1]), (x_vddw, y_vdd),
        ])
        self.via("vdd", x_vddw, y_vdd)
        vx0 = min(pb["vdd"][0], pu["vdd"][0], pr["vdd"][0], x_vddw)
        vx1 = max(pb["vdd"][0], pu["vdd"][0], pr["vdd"][0], x_vddw)
        self.route("vdd", "m2", [(vx0, y_vdd), (vx1, y_vdd)])
        self.mark("vdd", pb["vdd"][0], y_vdd)

        # gnd. Three south pins drop onto the south bus. The upper DFF
        # gnd faces the inter-DFF gap and leaves east on M2, then M3
        # down the dff/rst channel (dn's run there is M2).
        for pin, bb in (
            (pb["gnd"], bb_b), (pd["gnd"], bb_d), (pr["gnd"], bb_r),
        ):
            p = self._out("gnd", pin, bb)
            self.route("gnd", "m2", [p, (p[0], y_gnd)])
        p_gu = self._out("gnd", pu["gnd"], bb_u)
        self.route("gnd", "m2", [p_gu, (x_dr, p_gu[1])])
        self.via("gnd", x_dr, p_gu[1])
        self.route("gnd", "m3", [(x_dr, p_gu[1]), (x_dr, y_gnd)])
        self.via("gnd", x_dr, y_gnd)
        gx0 = min(pb["gnd"][0], pd["gnd"][0], pr["gnd"][0], x_dr)
        gx1 = max(pb["gnd"][0], pd["gnd"][0], pr["gnd"][0], x_dr)
        self.route("gnd", "m2", [(gx0, y_gnd), (gx1, y_gnd)])
        self.mark("gnd", pr["gnd"][0], y_gnd)

        # ref0 stays M2; it crosses the west M3 spines.
        self.route("ref0", "m2", [pb["ref0"], (q(left - 4.0), pb["ref0"][1])])
        self.mark("ref0", q(left - 4.0), pb["ref0"][1])

        # div0 and porb stay on M2 across dn's east M3, then M3 only
        # for the hop through the gnd bus. The mark is below the trunk.
        y_sv = q(y_gnd - 1.4)
        y_m2s = q(y_gnd + 1.15)
        for net, pin, bb in (
            ("div0", pb["div0"], bb_b),
            ("porb", pr["porb"], bb_r),
        ):
            p = self._out(net, pin, bb)
            self.route(net, "m2", [p, (p[0], y_m2s)])
            self.via(net, p[0], y_m2s)
            self.route(net, "m3", [(p[0], y_m2s), (p[0], y_sv)])
            self.via(net, p[0], y_sv)
            self.route(net, "m2", [(p[0], y_sv), (p[0], q(y_low - 1.4))])
            self.mark(net, p[0], q(y_low - 1.4))

        self._check_routes()
        if self._parent_via12:
            raise RuntimeError("parent Via12")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()


def main():
    nl.check()
    b = B()
    cid = b.build()
    ports, devs, _title = nl.LEAVES[CELL]
    open(os.path.join(OUT, f"{CELL}.spice"), "w").write(
        nl.spice_text(CELL, ports, devs))
    gds, area, bb = b.write_cell(CELL, cid)
    text = (
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\n"
        f"LEAF_GAP_UM={LEAF_GAP_UM}\n"
        f"shared_walls={b.shared_walls} ring_in={RING_IN} "
        f"ring_out={RING_OUT}\n"
        f"faces={b.faces}\n"
        f"mos={len(devs)}\nparent_via12={b._parent_via12}\n"
    )
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(text)
    open(os.path.join(HERE, "build_log_pll_pfd_assemble.txt"), "w").write(
        "\n".join(b.log) + "\n")
    print(text, flush=True)
    if os.environ.get("SKIP_PROVE"):
        print("SKIP_PROVE", flush=True)
        return 0
    import subprocess
    expect = ",".join(["1"] * len(devs))
    return subprocess.call([
        sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
        "--cell", CELL, "--expect-ng", expect,
    ])


if __name__ == "__main__":
    raise SystemExit(main())
