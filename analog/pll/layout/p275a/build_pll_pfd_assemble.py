#!/usr/bin/env python3
"""Assemble pll_pfd from pll_pfd_buf, two pll_pfd_dff, and pll_pfd_rst.

Parent metal is M2 and M3 only. No parent Via12. Leaves sit 10 um apart.
Flat LVS spice is step2 pfd() with porb as a port (68 MOS, all ng=1).

    west                 east
    [ pll_pfd_buf ] gap [ pll_pfd_dff fu ] gap [ pll_pfd_rst ]
                         gap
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

LEAF_GAP_UM = 10.0
HW = 0.28
VIA_E = 0.45
VIA_CLEAR = 0.80
SPACE_MIN = 0.45
PIN_CLEAR = 0.50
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

    def build(self):
        c = self.ly.create_cell(CELL)
        self.top = c
        self._via23_pts = []
        self.vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        self.say(f"LEAF_GAP_UM={LEAF_GAP_UM}")
        self.say("parent_metal=M2/M3 parent_via12=forbidden [join rule]")

        buf_c, buf_f, buf0 = self._import("pll_pfd_buf", build_buf)
        dff_c, dff_f, dff0 = self._import("pll_pfd_dff", build_dff)
        rst_c, rst_f, rst0 = self._import("pll_pfd_rst", build_rst)

        gap = LEAF_GAP_UM
        # Lower DFF, then upper DFF. Buf west of them. Reset east of the
        # upper DFF, held 10 um above the lower DFF.
        bb_d, pdraw = self._put(dff_c, 0.0, 0.0, dff_f)
        bb_u, puraw = self._put(dff_c, bb_d.left, bb_d.top + gap, dff_f)

        div_off = buf_f["div"][1] - buf0.bottom
        y_buf = pdraw["ck"][1] - div_off
        x_buf = bb_d.left - gap - buf0.width()
        bb_b, pbraw = self._put(buf_c, x_buf, y_buf, buf_f)

        up_off = rst_f["up"][1] - rst0.bottom
        y_align = puraw["q"][1] - up_off
        y_rst = max(y_align, bb_d.top + gap)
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

        y_hi = q(max(bb_b.top, bb_u.top, bb_r.top) + 8.0)
        y_lo = q(min(bb_b.bottom, bb_d.bottom, bb_r.bottom) - 8.0)
        x_lo = q(min(bb_b.left, bb_d.left) - 8.0)
        x_hi = q(max(bb_u.right, bb_r.right) + 8.0)
        x_gl = q(bb_d.left - 3.0)   # buf/dff channel, near the DFFs
        x_gr = q(bb_u.right + 4.0)  # dff/rst channel
        y_bus_v = q(y_hi + 6.0)
        y_bus_g = q(y_lo)
        y_under = q(y_lo - 8.0)
        self.say(
            f"channels y_hi={y_hi:.2f} y_lo={y_lo:.2f} "
            f"x_gl={x_gl:.2f} x_gr={x_gr:.2f}")

        # div: straight across the buf/dff gap (Y aligned).
        self.route("div", "m2", [pb["div"], pd["div"]])

        # ref rises on M3 so it crosses the reset run on the west side.
        y_ref = q(pb["ref"][1] + 2.5)
        # Drop west of the vdd M3 spine so the two M3 runs do not meet.
        x_ref = q(bb_d.left - 9.0)
        self.route("ref", "m2", [pb["ref"], (pb["ref"][0], y_ref)])
        self.via("ref", pb["ref"][0], y_ref)
        self.route("ref", "m3", [
            (pb["ref"][0], y_ref), (pb["ref"][0], y_hi),
            (x_ref, y_hi), (x_ref, pu["ref"][1]),
        ])
        self.via("ref", x_ref, pu["ref"][1])
        self.route("ref", "m2", [(x_ref, pu["ref"][1]), pu["ref"]])

        # up: across the dff/rst gap. The top pin stays below the vdd bus.
        self.route("up", "m2", [
            pu["up"], (x_gr, pu["up"][1]), (x_gr, pr["up"][1]), pr["up"],
        ])
        self.route("up", "m2", [(x_gr, pr["up"][1]), (x_gr, y_hi)])
        self.mark("up", x_gr, y_hi)

        # dn: east of the lower DFF, along the north, then M2 down onto rst.dn.
        # The via sits 2 um above the pin, clear of the leaf.
        y_dn = q(pr["dn"][1] + 2.5)
        self.route("dn", "m2", [
            pd["dn"], (x_hi, pd["dn"][1]), (x_hi, y_hi), (pr["dn"][0], y_hi),
        ])
        self.route("dn", "m2", [(pr["dn"][0], y_hi), (pr["dn"][0], y_dn)])
        self.route("dn", "m2", [(pr["dn"][0], y_dn), pr["dn"]])
        self.mark("dn", x_hi, y_hi)

        # rst: east, under everything, M3 up the west side. The lower r pin
        # is beside the buffer, so it drops in the buf/dff channel first.
        x_stub = q(pr["rst"][0] + 2.0)
        self.route("rst", "m2", [pr["rst"], (x_stub, pr["rst"][1])])
        self.via("rst", x_stub, pr["rst"][1])
        self.route("rst", "m3", [
            (x_stub, pr["rst"][1]), (x_stub, y_under), (x_lo, y_under),
        ])
        self.via("rst", x_lo, y_under)
        self.route("rst", "m3", [
            (x_lo, y_under), (x_lo, pu["rst"][1]),
        ])
        self.via("rst", x_lo, pu["rst"][1])
        self.route("rst", "m2", [(x_lo, pu["rst"][1]), pu["rst"]])
        y_cross = q(y_bus_g + 3.0)
        self.route("rst", "m2", [
            pd["rst"], (x_gl, pd["rst"][1]), (x_gl, y_cross),
        ])
        self.via("rst", x_gl, y_cross)
        self.route("rst", "m3", [
            (x_gl, y_cross), (x_gl, y_under), (x_lo, y_under),
        ])

        # vdd. Lower DFF vdd and upper DFF gnd share the 10 um dff gap.
        # Separate tracks, then M3 on distinct X in the buf/dff channel.
        y_v = q(bb_d.top + 2.2)
        y_g = q(bb_u.bottom - 2.2)
        x_v = q(bb_d.left - 6.0)
        x_gnd = q(bb_d.left - 8.5)
        y_bv = q(pb["vdd"][1] + 2.5)
        self.route("vdd", "m2", [pb["vdd"], (pb["vdd"][0], y_bv)])
        self.via("vdd", pb["vdd"][0], y_bv)
        self.route("vdd", "m3", [(pb["vdd"][0], y_bv), (pb["vdd"][0], y_bus_v)])
        self.via("vdd", pb["vdd"][0], y_bus_v)
        self.route("vdd", "m2", [
            (pb["vdd"][0], y_bus_v), (pr["vdd"][0], y_bus_v),
        ])
        self.route("vdd", "m2", [pu["vdd"], (pu["vdd"][0], y_bus_v)])
        self.route("vdd", "m2", [pr["vdd"], (pr["vdd"][0], y_bus_v)])
        self.route("vdd", "m2", [
            pd["vdd"], (pd["vdd"][0], y_v), (x_v, y_v),
        ])
        self.via("vdd", x_v, y_v)
        self.route("vdd", "m3", [(x_v, y_v), (x_v, y_bus_v)])
        self.via("vdd", x_v, y_bus_v)
        self.mark("vdd", pb["vdd"][0], y_bus_v)

        self.route("gnd", "m2", [
            pb["gnd"], (pb["gnd"][0], y_bus_g),
            (pd["gnd"][0], y_bus_g), (pr["gnd"][0], y_bus_g),
        ])
        self.route("gnd", "m2", [pd["gnd"], (pd["gnd"][0], y_bus_g)])
        y_rg = q(bb_r.bottom - 2.5)
        self.route("gnd", "m2", [pr["gnd"], (pr["gnd"][0], y_rg)])
        self.via("gnd", pr["gnd"][0], y_rg)
        self.route("gnd", "m3", [(pr["gnd"][0], y_rg), (pr["gnd"][0], y_bus_g)])
        self.via("gnd", pr["gnd"][0], y_bus_g)
        self.route("gnd", "m2", [
            pu["gnd"], (pu["gnd"][0], y_g), (x_gnd, y_g),
        ])
        self.via("gnd", x_gnd, y_g)
        self.route("gnd", "m3", [(x_gnd, y_g), (x_gnd, y_bus_g)])
        self.via("gnd", x_gnd, y_bus_g)
        self.mark("gnd", pr["gnd"][0], y_bus_g)

        # Top ports that are already a leaf face. Short stubs outward.
        self.route("ref0", "m2", [pb["ref0"], (x_lo, pb["ref0"][1])])
        self.mark("ref0", x_lo, pb["ref0"][1])
        # div0 and porb drop through the gnd bus on M3.
        # porb's M2 stops just under the reset leaf so it misses dn.
        self.route("div0", "m2", [pb["div0"], (pb["div0"][0], y_cross)])
        self.via("div0", pb["div0"][0], y_cross)
        self.route("div0", "m3", [
            (pb["div0"][0], y_cross), (pb["div0"][0], y_under + 4.0),
        ])
        self.via("div0", pb["div0"][0], y_under + 4.0)
        self.route("div0", "m2", [
            (pb["div0"][0], y_under + 4.0),
            (pb["div0"][0] - 6.0, y_under + 4.0),
        ])
        self.mark("div0", pb["div0"][0] - 6.0, y_under + 4.0)
        self.route("porb", "m2", [pr["porb"], (pr["porb"][0], y_rg)])
        self.via("porb", pr["porb"][0], y_rg)
        self.route("porb", "m3", [
            (pr["porb"][0], y_rg), (pr["porb"][0], y_under + 4.0),
        ])
        self.via("porb", pr["porb"][0], y_under + 4.0)
        self.route("porb", "m2", [
            (pr["porb"][0], y_under + 4.0),
            (pr["porb"][0] + 6.0, y_under + 4.0),
        ])
        self.mark("porb", pr["porb"][0] + 6.0, y_under + 4.0)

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
        f"LEAF_GAP_UM={LEAF_GAP_UM}\nfaces={b.faces}\n"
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
