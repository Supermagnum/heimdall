#!/usr/bin/env python3
"""pll_cp_ref — replica reference branch [join rule / M2 faces / p+ ring].

mrn1 (rnz nb gnd), mrn2 (vr vdd rnz), mrp1 (rpz pg vdd), mrp2 (vr gnd rpz).
rnz and rpz stay inside the leaf. I_cp=100 µA.

mrn2 source is rnz, not gnd. mrp2 source is rpz, not vdd. Those straps are
not tied to the supplies. Even-ng drain and source vias share an X, so each
M2 escape stays on its own side of the device.
"""
from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from build_pll_cp_mir import Route, q  # noqa: E402
from pll_leaf_common import LeafBase, pya  # noqa: E402

CELL = "pll_cp_ref"
PORTS = ["nb", "pg", "vr", "vdd", "gnd"]


class B(LeafBase):
    def _place(self, cell, cid, x_left, y_bot):
        loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        return self.place(cell, cid, x_left - loc.left, y_bot - loc.bottom)

    def _place_cx(self, cell, cid, cx, y_bot):
        loc = self.ly.cell(cid).bbox().to_dtype(self.ly.dbu)
        return self._place(cell, cid, cx - 0.5 * loc.width(), y_bot)

    def build(self, ring=True):
        self.ring = ring
        c = self.ly.create_cell(CELL)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        nog = {"guardRingType": "none"}

        mrn1 = self.pcell("nmos", {"w": "60.0u", "l": "2.0u", "ng": 40, "m": 1, **nog})
        mrn2 = self.pcell("nmos", {"w": "8.0u", "l": "0.13u", "ng": 5, "m": 1, **nog})
        mrp1 = self.pcell("pmos", {"w": "480.0u", "l": "2.0u", "ng": 80, "m": 1, **nog})
        mrp2 = self.pcell("pmos", {"w": "24.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})

        y = 36.0
        bb1, t1 = self._place(c, mrn1, 40.0, y)
        cx = q(0.5 * (bb1.left + bb1.right))
        y = bb1.top + 8.0
        bb2, t2 = self._place_cx(c, mrn2, cx, y)
        y = bb2.top + 8.0
        bb3, t3 = self._place_cx(c, mrp2, cx, y)
        y = bb3.top + 8.0
        bb4, t4 = self._place(c, mrp1, 40.0, y)

        h1 = self._nmos_hooks(c, vs12, mrn1, t1)
        h2 = self._nmos_hooks(c, vs12, mrn2, t2)
        h3 = self._pmos_hooks(c, vs12, mrp2, t3)
        h4 = self._pmos_hooks(c, vs12, mrp1, t4)
        for name, h, ng in (
            ("mrn1", h1, 40), ("mrn2", h2, 5), ("mrp2", h3, 4), ("mrp1", h4, 80),
        ):
            if len(h["gates"]) < ng:
                raise RuntimeError(f"{name} gates={len(h['gates'])} ng={ng}")

        gx_nb, gy_nb = self._gate_off_activ(
            c, h1["gates"], h1["at"], h1["al"], h1["ar"], "west")
        gx_vdd, gy_vdd = self._gate_off_activ(
            c, h2["gates"], h2["at"], h2["al"], h2["ar"], "east")
        gx_gnd, gy_gnd = self._gate_off_activ(
            c, h3["gates"], h3["at"], h3["al"], h3["ar"], "west")
        gx_pg, gy_pg = self._gate_off_activ(
            c, h4["gates"], h4["at"], h4["al"], h4["ar"], "west")
        for gx, gy in ((gx_nb, gy_nb), (gx_vdd, gy_vdd),
                       (gx_gnd, gy_gnd), (gx_pg, gy_pg)):
            self._via12(c, vs12, gx, gy)

        def hq(h):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
            return h

        h1, h2, h3, h4 = hq(h1), hq(h2), hq(h3), hq(h4)
        # mrp2 is L=0.13 and even ng, so the source Via12 lands between
        # source columns. Its M1 pad notches M1.b (0.09 < 0.18) against
        # those columns. Fill the slot; it is the same source net.
        self.box_m1(c, h3["sx"] - 0.70, h3["sy"] - 0.42,
                    h3["sx"] + 0.70, h3["sy"] - 0.02)
        gx_nb, gy_nb = q(gx_nb), q(gy_nb)
        gx_vdd, gy_vdd = q(gx_vdd), q(gy_vdd)
        gx_gnd, gy_gnd = q(gx_gnd), q(gy_gnd)
        gx_pg, gy_pg = q(gx_pg), q(gy_pg)

        if not (h1["dy"] < h2["sy"] - 2.0 and h2["dy"] < h3["dy"] - 2.0
                and h3["sy"] < h4["dy"] - 2.0):
            raise RuntimeError(
                f"row gaps tight dy1={h1['dy']} sy2={h2['sy']} "
                f"dy2={h2['dy']} dy3={h3['dy']} sy3={h3['sy']} dy4={h4['dy']}")

        y_rnz = q(0.5 * (h1["dy"] + h2["sy"]))
        y_vr = q(0.5 * (h2["dy"] + h3["dy"]))
        y_rpz = q(0.5 * (h3["sy"] + h4["dy"]))
        y_vdd = q(h4["sy"] + 4.0)
        y_jog = q(0.5 * (h3["ab"] + h3["at"]))
        x_spine = q(bb4.right + 8.0)

        # NW covers both PMOS and a tap on the vdd rail, east of mrp1.
        tx = q(bb4.right + 3.0)
        c.shapes(self.nw).insert(pya.DBox(
            min(bb3.left, bb4.left) - 0.4,
            bb3.bottom - 0.4,
            tx + 1.0,
            y_vdd + 1.2))
        self._nw_vin_tap(c, tx - 0.6, y_vdd - 0.5, tx + 0.6, y_vdd + 0.5)
        self._via12(c, vs12, tx, y_vdd)

        core_l = q(min(bb1.left, bb4.left, gx_nb, gx_pg, gx_gnd) - 2.0)
        core_r = q(max(bb4.right, x_spine, tx) + 2.0)
        core_b = q(h1["sy"] - 2.0)
        core_t = q(y_vdd + 3.0)
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=self.ring)
        ox0, oy0, ox1, oy1 = fr["ox0"], fr["oy0"], fr["ox1"], fr["oy1"]
        pin_w, pin_n = fr["pin_w"], fr["pin_n"]

        rt = Route()
        # mrn1 source is gnd (M1 to the ring). mrn2 source is rnz.
        rt.via("rnz", h1["dx"], h1["dy"])
        rt.via("gnd", h1["sx"], h1["sy"], connect=False)
        rt.via("vr", h2["dx"], h2["dy"])
        rt.via("rnz", h2["sx"], h2["sy"])
        rt.via("vr", h3["dx"], h3["dy"])
        rt.via("rpz", h3["sx"], h3["sy"])
        rt.via("rpz", h4["dx"], h4["dy"])
        rt.via("vdd", h4["sx"], h4["sy"])
        rt.via("nb", gx_nb, gy_nb)
        rt.via("vdd", gx_vdd, gy_vdd)
        rt.via("gnd", gx_gnd, gy_gnd)
        rt.via("pg", gx_pg, gy_pg)
        rt.via("vdd", tx, y_vdd)

        # rnz between mrn1 drain and mrn2 source only.
        rt.v("rnz", h1["dx"], h1["dy"], y_rnz)
        rt.h("rnz", h1["dx"], h2["sx"], y_rnz)
        rt.v("rnz", h2["sx"], y_rnz, h2["sy"])

        # vr stays in the mrn2|mrp2 gap and leaves west. It does not run
        # east through the vdd spine.
        rt.v("vr", h2["dx"], h2["dy"], y_vr)
        rt.v("vr", h3["dx"], h3["dy"], y_vr)
        rt.h("vr", pin_w, max(h2["dx"], h3["dx"]), y_vr)

        # rpz between mrp2 source and mrp1 drain. Stops at mrp1's drain X
        # so the east vdd spine can pass.
        rt.v("rpz", h3["sx"], h3["sy"], y_rpz)
        rt.h("rpz", h3["sx"], h4["dx"], y_rpz)
        rt.v("rpz", h4["dx"], y_rpz, h4["dy"])

        # vdd: mrn2 gate runs east below the vr track, then up outside mrp1.
        # The spine crosses y_vr only at x_spine, where vr metal is absent.
        rt.h("vdd", gx_vdd, x_spine, gy_vdd)
        rt.v("vdd", x_spine, gy_vdd, y_vdd)
        rt.v("vdd", h4["sx"], h4["sy"], pin_n)
        rt.h("vdd", min(h4["sx"], tx, x_spine), max(h4["sx"], tx, x_spine), y_vdd)

        # gnd: mrp2 gate leaves west above vr. Via12 sits just outside the
        # ring and ties that M2 to the p+ ring (same net as mrn1 source).
        gnd_via_x = q(ox0 - 0.75) if self.ring else pin_w
        rt.h("gnd", pin_w, gx_gnd, gy_gnd)
        rt.via("gnd", gnd_via_x, gy_gnd, connect=True)
        self._via12(c, vs12, gnd_via_x, gy_gnd)
        self.box_m1(c, gnd_via_x - 0.40, gy_gnd - 0.40, ox0 + 0.55, gy_gnd + 0.40)

        rt.h("nb", pin_w, gx_nb, gy_nb)
        rt.h("pg", pin_w, gx_pg, gy_pg)

        rt.check()
        rt.paint(self, c)

        self.box_m1(c, h1["sx"] - 0.40, oy0 + 0.15, h1["sx"] + 0.40, h1["sy"] + 0.40)

        self.pin_m2(c, pin_w, gy_nb, "nb")
        self.pin_m2(c, pin_w, gy_pg, "pg")
        self.pin_m2(c, pin_w, y_vr, "vr")
        self.pin_m2(c, h4["sx"], pin_n, "vdd")
        self.pin_m2(c, pin_w, gy_gnd, "gnd")
        self.faces = {
            "nb": (pin_w, gy_nb), "pg": (pin_w, gy_pg), "vr": (pin_w, y_vr),
            "vdd": (h4["sx"], pin_n), "gnd": (pin_w, gy_gnd),
        }
        self.say(f"faces={self.faces}")
        self.say(f"tracks rnz={y_rnz} vr={y_vr} rpz={y_rpz} "
                 f"vdd={y_vdd} jog={y_jog} spine={x_spine}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()


def main():
    b = B()
    cid = b.build()
    b.write_spice_file(CELL, PORTS, [
        "Mmrn1 rnz nb gnd gnd sg13_lv_nmos w=60u l=2u ng=40\n",
        "Mmrn2 vr vdd rnz gnd sg13_lv_nmos w=8u l=0.13u ng=5\n",
        "Mmrp1 rpz pg vdd vdd sg13_lv_pmos w=480u l=2u ng=80\n",
        "Mmrp2 vr gnd rpz vdd sg13_lv_pmos w=24u l=0.13u ng=4\n",
    ])
    gds, area, bb = b.write_cell(CELL, cid)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
         "--cell", CELL, "--expect-ng", "4,5,40,80"])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
