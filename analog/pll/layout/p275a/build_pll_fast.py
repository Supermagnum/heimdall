#!/usr/bin/env python3
"""Layout for pll_mmd23 and pll_bandcal_rip.

Same router as analog/lo/layout/p274b/build_tspc_dff.py (one device row,
M2 tracks, M3 drops, face pins). Pitch is tighter than that leaf because
these cells have many more devices. Supply is vdd (step-1 node was vdg).
Substrate tie is one ptap, nwell ties on the PMOS, same as tspc_dff.
"""
from __future__ import annotations

import gzip
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
LO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "lo", "layout", "p274b"))
SCH = os.path.abspath(os.path.join(HERE, "..", "..", "sch"))
sys.path[:0] = [
    LO, SCH,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pin_face as PF  # noqa: E402
from build_tspc_dff import Tspc  # noqa: E402
import pll_fast_netlist as NL  # noqa: E402

PITCH_X = 6.5
TRACK_PITCH = 1.6
SPINE_PITCH = 1.6
MAX_W = 6.0

FACES = {
    "pll_mmd23": {
        "W": ["fin", "modin", "p"],
        "E": ["fo", "modout"],
    },
    "pll_bandcal_rip": {
        "W": ["f1", "gate", "clr"],
        "E": ["q0", "q1", "q2", "div8"],
    },
}


def net_order(devs):
    nets = []
    for _n, _k, _w, nd, ng, ns, _nb in devs:
        for node in (nd, ng, ns):
            if node not in nets and node not in ("vdd", "gnd"):
                nets.append(node)
    return ["gnd"] + nets + ["vdd"]


class FastLeaf(Tspc):
    def __init__(self, cell):
        super().__init__(cell=cell, sz=2.0, pq=1.0)
        _ports, devs = NL.CELLS[cell]()
        self.devices = devs
        self.net_order = net_order(devs)
        self.faces = FACES[cell]
        self.placed_n = 0

    def build(self):
        top = self.ly.create_cell(self.cell)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1})
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1})
        ptap = self.pcell("ptap1", {"w": "0.78u", "l": "0.78u"})
        ntap = self.pcell("ntap1", {"w": "0.78u", "l": "0.78u"})

        place_units = []
        for name, kind, w, nd, ng, ns, nb in self.devices:
            if w <= MAX_W + 1e-9:
                place_units.append((name, kind, w, nd, ng, ns, nb, name))
                continue
            npar = max(2, int(round(w / MAX_W)))
            w_each = w / npar
            for k in range(npar):
                place_units.append(
                    (name, kind, w_each, nd, ng, ns, nb, f"{name}_p{k}"))
        self.placed_n = len(place_units)

        placed = {name: [] for name, *_ in self.devices}
        p_bbs, n_bbs = [], []
        y_dr, y_s = -2.2, -4.4
        for i, (name, kind, w, nd, ng, ns, nb, tag) in enumerate(place_units):
            info = self.place_mos(
                top, vs12, kind, w, i * PITCH_X, 0.0, tag, y_dr, y_s)
            placed[name].append(info)
            (p_bbs if kind == "pmos" else n_bbs).append(info["bb"])
            self.say(f"  {tag} {kind} W={w:g} bb={info['bb']}")

        order = self.net_order
        nets = {n: [] for n in order}
        for name, kind, w, nd, ng, ns, nb in self.devices:
            for info in placed[name]:
                nets[nd].append(info["d"])
                nets[ng].append(info["g"])
                nets[ns].append(info["s"])

        y_bay0 = y_s - 1.6
        track = {n: y_bay0 - TRACK_PITCH * i for i, n in enumerate(order)}
        x_right = max(b.right for b in p_bbs + n_bbs)
        spine0 = x_right + 3.0
        spine = {n: spine0 + SPINE_PITCH * i for i, n in enumerate(order)}
        for n in order:
            self.wire_to_spine(top, vs23, nets[n], spine[n], track[n], True)
            self.say(f"  net {n}: {len(nets[n])} terms")

        ntap_pts = []
        nty_row = (max(b.top for b in p_bbs) + 3.0) if p_bbs else 3.0
        for bb in p_bbs:
            ntx = 0.5 * (bb.left + bb.right) - 0.39
            self.box(top, self.nw,
                     bb.left - 0.8, bb.bottom - 0.8,
                     bb.right + 0.8, nty_row + 1.2)
            self.place(top, ntap, ntx, nty_row)
            self.box(top, self.m1, ntx, nty_row, ntx + 0.78, nty_row + 0.78)
            vx, vy = self.via12(top, vs12, ntx + 0.39, nty_row + 0.39)
            ntap_pts.append((vx, vy))
        if ntap_pts:
            self.wire_h_then_spine(
                top, vs23, ntap_pts, spine["vdd"], track["vdd"])
        if n_bbs:
            ptx = min(b.left for b in n_bbs) - 3.2
            self.place(top, ptap, ptx, track["gnd"] - 0.39)
            self.box(top, self.m1, ptx, track["gnd"] - 0.39,
                     ptx + 0.78, track["gnd"] + 0.39)
            vx, vy = self.via12(top, vs12, ptx + 0.39, track["gnd"])
            self.m2_h(top, vx, track["gnd"], spine["gnd"])

        x_w = min(b.left for b in p_bbs + n_bbs) - 5.0
        x_e = max(spine.values()) + 3.0
        for n in self.faces["W"]:
            self.m2_h(top, x_w, track[n], spine[n])
            self.via12(top, vs12, x_w, track[n])
        for n in self.faces["E"]:
            self.m2_h(top, spine[n], track[n], x_e)
            self.via12(top, vs12, x_e, track[n])

        # vdd to the north, gnd to the south, then pin every face on one bbox.
        yv = (max(p[1] for p in ntap_pts) + 2.0) if ntap_pts else 8.0
        xv, _ = self.via23(top, vs23, spine["vdd"], track["vdd"])
        xv2, yv2 = self.via23(top, vs23, xv, yv)
        self.m3_v(top, xv, track["vdd"], yv2)
        if abs(xv2 - xv) > 1e-6:
            self.m2_h(top, xv, yv2, xv2)
        self.via12(top, vs12, xv2, yv2)

        yc = track[order[-1]] - 2.0
        xg, _ = self.via23(top, vs23, spine["gnd"], track["gnd"])
        xg2, _ = self.via23(top, vs23, xg, yc)
        self.m3_v(top, xg, track["gnd"], yc)
        if abs(xg2 - xg) > 1e-6:
            self.m2_h(top, xg, yc, xg2)
        self.via12(top, vs12, xg2, yc)

        bb = top.bbox().to_dtype(self.ly.dbu)
        for n in self.faces["W"]:
            PF.connect_and_pin_on_face(
                top, self.m1, self.m1pin, self.m1txt, n, "W",
                x_w, track[n], bb=bb)
        for n in self.faces["E"]:
            PF.connect_and_pin_on_face(
                top, self.m1, self.m1pin, self.m1txt, n, "E",
                x_e, track[n], bb=bb)
        PF.connect_and_pin_on_face(
            top, self.m1, self.m1pin, self.m1txt, "vdd", "N",
            xv2, yv2, bb=bb)
        PF.connect_and_pin_on_face(
            top, self.m1, self.m1pin, self.m1txt, "gnd", "S",
            xg2, yc, bb=bb)

        bb = top.bbox().to_dtype(self.ly.dbu)
        area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
        gds = os.path.join(OUT, f"{self.cell}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
            shutil.copyfileobj(f, z)
        open(os.path.join(OUT, f"{self.cell}.spice"), "w").write(
            NL.spice_subckt(self.cell))
        self.say(
            f"{self.cell} bbox {bb}; area {area:.5f} mm2; "
            f"placed MOS {self.placed_n} [GDS]")
        text = "\n".join(self.log) + "\n"
        open(os.path.join(OUT, f"summary_build_{self.cell}.txt"), "w").write(text)
        return area


def main():
    cells = sys.argv[1:] or ["pll_mmd23", "pll_bandcal_rip"]
    for cell in cells:
        print(f"=== build {cell} ===", flush=True)
        FastLeaf(cell).build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
