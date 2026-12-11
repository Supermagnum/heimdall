#!/usr/bin/env python3
"""pll_rr_ota — rail-to-rail OTA [join rule / M2 faces / p+ ring].

20 x ng=1. NMOS row under a PMOS row; partners that share a drain sit
on one X so the drain tie is a vertical. Cross-column nets meet on M3
above the devices (M2 risers stay on private X). Supplies are M1.
Face pins are M2.

Ports: inp inn out ibn ibp vdd gnd.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SCH = os.path.abspath(os.path.join(
    HERE, "..", "..", "sch", "netlists", "pll_rr_ota.spice"))
sys.path.insert(0, HERE)
from build_pll_cp_mir import Route, metal_gap, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402

CELL = "pll_rr_ota"
PORTS = ["inp", "inn", "out", "ibn", "ibp", "vdd", "gnd"]
EXPECT_NG = ",".join(["1"] * 20)
PORT_SIG = ("ibn", "ibp", "inp", "inn", "out")

# Stacked pairs. Drain nets match except the two bias columns.
COLS = [
    ("mbn", 2, 1.0, "ibn", "ibn", "gnd", "mbp", 4, 1.0, "ibp", "ibp", "vdd"),
    ("mtn", 2, 1.0, "tn", "ibn", "gnd", "mtp", 4, 1.0, "tp", "ibp", "vdd"),
    ("mn1", 4, 0.5, "a1", "inp", "tn", "mpa1", 2, 1.0, "a1", "a1", "vdd"),
    ("mn2", 4, 0.5, "a2", "inn", "tn", "mpa2", 2, 1.0, "a2", "a2", "vdd"),
    ("mnc2", 1, 1.0, "c2", "c2", "gnd", "mpa2o", 2, 1.0, "c2", "a2", "vdd"),
    ("mnc2o", 1, 1.0, "out", "c2", "gnd", "mpa1o", 2, 1.0, "out", "a1", "vdd"),
    ("mnb1", 1, 1.0, "b1", "b1", "gnd", "mp1", 8, 0.5, "b1", "inp", "tp"),
    ("mnb1o", 1, 1.0, "out", "b1", "gnd", "mpd2o", 2, 1.0, "out", "d2", "vdd"),
    ("mnb2", 1, 1.0, "b2", "b2", "gnd", "mp2", 8, 0.5, "b2", "inn", "tp"),
    ("mnb2o", 1, 1.0, "d2", "b2", "gnd", "mpd2", 2, 1.0, "d2", "d2", "vdd"),
]
SIGS = ["tn", "tp", "a1", "a2", "b1", "b2", "c2", "d2",
        "ibn", "ibp", "inp", "inn", "out"]

X0 = 58.0
PITCH = 34.0
Y_N = 46.0
Y_P = Y_N + 4.0 + 20.0   # clear of the W=4 NMOS
X_EDGE = 30.0            # M3 port via, inside the ring


def check_space(route, gap=0.25, what="M2"):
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
            if g < gap:
                bad.append(f"  {n1} vs {n2} gap={g:.3f} {r1} {r2}")
                if len(bad) >= 10:
                    break
        if len(bad) >= 10:
            break
    if bad:
        raise RuntimeError(what + " spacing\n" + "\n".join(bad))


class B(LeafBase):
    def __init__(self):
        super().__init__()
        self.m1r = Route()
        self.rt2 = Route()
        self.rt3 = Route()
        self.tracks = {}

    def add_m1(self, net, x0, y0, x1, y1):
        self.m1r.add(net, x0, y0, x1, y1)
        self.box_m1(self._c, x0, y0, x1, y1)

    def m1_h(self, net, x0, x1, y, hw=0.18):
        self.add_m1(net, min(x0, x1), y - hw, max(x0, x1), y + hw)

    def m1_v(self, net, x, y0, y1, hw=0.18):
        self.add_m1(net, x - hw, min(y0, y1), x + hw, max(y0, y1))

    def _m1_block(self, net, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self.m1r.blocks.setdefault(net, []).append(r)

    def _gate(self, c, h, side):
        uniq = {}
        for g in h["gates"]:
            uniq[round(0.5 * (g.left + g.right), 3)] = g
        gates = [uniq[k] for k in sorted(uniq)]
        if len(gates) != 1:
            raise RuntimeError(f"{h['name']} gates={len(gates)}")
        gx, gy = self._gate_off_activ(
            c, gates, h["at"], h["al"], h["ar"], side)
        gx, gy = q(gx), q(gy)
        self._via12(c, self._vs12, gx, gy)
        h["gx"], h["gy"] = gx, gy
        y0 = h["at"] + 0.08
        put = self.m1r.add if h["ngate"] in ("vdd", "gnd") else self._m1_block
        put(h["ngate"], gx - 0.34, gy - 0.34, gx + 0.34, gy + 0.34)
        put(h["ngate"], gx - 0.30, y0 + 0.05, gx + 0.30, y0 + 0.80)

    def _place(self, c, kind, name, w, l, x, y, nd, ngate, ns, side):
        cid = self.pcell(kind, {
            "w": f"{w:g}u", "l": f"{l:g}u", "ng": 1, "m": 1,
            "guardRingType": "none",
        })
        _bb, trans = self.place(c, cid, x, y)
        if kind == "nmos":
            h = self._nmos_hooks(c, self._vs12, cid, trans)
        else:
            h = self._pmos_hooks(c, self._vs12, cid, trans)
        for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
            h[k] = q(h[k])
        h.update({
            "name": name, "kind": kind, "w": w, "l": l, "x": x, "y": y,
            "nd": nd, "ngate": ngate, "ns": ns,
            "cid": cid, "trans": trans,
        })
        cols = self.m1_cols(cid, trans)
        dr, sr = self._route_mos_sd(c, cols, True)
        for col in dr:
            self._m1_block(nd, col.left, col.bottom, col.right, col.top)
        sup = ns in ("vdd", "gnd")
        for col in sr:
            (self.m1r.add if sup else self._m1_block)(
                ns, col.left, col.bottom, col.right, col.top)
        e = 0.34
        self._m1_block(nd, h["dx"] - e, h["dy"] - e, h["dx"] + e, h["dy"] + e)
        if sup:
            self.m1r.add(ns, h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)
            if kind == "nmos":
                self.m1r.add(ns, h["sx"] - 0.08, h["sy"] - 0.25,
                             h["sx"] + 0.08, h["ab"] + 0.08)
            else:
                self.m1r.add(ns, h["sx"] - 0.08, h["at"] - 0.08,
                             h["sx"] + 0.08, h["sy"] + 0.25)
        else:
            self._m1_block(ns, h["sx"] - e, h["sy"] - e, h["sx"] + e, h["sy"] + e)
        self._gate(c, h, side)
        self.say(
            f"  {name:6} {nd:5} {ngate:5} {ns:4} "
            f"dx={h['dx']:.2f} dy={h['dy']:.2f} "
            f"sx={h['sx']:.2f} sy={h['sy']:.2f} "
            f"gx={h['gx']:.2f} gy={h['gy']:.2f}")
        return h

    def via23(self, net, x, y, m2_net=True):
        e = 0.42
        self.box_m2(self._c, x - e, y - e, x + e, y + e)
        self.box_m3(self._c, x - e, y - e, x + e, y + e)
        self.place(self._c, self._vs23, x, y)
        self.rt3.add(net, x - e, y - e, x + e, y + e)
        if m2_net:
            self.rt2.via(net, x, y, e=e)
        else:
            self.rt2.via(net, x, y, e=e, connect=False)
        self._vias.append((q(x), q(y)))

    def rise(self, net, x, y0):
        """M2 riser up to this net's M3 track, then a Via2."""
        y1 = self.tracks[net]
        if y1 < y0 + 0.8:
            raise RuntimeError(f"{net} track {y1} <= riser {y0}")
        self.rt2.v(net, x, y0, y1, hw=0.26)
        self.via23(net, x, y1)
        self._m3x.setdefault(net, []).append(q(x))

    def build(self):
        c = self.ly.create_cell(CELL)
        self._c = c
        self._vias = []
        self._m3x = {}
        self._vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        self._vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })
        dev = {}
        for i, spec in enumerate(COLS):
            x = q(X0 + i * PITCH)
            nn, nw, nl, nd, ng, ns, pn, pw, pl, pd, pg, ps = spec
            dev[nn] = self._place(
                c, "nmos", nn, nw, nl, x, Y_N, nd, ng, ns, "west")
            dev[pn] = self._place(
                c, "pmos", pn, pw, pl, x, Y_P, pd, pg, ps, "east")
        self._supplies(c, dev)
        self._signals(dev)
        self._finish(c, dev)
        self.m1r.check()
        check_space(self.rt2, 0.25, "M2")
        self.rt3.check()
        self.rt2.paint(self, c)
        for rects in self.rt3.nets.values():
            for x0, y0, x1, y1 in rects:
                self.box_m3(c, x0, y0, x1, y1)
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()

    def _supplies(self, c, dev):
        gnd_s = [h for h in dev.values()
                 if h["kind"] == "nmos" and h["ns"] == "gnd"]
        vdd_s = [h for h in dev.values()
                 if h["kind"] == "pmos" and h["ns"] == "vdd"]
        y_gnd = q(min(h["sy"] for h in gnd_s) - 2.4)
        x0 = min(h["sx"] for h in gnd_s)
        x1 = max(h["sx"] for h in gnd_s)
        self.m1_h("gnd", x0, x1, y_gnd, hw=0.18)
        for h in gnd_s:
            self.m1_v("gnd", h["sx"], h["sy"], y_gnd, hw=0.16)
        self._y_gnd = y_gnd
        self._gnd_x = q(gnd_s[0]["sx"])

        # N-well over the whole PMOS row, clear of the NMOS.
        xs = [h["x"] for h in dev.values() if h["kind"] == "pmos"]
        nw_x0 = min(xs) - 1.2
        nw_x1 = max(xs) + 8.0
        nw_y0 = Y_P - 0.55
        nw_y1 = Y_P + 8.0 + 0.8
        c.shapes(self.nw).insert(pya.DBox(nw_x0, nw_y0, nw_x1, nw_y1))
        tx, ty = q(max(xs) + 5.5), q(Y_P + 3.0)
        self._nw_vin_tap(c, tx - 0.5, ty - 0.45, tx + 0.5, ty + 0.45)
        self.m1r.add("vdd", tx - 0.25, ty - 0.25, tx + 0.25, ty + 0.25)
        self._tap = (tx, ty)
        self.say(f"  gnd bar y={y_gnd:.2f} tap=({tx:.2f},{ty:.2f})")

    def _signals(self, dev):
        tops = [h["sy"] for h in dev.values() if h["kind"] == "pmos"]
        y0 = q(max(tops) + 3.4)
        for i, name in enumerate(SIGS):
            self.tracks[name] = q(y0 + i * 1.75)
        self._y_rail = q(self.tracks[SIGS[-1]] + 3.2)
        self.say(f"  tracks {self.tracks['tn']:.2f}..{self.tracks['out']:.2f} "
                 f"rail={self._y_rail:.2f}")

        pairs = []
        for spec in COLS:
            pairs.append((dev[spec[0]], dev[spec[6]]))
        for n, p in pairs:
            self._column(n, p)
        for h in dev.values():
            self._source(h)

        for name in SIGS:
            xs = self._m3x.get(name, [])
            if name in PORT_SIG:
                xs = xs + [X_EDGE]
                self.via23(name, X_EDGE, self.tracks[name], m2_net=False)
            if len(xs) < 2:
                if name in PORT_SIG:
                    raise RuntimeError(f"{name} M3 vias {xs}")
                continue
            self.rt3.h(name, min(xs), max(xs), self.tracks[name], hw=0.32)

    def _column(self, n, p):
        ox = n["x"]
        sp_d = q(ox + 13.0)
        if n["nd"] == p["nd"]:
            net = n["nd"]
            self.rt2.v(net, n["dx"], n["dy"], p["dy"], hw=0.24)
            self.rt2.via(net, n["dx"], n["dy"])
            self.rt2.via(net, p["dx"], p["dy"])
            yj = q(0.5 * (n["dy"] + p["dy"]))
            self.rt2.h(net, n["dx"], sp_d, yj, hw=0.24)
            self.rise(net, sp_d, yj)
            self._diode_n(n)
            self._diode_p(p, yj)
        else:
            # West of the gate contact, below the gate via, so the jog
            # does not run through the gate riser or the PMOS drain strap.
            yjn = q(n["gy"] - 1.35)
            sp_n = q(ox - 8.0)
            self.rt2.v(n["nd"], n["dx"], yjn, n["dy"], hw=0.20)
            self.rt2.via(n["nd"], n["dx"], n["dy"])
            self.rt2.h(n["nd"], sp_n, n["dx"], yjn, hw=0.20)
            self.rise(n["nd"], sp_n, yjn)
            sp_p = q(ox + 17.5)
            yjp = q(p["dy"] - 2.0)
            self.rt2.v(p["nd"], p["dx"], yjp, p["dy"], hw=0.24)
            self.rt2.via(p["nd"], p["dx"], p["dy"])
            self.rt2.h(p["nd"], p["dx"], sp_p, yjp, hw=0.22)
            self.rise(p["nd"], sp_p, yjp)
            self._diode_n(n)
            self._diode_p(p, yjp)
        if n["ngate"] != n["nd"]:
            self.rt2.via(n["ngate"], n["gx"], n["gy"])
            self.rise(n["ngate"], n["gx"], n["gy"])
        if p["ngate"] != p["nd"]:
            self.rt2.via(p["ngate"], p["gx"], p["gy"])
            self.rise(p["ngate"], p["gx"], p["gy"])

    def _diode_n(self, h):
        if h["ngate"] != h["nd"]:
            return
        net = h["nd"]
        self.rt2.via(net, h["gx"], h["gy"])
        self.rt2.h(net, h["gx"], h["dx"], h["gy"], hw=0.12)
        self.rt2.v(net, h["dx"], h["gy"], h["dy"], hw=0.16)

    def _diode_p(self, h, y_join):
        if h["ngate"] != h["nd"]:
            return
        net = h["nd"]
        self.rt2.via(net, h["gx"], h["gy"])
        self.rt2.v(net, h["gx"], h["gy"], y_join, hw=0.24)
        self.rt2.h(net, h["gx"], h["dx"], y_join, hw=0.24)

    def _source(self, h):
        net = h["ns"]
        if net in ("vdd", "gnd"):
            self.rt2.via(net, h["sx"], h["sy"], connect=False)
            return
        self.rt2.via(net, h["sx"], h["sy"])
        if h["kind"] == "nmos":
            sp = q(h["x"] - 8.0)
            self.rt2.h(net, h["sx"], sp, h["sy"], hw=0.20)
            self.rise(net, sp, h["sy"])
        else:
            self.rise(net, h["sx"], h["sy"])

    def _finish(self, c, dev):
        # vdd rail above the M3 tracks. PMOS source M1 rises to it.
        tx, ty = self._tap
        self.m1_v("vdd", tx, ty, self._y_rail, hw=0.18)
        xs = []
        for h in dev.values():
            if h["kind"] == "pmos" and h["ns"] == "vdd":
                self.m1_v("vdd", h["sx"], h["sy"], self._y_rail, hw=0.16)
                xs.append(h["sx"])
        xs.append(tx)
        self.m1_h("vdd", min(xs), max(xs), self._y_rail, hw=0.22)
        x_vdd = q(0.5 * (min(xs) + max(xs)))

        core_l = q(X_EDGE - 6.0)
        core_r = q(X0 + (len(COLS) - 1) * PITCH + 24.0)
        core_b = q(self._y_gnd - 2.0)
        core_t = q(self._y_rail + 2.0)
        ox0, oy0, ox1, oy1, ix0, iy0, ix1, iy1 = self._ptap_ring_m1(
            c, core_l, core_b, core_r, core_t, ring=1.0, gap=3.0)
        for rect in (
            (ox0, oy0, ox1, iy0), (ox0, iy1, ox1, oy1),
            (ox0, iy0, ix0, iy1), (ix1, iy0, ox1, iy1),
        ):
            self.m1r.add("gnd", *rect)
        self.m1_v("gnd", self._gnd_x, oy0 + 0.35, self._y_gnd + 0.3, hw=0.16)

        pin_w = q(ox0 - 2.0)
        pin_n = q(oy1 + 2.0)
        pin_s = q(oy0 - 2.0)
        for name in PORT_SIG:
            y = self.tracks[name]
            self.rt2.blocks.setdefault(name, []).append(
                (q(pin_w - 0.36), q(y - 0.30), q(X_EDGE + 0.5), q(y + 0.30)))
            self.box_m2(c, pin_w - 0.36, y - 0.30, X_EDGE, y + 0.30)
            self.pin_m2(c, pin_w, y, name)
            self.faces[name] = (pin_w, y)

        self._via12(c, self._vs12, x_vdd, self._y_rail)
        self.m1r.add("vdd", x_vdd - 0.34, self._y_rail - 0.34,
                     x_vdd + 0.34, self._y_rail + 0.34)
        self.rt2.v("vdd", x_vdd, self._y_rail, pin_n, hw=0.30)
        self.rt2.via("vdd", x_vdd, self._y_rail)
        self.pin_m2(c, x_vdd, pin_n, "vdd")
        self.faces["vdd"] = (x_vdd, pin_n)

        gnd_via_y = q(oy0 - 0.75)
        self._via12(c, self._vs12, self._gnd_x, gnd_via_y)
        self.m1_v("gnd", self._gnd_x, pin_s, iy0 - 0.05, hw=0.22)
        self.m1r.add("gnd", self._gnd_x - 0.34, gnd_via_y - 0.34,
                     self._gnd_x + 0.34, gnd_via_y + 0.34)
        self.rt2.v("gnd", self._gnd_x, gnd_via_y, pin_s, hw=0.30)
        self.rt2.via("gnd", self._gnd_x, gnd_via_y)
        self.pin_m2(c, self._gnd_x, pin_s, "gnd")
        self.faces["gnd"] = (self._gnd_x, pin_s)
        self.say(f"faces={self.faces}")
        self.say(f"ring outer=({ox0:.2f},{oy0:.2f})-({ox1:.2f},{oy1:.2f})")


def main():
    b = B()
    cid = b.build()
    shutil.copyfile(SCH, os.path.join(OUT, f"{CELL}.spice"))
    gds, area, bb = b.write_cell(CELL, cid)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    if os.environ.get("SKIP_PROVE"):
        print("SKIP_PROVE", flush=True)
        return 0
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
         "--cell", CELL, "--expect-ng", EXPECT_NG])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
