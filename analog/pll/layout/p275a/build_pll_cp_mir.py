#!/usr/bin/env python3
"""pll_cp_mir — current mirrors + offset [join rule / M2 faces / p+ ring].

mnb (nb nb gnd), mn1 (nz nb gnd), mof (vt nb gnd),
mp1 (pz pg vdd), mofp (vdm pg vdd). I_cp=100 µA.

Even ng puts the drain and source Via12 on the same X. Drain M2 leaves
only to the north of an NMOS (south of a PMOS); source M2 never runs
back through that via. Each net has its own M2 track.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from pll_leaf_common import LeafBase, pya  # noqa: E402

CELL = "pll_cp_mir"
PORTS = ["nb", "nz", "pz", "pg", "vt", "vdm", "vdd", "gnd"]
HW = 0.36
GAP = 0.25


def q(v):
    return round(float(v), 3)


def metal_gap(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    if ax1 < bx0:
        dx = bx0 - ax1
    elif bx1 < ax0:
        dx = ax0 - bx1
    else:
        dx = 0.0
    if ay1 < by0:
        dy = by0 - ay1
    elif by1 < ay0:
        dy = ay0 - by1
    else:
        dy = 0.0
    if dx == 0.0 and dy == 0.0:
        return 0.0
    if dx == 0.0:
        return dy
    if dy == 0.0:
        return dx
    return (dx * dx + dy * dy) ** 0.5


class Route:
    """M2 rectangles per net. Blocks occupy space but need not connect."""

    def __init__(self):
        self.nets = {}
        self.blocks = {}

    def add(self, net, x0, y0, x1, y1):
        r = (q(min(x0, x1)), q(min(y0, y1)), q(max(x0, x1)), q(max(y0, y1)))
        self.nets.setdefault(net, []).append(r)
        return r

    def h(self, net, x0, x1, y, hw=HW):
        self.add(net, min(x0, x1) - hw, y - hw, max(x0, x1) + hw, y + hw)

    def v(self, net, x, y0, y1, hw=HW):
        self.add(net, x - hw, min(y0, y1) - hw, x + hw, max(y0, y1) + hw)

    def via(self, net, x, y, e=0.34, connect=True):
        r = (q(x - e), q(y - e), q(x + e), q(y + e))
        bucket = self.nets if connect else self.blocks
        bucket.setdefault(net, []).append(r)

    def check(self):
        items = []
        for net, rects in self.nets.items():
            items.extend((net, r) for r in rects)
        for net, rects in self.blocks.items():
            items.extend((net, r) for r in rects)
        bad = []
        for i, (n1, r1) in enumerate(items):
            for n2, r2 in items[i + 1:]:
                if n1 == n2:
                    continue
                g = metal_gap(r1, r2)
                if g < GAP:
                    bad.append(f"  {n1} vs {n2} gap={g:.3f} {r1} {r2}")
                    if len(bad) >= 8:
                        break
            if len(bad) >= 8:
                break
        if bad:
            raise RuntimeError("M2 spacing\n" + "\n".join(bad))
        for net, rects in self.nets.items():
            groups = _components(rects)
            if len(groups) != 1:
                bbs = [_bbox(g) for g in groups]
                raise RuntimeError(
                    f"{net} has {len(groups)} M2 pieces, need 1: {bbs}")

    def paint(self, bld, cell):
        for rects in self.nets.values():
            for x0, y0, x1, y1 in rects:
                bld.box_m2(cell, x0, y0, x1, y1)


def _components(rects):
    n = len(rects)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            if metal_gap(rects[i], rects[j]) <= 0.02:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(rects[i])
    return list(groups.values())


def _bbox(rects):
    return (
        min(r[0] for r in rects), min(r[1] for r in rects),
        max(r[2] for r in rects), max(r[3] for r in rects),
    )


class B(LeafBase):
    def _place(self, cell, cid, x_left, y_bot):
        loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        return self.place(cell, cid, x_left - loc.left, y_bot - loc.bottom)

    def build(self, ring=True):
        self.ring = ring
        c = self.ly.create_cell(CELL)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}
        dev_gap = 8.0
        # Three M2 tracks on each side of the bay need ~18 um between
        # the NMOS drain stubs and the PMOS drain stubs.
        row_gap = 22.0

        mof = self.pcell("nmos", {"w": "6.0u", "l": "2.0u", "ng": 4, "m": 1, **nog})
        mnb = self.pcell("nmos", {"w": "60.0u", "l": "2.0u", "ng": 40, "m": 1, **nog})
        mn1 = self.pcell("nmos", {"w": "60.0u", "l": "2.0u", "ng": 40, "m": 1, **nog})
        mofp = self.pcell("pmos", {"w": "48.0u", "l": "2.0u", "ng": 8, "m": 1, **nog})
        mp1 = self.pcell("pmos", {"w": "480.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})

        x, y_n = 40.0, 40.0
        bb_mof, t_mof = self._place(c, mof, x, y_n)
        x = bb_mof.right + dev_gap
        bb_mnb, t_mnb = self._place(c, mnb, x, y_n)
        x = bb_mnb.right + dev_gap
        bb_mn1, t_mn1 = self._place(c, mn1, x, y_n)

        y_p = max(bb_mof.top, bb_mnb.top, bb_mn1.top) + row_gap
        x = 40.0
        bb_mofp, t_mofp = self._place(c, mofp, x, y_p)
        x = bb_mofp.right + dev_gap
        bb_mp1, t_mp1 = self._place(c, mp1, x, y_p)

        h_mof = self._nmos_hooks(c, vs12, mof, t_mof)
        h_mnb = self._nmos_hooks(c, vs12, mnb, t_mnb)
        h_mn1 = self._nmos_hooks(c, vs12, mn1, t_mn1)
        h_mofp = self._pmos_hooks(c, vs12, mofp, t_mofp)
        h_mp1 = self._pmos_hooks(c, vs12, mp1, t_mp1)
        for name, h, ng in (
            ("mof", h_mof, 4), ("mnb", h_mnb, 40), ("mn1", h_mn1, 40),
            ("mofp", h_mofp, 8), ("mp1", h_mp1, 80),
        ):
            if len(h["gates"]) < ng:
                raise RuntimeError(f"{name} gates={len(h['gates'])} ng={ng}")

        # Gates off Activ. NMOS nb ties in the gaps; PMOS pg ties in the gap.
        gx_mof, gy_mof = self._gate_off_activ(
            c, h_mof["gates"], h_mof["at"], h_mof["al"], h_mof["ar"], "east")
        gx_mnb, gy_mnb = self._gate_off_activ(
            c, h_mnb["gates"], h_mnb["at"], h_mnb["al"], h_mnb["ar"], "west")
        gx_mn1, gy_mn1 = self._gate_off_activ(
            c, h_mn1["gates"], h_mn1["at"], h_mn1["al"], h_mn1["ar"], "west")
        gx_mofp, gy_mofp = self._gate_off_activ(
            c, h_mofp["gates"], h_mofp["at"], h_mofp["al"], h_mofp["ar"], "east")
        gx_mp1, gy_mp1 = self._gate_off_activ(
            c, h_mp1["gates"], h_mp1["at"], h_mp1["al"], h_mp1["ar"], "west")
        for gx, gy in (
            (gx_mof, gy_mof), (gx_mnb, gy_mnb), (gx_mn1, gy_mn1),
            (gx_mofp, gy_mofp), (gx_mp1, gy_mp1),
        ):
            self._via12(c, vs12, gx, gy)
        gx_mof, gy_mof = q(gx_mof), q(gy_mof)
        gx_mnb, gy_mnb = q(gx_mnb), q(gy_mnb)
        gx_mn1, gy_mn1 = q(gx_mn1), q(gy_mn1)
        gx_mofp, gy_mofp = q(gx_mofp), q(gy_mofp)
        gx_mp1, gy_mp1 = q(gx_mp1), q(gy_mp1)

        def hq(h):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
            return h

        h_mof, h_mnb, h_mn1 = hq(h_mof), hq(h_mnb), hq(h_mn1)
        h_mofp, h_mp1 = hq(h_mofp), hq(h_mp1)

        dy_n = max(h_mof["dy"], h_mnb["dy"], h_mn1["dy"])
        sy_n = min(h_mof["sy"], h_mnb["sy"], h_mn1["sy"])
        dy_p = min(h_mofp["dy"], h_mp1["dy"])
        sy_p = max(h_mofp["sy"], h_mp1["sy"])
        y_vt = q(dy_n + 2.0)
        y_nb = q(y_vt + 3.0)
        y_nz = q(y_nb + 3.0)
        y_vdm = q(dy_p - 2.0)
        y_pz = q(y_vdm - 3.0)
        y_pg = q(y_pz - 3.0)
        y_vdd = q(sy_p + 4.0)
        if not (y_pg > y_nz + 2.0):
            raise RuntimeError(
                f"row bay collapsed y_pg={y_pg} y_nz={y_nz}")

        # One NW over both PMOS, tap on the vdd rail in the device gap.
        tx = q(0.5 * (bb_mofp.right + bb_mp1.left))
        c.shapes(self.nw).insert(pya.DBox(
            min(bb_mofp.left, bb_mp1.left) - 0.4,
            min(bb_mofp.bottom, bb_mp1.bottom) - 0.2,
            max(bb_mofp.right, bb_mp1.right) + 0.4,
            y_vdd + 1.2))
        self._nw_vin_tap(c, tx - 0.6, y_vdd - 0.5, tx + 0.6, y_vdd + 0.5)
        self._via12(c, vs12, tx, y_vdd)

        gate_xs = [gx_mof, gx_mnb, gx_mn1, gx_mofp, gx_mp1]
        bbs = (bb_mof, bb_mnb, bb_mn1, bb_mofp, bb_mp1)
        core_l = q(min([bb.left for bb in bbs] + gate_xs) - 2.0)
        core_r = q(max([bb.right for bb in bbs] + gate_xs) + 2.0)
        core_b = q(sy_n - 2.0)
        core_t = q(y_vdd + 3.0)
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=self.ring)
        ox0, oy0, ox1, oy1 = fr["ox0"], fr["oy0"], fr["ox1"], fr["oy1"]
        ix0, iy0, ix1, iy1 = fr["ix0"], fr["iy0"], fr["ix1"], fr["iy1"]
        pin_w, pin_e = fr["pin_w"], fr["pin_e"]
        pin_n, pin_s = fr["pin_n"], fr["pin_s"]

        rt = Route()
        # Existing Via12 pads. Even-ng source pads are gnd/vdd islands on M2
        # (joined on M1 / the ring), so they are blocks, not M2 routes.
        for h, dnet, snet, s_connect in (
            (h_mof, "vt", "gnd", False),
            (h_mnb, "nb", "gnd", False),
            (h_mn1, "nz", "gnd", False),
            (h_mofp, "vdm", "vdd", True),
            (h_mp1, "pz", "vdd", True),
        ):
            rt.via(dnet, h["dx"], h["dy"], connect=True)
            rt.via(snet, h["sx"], h["sy"], connect=s_connect)
        rt.via("nb", gx_mof, gy_mof)
        rt.via("nb", gx_mnb, gy_mnb)
        rt.via("nb", gx_mn1, gy_mn1)
        rt.via("pg", gx_mofp, gy_mofp)
        rt.via("pg", gx_mp1, gy_mp1)
        rt.via("vdd", tx, y_vdd)

        # vt: mof drain, west on its own track. Stops at the drain X so it
        # does not cross the nb gate risers (those sit east of mof).
        rt.v("vt", h_mof["dx"], h_mof["dy"], y_vt)
        rt.h("vt", pin_w, h_mof["dx"], y_vt)

        # nb: three gates + mnb drain. Horizontal stops at mn1's west gate,
        # short of the nz riser at mn1's drain X.
        rt.v("nb", gx_mof, gy_mof, y_nb)
        rt.v("nb", gx_mnb, gy_mnb, y_nb)
        rt.v("nb", gx_mn1, gy_mn1, y_nb)
        rt.v("nb", h_mnb["dx"], h_mnb["dy"], y_nb)
        rt.h("nb", pin_w, gx_mn1, y_nb)

        # nz: mn1 drain, east. Vertical crosses y_vt and y_nb only at x_nz.
        rt.v("nz", h_mn1["dx"], h_mn1["dy"], y_nz)
        rt.h("nz", h_mn1["dx"], pin_e, y_nz)

        # vdm / pz / pg on separate tracks under the PMOS.
        rt.v("vdm", h_mofp["dx"], h_mofp["dy"], y_vdm)
        rt.h("vdm", pin_w, h_mofp["dx"], y_vdm)
        rt.v("pz", h_mp1["dx"], h_mp1["dy"], y_pz)
        rt.h("pz", h_mp1["dx"], pin_e, y_pz)
        rt.v("pg", gx_mofp, gy_mofp, y_pg)
        rt.v("pg", gx_mp1, gy_mp1, y_pg)
        rt.h("pg", gx_mofp, pin_e, y_pg)

        # vdd rail above both sources + NW tap. North pin on mp1's source X.
        rt.v("vdd", h_mofp["sx"], h_mofp["sy"], y_vdd)
        rt.v("vdd", h_mp1["sx"], h_mp1["sy"], pin_n)
        rt.h("vdd", min(h_mofp["sx"], tx), max(h_mp1["sx"], tx), y_vdd)

        gnd_x = q(ox0 + 6.0)
        gnd_via_y = q(oy0 - 0.75) if self.ring else pin_s
        rt.v("gnd", gnd_x, gnd_via_y, pin_s)
        rt.via("gnd", gnd_x, gnd_via_y, connect=True)
        self._via12(c, vs12, gnd_x, gnd_via_y)
        self.box_m1(c, gnd_x - 0.40, pin_s, gnd_x + 0.40, oy0 + 0.55)

        rt.check()
        rt.paint(self, c)

        for sx, sy in (
            (h_mof["sx"], h_mof["sy"]),
            (h_mnb["sx"], h_mnb["sy"]),
            (h_mn1["sx"], h_mn1["sy"]),
        ):
            # M1 only, south of the source strap onto the p+ ring. Does not
            # climb toward the drain column (same X when ng is even).
            self.box_m1(c, sx - 0.40, oy0 + 0.15, sx + 0.40, sy + 0.40)

        self.pin_m2(c, pin_w, y_vt, "vt")
        self.pin_m2(c, pin_w, y_nb, "nb")
        self.pin_m2(c, pin_w, y_vdm, "vdm")
        self.pin_m2(c, pin_e, y_nz, "nz")
        self.pin_m2(c, pin_e, y_pz, "pz")
        self.pin_m2(c, pin_e, y_pg, "pg")
        self.pin_m2(c, h_mp1["sx"], pin_n, "vdd")
        self.pin_m2(c, gnd_x, pin_s, "gnd")
        self.faces = {
            "vt": (pin_w, y_vt), "nb": (pin_w, y_nb), "vdm": (pin_w, y_vdm),
            "nz": (pin_e, y_nz), "pz": (pin_e, y_pz), "pg": (pin_e, y_pg),
            "vdd": (h_mp1["sx"], pin_n), "gnd": (gnd_x, pin_s),
        }
        self.say(f"faces={self.faces}")
        self.say(f"tracks vt={y_vt} nb={y_nb} nz={y_nz} "
                 f"vdm={y_vdm} pz={y_pz} pg={y_pg} vdd={y_vdd}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()


def main():
    b = B()
    cid = b.build()
    b.write_spice_file(CELL, PORTS, [
        "Mmnb nb nb gnd gnd sg13_lv_nmos w=60u l=2u ng=40\n",
        "Mmn1 nz nb gnd gnd sg13_lv_nmos w=60u l=2u ng=40\n",
        "Mmp1 pz pg vdd vdd sg13_lv_pmos w=480u l=2u ng=80\n",
        "Mmof vt nb gnd gnd sg13_lv_nmos w=6u l=2u ng=4\n",
        "Mmofp vdm pg vdd vdd sg13_lv_pmos w=48u l=2u ng=8\n",
    ])
    gds, area, bb = b.write_cell(CELL, cid)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
         "--cell", CELL, "--expect-ng", "4,8,40,40,80"])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
