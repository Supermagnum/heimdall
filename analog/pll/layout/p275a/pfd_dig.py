#!/usr/bin/env python3
"""Shared placer for P2.7.5a PFD gate leaves [join rule].

M2 face pins, Via12 on the device hooks (clear of the p+ ring), closed
p+ ring on gnd, guardRingType none, gate contact off Activ. Parent
assemblies do not use this class's Via12.

ng=1 S/D vias sit 0.51 um apart, so a signal must leave its own via
and must not run along the other terminal's X through that via.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_pll_cp_mir import Route, metal_gap, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402

HW = 0.28          # M2 half-width (drawn 0.56; Mn.e space 0.24)
M1H = 0.20         # M1 half-width (drawn 0.40; M1.e space 0.22)
# Drain-via centers land GAP_NP-2.4 um apart. 6 um leaves 3.6 um
# between opposite-net drains (via pad 0.68, so edge gap ~2.9).
GAP_NP = 6.0
VIA_E = 0.34
RAIL_CLEAR = 1.6   # past the furthest source via (stub ends at ±0.34)
CORE_M = 1.2
RING_W = 1.0
RING_GAP = 1.0     # core to p+ ; Act.b is 0.21, nwell stays inside the core
LIP = 0.40         # gnd M1 lip when the p+ ring is deferred to the parent
PIN_IN = 0.30      # pin center inset so the M2 pad lands on the cell edge


class Dig(LeafBase):
    def __init__(self, ring=True):
        super().__init__()
        self.ring = ring
        self.lips = []
        self.dev = {}
        self.m1r = Route()
        self.rt = Route()
        self.m3r = Route()
        self.vs23 = None
        self.bridges = []
        self.exits = []
        self.cover = []
        self.ports = []
        self._c = None
        self._vs12 = None
        self._y_vdd = None
        self._y_gnd = None
        self._vdd_span = None
        self._gnd_span = None

    def start(self, cell_name, ports):
        self.ports = list(ports)
        self._c = self.ly.create_cell(cell_name)
        self._vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        return self._c

    def _origin(self, cell, cid, x, y):
        return self.place(cell, cid, x, y)

    def mos(self, name, kind, w, x, y, nd, ngate, ns):
        cid = self.pcell(kind, {
            "w": f"{w:g}u", "l": "0.13u", "ng": 1, "m": 1,
            "guardRingType": "none",
        })
        _bb, trans = self._origin(self._c, cid, x, y)
        if kind == "nmos":
            h = self._nmos_hooks(self._c, self._vs12, cid, trans)
        else:
            h = self._pmos_hooks(self._c, self._vs12, cid, trans)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        h.update({
            "name": name, "kind": kind, "w": w,
            "nd": nd, "ngate": ngate, "ns": ns,
            "x": x, "y": y, "cid": cid, "trans": trans,
        })
        if abs((h["sx"] - h["dx"]) - 0.51) > 0.02:
            raise RuntimeError(
                f"{name} S/D pitch {h['sx'] - h['dx']:.3f}, expected 0.51")
        self._record_dev_m1(h)
        self.dev[name] = h
        self.say(
            f"  {name:6} {kind:4} D={nd:6} G={ngate:6} S={ns:6} "
            f"dx={h['dx']:.2f} sx={h['sx']:.2f} "
            f"dy={h['dy']:.2f} sy={h['sy']:.2f}"
        )
        return h

    def gate(self, name, side):
        h = self.dev[name]
        uniq = {}
        for g in h["gates"]:
            uniq[round(0.5 * (g.left + g.right), 3)] = g
        gates = [uniq[k] for k in sorted(uniq)]
        if len(gates) != 1:
            raise RuntimeError(f"{name} gates={len(gates)}")
        gx, gy = self._gate_off_activ(
            self._c, gates, h["at"], h["al"], h["ar"], side)
        gx, gy = q(gx), q(gy)
        self._via12(self._c, self._vs12, gx, gy)
        self._record_gate_m1(h["ngate"], gx, h["at"])
        h["gx"], h["gy"], h["side"] = gx, gy, side
        if side == "west" and not gx < h["al"] - 0.5:
            raise RuntimeError(f"{name} gate cont on activ gx={gx}")
        if side == "east" and not gx > h["ar"] + 0.5:
            raise RuntimeError(f"{name} gate cont on activ gx={gx}")
        self.rt.via(h["ngate"], gx, gy)
        self.say(f"  gate {name:6} {side:5} ({gx:.2f},{gy:.2f}) {h['ngate']}")
        return gx, gy

    def m2h(self, net, x0, x1, y):
        self.rt.h(net, x0, x1, y, hw=HW)

    def m2v(self, net, x, y0, y1):
        self.rt.v(net, x, y0, y1, hw=HW)

    def m3h(self, net, x0, x1, y):
        self.m3r.h(net, x0, x1, y, hw=HW)

    def via23(self, net, x, y):
        """M2/M3 via. Long tracks use M3 so they can cross M2 straps."""
        x, y = q(x), q(y)
        if self.vs23 is None:
            self.vs23 = self.pcell("via_stack", {
                "b_layer": "Metal2", "t_layer": "Metal3",
                "vn_columns": 1, "vn_rows": 1,
            })
        ok = self._via23_place(self._c, self.vs23, x, y)
        if ok is False:
            raise RuntimeError(f"via23 {net} at ({x},{y}) too close")
        e = 0.45
        self.rt.add(net, x - e, y - e, x + e, y + e)
        self.m3r.add(net, x - e, y - e, x + e, y + e)
        self.bridges.append((net, x, y))

    def m1h(self, net, x0, x1, y):
        self.m1r.h(net, x0, x1, y, hw=M1H)
        self.box_m1(self._c, min(x0, x1) - M1H, y - M1H,
                    max(x0, x1) + M1H, y + M1H)

    def m1v(self, net, x, y0, y1):
        self.m1r.v(net, x, y0, y1, hw=M1H)
        self.box_m1(self._c, x - M1H, min(y0, y1) - M1H,
                    x + M1H, max(y0, y1) + M1H)

    def _m1_block(self, net, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self.m1r.blocks.setdefault(net, []).append(r)

    def _record_dev_m1(self, h):
        """S/D columns, hook stubs, and the Via12 pad.

        Supply source metal joins the M1 net. A signal terminal only
        keeps its spacing: the net continues on M2.
        """
        cols = self.m1_cols(h["cid"], h["trans"])
        dr, sr = self._route_mos_sd(self._c, cols, True)
        # Source hops join the M1 rail. Drains, even when the net is vdd
        # (DFF D tied high), meet that rail on M2 so the stub stays a block.
        sup_s = h["ns"] in ("vdd", "gnd")
        put_d = self._m1_block
        put_s = self.m1r.add if sup_s else self._m1_block
        for col in dr:
            put_d(h["nd"], col.left, col.bottom, col.right, col.top)
        for col in sr:
            put_s(h["ns"], col.left, col.bottom, col.right, col.top)
        e = VIA_E
        put_d(h["nd"], h["dx"] - e, h["dy"] - e, h["dx"] + e, h["dy"] + e)
        put_s(h["ns"], h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)
        # Hook stub from the column out to the via. Same geometry as
        # _nmos_hooks / _pmos_hooks (stub 1.20 um, bar 0.40 um).
        if h["kind"] == "nmos":
            put_s(h["ns"], h["sx"] - 0.10, h["sy"] - 0.30, h["sx"] + 0.10, h["ab"] + 0.05)
            put_d(h["nd"], h["dx"] - 0.10, h["at"] - 0.05, h["dx"] + 0.10, h["dy"] + 0.30)
        else:
            put_s(h["ns"], h["sx"] - 0.10, h["at"] - 0.05, h["sx"] + 0.10, h["sy"] + 0.30)
            put_d(h["nd"], h["dx"] - 0.10, h["dy"] - 0.30, h["dx"] + 0.10, h["ab"] + 0.05)

    def _record_gate_m1(self, net, x_g, at):
        y0 = at + 0.08
        gy = y0 + 0.40
        put = self.m1r.add if net in ("vdd", "gnd") else self._m1_block
        put(net, x_g - 0.30, y0 + 0.05, x_g + 0.30, y0 + 0.80)
        put(net, x_g - VIA_E, gy - VIA_E, x_g + VIA_E, gy + VIA_E)

    def via_sd(self, name, which):
        """Register the hook Via12 already drawn on this terminal."""
        h = self.dev[name]
        if which == "D":
            net, x, y = h["nd"], h["dx"], h["dy"]
        elif which == "S":
            net, x, y = h["ns"], h["sx"], h["sy"]
        else:
            raise RuntimeError(which)
        self.rt.via(net, x, y)
        return net, x, y

    def exit(self, net, x, y, face):
        self.exits.append((net, q(x), q(y), face))

    def rails(self):
        """vdd M1 above every PMOS whose source is vdd. gnd M1 below
        every NMOS whose source is gnd. One nwell over the PMOS row
        and a single n+ tap on the west end of the vdd bus.
        """
        pm = [h for h in self.dev.values() if h["kind"] == "pmos"]
        nm = [h for h in self.dev.values() if h["kind"] == "nmos"]
        if not pm or not nm:
            raise RuntimeError("leaf needs both polarities")
        # 1.6 um past the furthest source via. The stub ends 0.34 um
        # past that via, so the rail stays >1 um clear (M1.e is 0.22).
        y_vdd = q(max(h["sy"] for h in pm) + RAIL_CLEAR)
        y_gnd = q(min(h["sy"] for h in nm) - RAIL_CLEAR)
        lefts = [h["gx"] - 0.30 for h in self.dev.values()]
        rights = []
        for h in self.dev.values():
            if h.get("side") == "east":
                rights.append(h["gx"] + 0.30)
            else:
                rights.append(h["sx"] + 0.34)
        x0 = q(min(lefts) - 2.0)
        x1 = q(max(rights) + 1.0)
        self.m1h("vdd", x0, x1, y_vdd)
        for h in pm:
            if h["ns"] == "vdd":
                self.m1v("vdd", h["sx"], h["sy"], y_vdd)
                self.rt.via("vdd", h["sx"], h["sy"], connect=False)
        self.m1h("gnd", x0, x1, y_gnd)
        for h in nm:
            if h["ns"] == "gnd":
                self.m1v("gnd", h["sx"], h["sy"], y_gnd)
                self.rt.via("gnd", h["sx"], h["sy"], connect=False)
        tx = q(x0 + 1.5)
        self._tap(pm, tx, y_vdd)
        self._y_vdd = y_vdd
        self._y_gnd = y_gnd
        self._vdd_span = (x0, x1)
        self._gnd_span = (x0, x1)
        self._tap_x = tx
        self.say(f"  rails vdd_y={y_vdd:.2f} gnd_y={y_gnd:.2f} tap_x={tx:.2f}")

    def _tap(self, pm, tx, ty):
        x0 = q(min(tx - 1.2, min(h["al"] for h in pm) - 0.46))
        x1 = q(max(h["ar"] for h in pm) + 0.46)
        # NW.c enclosure of P+Activ is 0.31; NW.e of an nwell tie is 0.24.
        y0 = q(min(h["ab"] for h in pm) - 0.45)
        y1 = q(ty + 0.70)
        self._c.shapes(self.nw).insert(pya.DBox(x0, y0, x1, y1))
        self._nw_vin_tap(self._c, tx - 0.45, ty - 0.40, tx + 0.45, ty + 0.40)
        self.m1r.add("vdd", tx - 0.45, ty - 0.40, tx + 0.45, ty + 0.40)
        self.say(f"  nwell ({x0:.2f},{y0:.2f})-({x1:.2f},{y1:.2f})")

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
                g = metal_gap(r1, r2)
                if g < 0.25:
                    bad.append(f"  {n1} vs {n2} gap={g:.3f} {r1} {r2}")
                    if len(bad) >= 8:
                        break
            if len(bad) >= 8:
                break
        if bad:
            raise RuntimeError(f"{what} spacing\n" + "\n".join(bad))

    def check_routes(self):
        """M2 and M3 spacing, and one component per net.

        A via23 bridges an M2 piece to an M3 piece of the same net, so a
        long track can cross M2 straps without joining them on M2.
        """
        self._space(self.rt, "M2")
        self._space(self.m3r, "M3")
        nets = set(self.rt.nets) | set(self.m3r.nets)
        bridges = {}
        for net, x, y in self.bridges:
            bridges.setdefault(net, []).append((x, y))
        broken = []
        for net in sorted(nets):
            items = (
                [("m2", r) for r in self.rt.nets.get(net, [])]
                + [("m3", r) for r in self.m3r.nets.get(net, [])]
            )
            n = len(items)
            if n == 0:
                continue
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
                    if items[i][0] != items[j][0]:
                        continue
                    if metal_gap(items[i][1], items[j][1]) <= 0.02:
                        unite(i, j)
            for x, y in bridges.get(net, []):
                pt = (x - 0.05, y - 0.05, x + 0.05, y + 0.05)
                hit = [
                    i for i, (_layer, r) in enumerate(items)
                    if metal_gap(pt, r) <= 0.02
                ]
                for i in hit[1:]:
                    unite(hit[0], i)
            roots = {}
            for i in range(n):
                roots.setdefault(find(i), []).append(items[i])
            if len(roots) != 1:
                bits = []
                for group in roots.values():
                    xs0 = min(r[0] for _l, r in group)
                    ys0 = min(r[1] for _l, r in group)
                    xs1 = max(r[2] for _l, r in group)
                    ys1 = max(r[3] for _l, r in group)
                    layers = ",".join(sorted({layer for layer, _r in group}))
                    bits.append(
                        f"{layers}({xs0:.1f},{ys0:.1f})-({xs1:.1f},{ys1:.1f})"
                    )
                broken.append(
                    f"  {net} has {len(roots)} pieces: {'; '.join(bits)}")
        if broken:
            raise RuntimeError("route open\n" + "\n".join(broken))

    def _core_box(self, vdd_x, gnd_x):
        xs, ys = [], []
        for h in self.dev.values():
            xs += [h["al"], h["ar"], h["dx"], h["sx"], h["gx"]]
            ys += [h["ab"], h["at"], h["dy"], h["sy"], h["gy"]]
        for _net, x, y, _face in self.exits:
            xs.append(x)
            ys.append(y)
        for x, y in self.cover:
            xs.append(x)
            ys.append(y)
        xs += [self._vdd_span[0], self._vdd_span[1], vdd_x, gnd_x, self._tap_x]
        ys += [self._y_vdd, self._y_gnd]
        core_l = q(min(xs) - CORE_M)
        core_r = q(max(xs) + CORE_M)
        core_b = q(min(ys) - CORE_M)
        core_t = q(max(ys) + CORE_M)
        if not (core_b + 1 < self._y_gnd < self._y_vdd < core_t - 1):
            raise RuntimeError(
                f"rails outside the core gnd={self._y_gnd:.2f} "
                f"vdd={self._y_vdd:.2f} "
                f"core=({core_l:.2f},{core_b:.2f})-({core_r:.2f},{core_t:.2f})")
        return core_l, core_b, core_r, core_t

    def _supply_vias(self, c, vdd_x, gnd_x, core_l, core_r):
        """Via12 on the M1 rails, inside the cell, clear of any p+ ring."""
        if not (core_l + 1 < vdd_x < core_r - 1):
            raise RuntimeError(f"vdd via x={vdd_x} outside core")
        self._via12(c, self._vs12, vdd_x, self._y_vdd)
        self.m1r.add("vdd", vdd_x - VIA_E, self._y_vdd - VIA_E,
                     vdd_x + VIA_E, self._y_vdd + VIA_E)
        self._via12(c, self._vs12, gnd_x, self._y_gnd)
        self.m1r.add("gnd", gnd_x - VIA_E, self._y_gnd - VIA_E,
                     gnd_x + VIA_E, self._y_gnd + VIA_E)

    def _paint_faces(self, c, faces):
        got = set(faces)
        want = set(self.ports)
        if got != want:
            raise RuntimeError(
                f"pins {sorted(got)} != ports {sorted(want)}")
        pts = list(faces.values())
        for i, a in enumerate(pts):
            for b in pts[i + 1:]:
                if abs(a[0] - b[0]) < 1.2 and abs(a[1] - b[1]) < 1.2:
                    raise RuntimeError(f"pins too close {a} {b}")
        self.m1r.check()
        self.check_routes()
        self.rt.paint(self, c)
        for rects in self.m3r.nets.values():
            for x0, y0, x1, y1 in rects:
                self.box_m3(c, x0, y0, x1, y1)
        for net, (px, py) in faces.items():
            self.pin_m2(c, px, py, net)
        self.faces = faces
        self.say(f"faces={faces}")

    def _exit_faces(self, pin_w, pin_e, pin_n, pin_s, vdd_x, gnd_x, gnd_y):
        self.rt.via("vdd", vdd_x, self._y_vdd)
        self.m2v("vdd", vdd_x, self._y_vdd, pin_n)
        self.rt.via("gnd", gnd_x, gnd_y)
        self.m2v("gnd", gnd_x, gnd_y, pin_s)
        faces = {
            "vdd": (vdd_x, pin_n),
            "gnd": (gnd_x, pin_s),
        }
        for net, x, y, face in self.exits:
            if face == "W":
                px, py = pin_w, y
                self.m2h(net, x, px, y)
            elif face == "E":
                px, py = pin_e, y
                self.m2h(net, x, px, y)
            elif face == "N":
                px, py = x, pin_n
                self.m2v(net, x, y, py)
            elif face == "S":
                px, py = x, pin_s
                self.m2v(net, x, y, py)
            else:
                raise RuntimeError(face)
            faces[net] = (q(px), q(py))
        return faces

    def seal(self, vdd_x, gnd_x):
        """Supply pins and the signal face pins in self.exits.

        ring=True draws this leaf's own p+ ring (standalone prove).
        ring=False leaves a gnd M1 lip on every edge so the parent can
        overlap one shared p+ bar. No Via12 is added for that bar.
        """
        c = self._c
        core_l, core_b, core_r, core_t = self._core_box(vdd_x, gnd_x)
        self._supply_vias(c, vdd_x, gnd_x, core_l, core_r)
        if self.ring:
            ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1 = self._ptap_ring_m1(
                c, core_l, core_b, core_r, core_t, ring=RING_W, gap=RING_GAP)
            for rect in (
                (ox0, oy0, ox1, iy0), (ox0, iy1, ox1, oy1),
                (ox0, iy0, ix0, iy1), (ix1, iy0, ox1, iy1),
            ):
                self.m1r.add("gnd", *rect)
            self.m1v("gnd", gnd_x, self._y_gnd, iy0 - 0.05)
            self.lips = []
            pin_w = q(ox0 - 1.2)
            pin_e = q(ox1 + 1.2)
            pin_n = q(oy1 + 1.2)
            pin_s = q(oy0 - 1.2)
            self.say(
                f"ring outer=({ox0:.2f},{oy0:.2f})-({ox1:.2f},{oy1:.2f}) "
                f"gap={RING_GAP}")
        else:
            # Pins land on the outer edge. The lip is the outer 0.40 um,
            # so a parent bar that overlaps the bbox by 0.20 um hits gnd
            # and not the vdd rail (the rail stops inside the core).
            outer_l = q(core_l - CORE_M)
            outer_r = q(core_r + CORE_M)
            outer_b = q(core_b - CORE_M)
            outer_t = q(core_t + CORE_M)
            lips = (
                (outer_l, outer_b, outer_r, q(outer_b + LIP)),
                (outer_l, q(outer_t - LIP), outer_r, outer_t),
                (outer_l, outer_b, q(outer_l + LIP), outer_t),
                (q(outer_r - LIP), outer_b, outer_r, outer_t),
            )
            self.lips = [tuple(q(v) for v in r) for r in lips]
            for rect in self.lips:
                self.box_m1(c, *rect)
                self.m1r.add("gnd", *rect)
            self.m1h("gnd", outer_l, self._gnd_span[0], self._y_gnd)
            self.m1h("gnd", self._gnd_span[1], outer_r, self._y_gnd)
            pin_w = q(outer_l + PIN_IN)
            pin_e = q(outer_r - PIN_IN)
            pin_n = q(outer_t - PIN_IN)
            pin_s = q(outer_b + PIN_IN)
            self.say(
                f"ring deferred lip={LIP} "
                f"outer=({outer_l:.2f},{outer_b:.2f})-({outer_r:.2f},{outer_t:.2f})")
        faces = self._exit_faces(
            pin_w, pin_e, pin_n, pin_s, vdd_x, gnd_x, self._y_gnd)
        self._paint_faces(c, faces)
        return c.cell_index()


def row_ys(y_n, w_n, w_p, gap=GAP_NP):
    y_p = q(y_n + w_n + gap)
    return q(y_n), y_p
