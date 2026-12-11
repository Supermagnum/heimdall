#!/usr/bin/env python3
"""pll_cp_sw — switch core leaf [join rule / M2 faces / p+ ring].

mn2 (vt, dnd, nz) mn3 (vdm, dnb, nz) mp2 (vt, upb, pz) mp3 (vdm, upd, pz).
I_cp=100 µA: swn=8 ng=5; swp=24 ng=4; L=0.13.

mp2/mp3 are even ng, so the drain and source Via12 share an X. Drain M2
leaves only south of a PMOS; source M2 leaves only north. mn2/mn3 are odd
ng (vias one pitch apart) and follow the same side rule: drain north,
source south. Each net has its own M2 track. vdd is the nwell tap only;
the PMOS source is pz, not vdd. gnd is the p+ ring only; the NMOS source
is nz, not gnd.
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

CELL = "pll_cp_sw"
PORTS = ["vt", "vdm", "nz", "pz", "dnd", "dnb", "upb", "upd", "vdd", "gnd"]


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
        col_gap = 6.0
        row_gap = 12.0

        mn2 = self.pcell("nmos", {"w": "8.0u", "l": "0.13u", "ng": 5, "m": 1, **nog})
        mn3 = self.pcell("nmos", {"w": "8.0u", "l": "0.13u", "ng": 5, "m": 1, **nog})
        mp2 = self.pcell("pmos", {"w": "24.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})
        mp3 = self.pcell("pmos", {"w": "24.0u", "l": "0.13u", "ng": 4, "m": 1, **nog})

        y_n = 40.0
        bb_n2, tn2 = self._place(c, mn2, 40.0, y_n)
        cx2 = q(0.5 * (bb_n2.left + bb_n2.right))
        bb_n3, tn3 = self._place(c, mn3, bb_n2.right + col_gap, y_n)
        cx3 = q(0.5 * (bb_n3.left + bb_n3.right))

        y_p = bb_n2.top + row_gap
        bb_p2, tp2 = self._place_cx(c, mp2, cx2, y_p)
        bb_p3, tp3 = self._place_cx(c, mp3, cx3, y_p)

        h2 = self._nmos_hooks(c, vs12, mn2, tn2)
        h3 = self._nmos_hooks(c, vs12, mn3, tn3)
        p2 = self._pmos_hooks(c, vs12, mp2, tp2)
        p3 = self._pmos_hooks(c, vs12, mp3, tp3)
        for name, h, ng in (
            ("mn2", h2, 5), ("mn3", h3, 5), ("mp2", p2, 4), ("mp3", p3, 4),
        ):
            if len(h["gates"]) < ng:
                raise RuntimeError(f"{name} gates={len(h['gates'])} ng={ng}")

        def hq(h):
            for k in ("sx", "sy", "dx", "dy", "al", "ar", "at", "ab"):
                h[k] = q(h[k])
            return h

        h2, h3, p2, p3 = hq(h2), hq(h3), hq(p2), hq(p3)
        for name, h in (("mn2", h2), ("mn3", h3)):
            if abs(h["dx"] - h["sx"]) < 0.2:
                raise RuntimeError(
                    f"{name} odd-ng vias stacked dx={h['dx']} sx={h['sx']}")
        for name, h in (("mp2", p2), ("mp3", p3)):
            if abs(h["dx"] - h["sx"]) > 0.02:
                raise RuntimeError(
                    f"{name} even-ng vias split dx={h['dx']} sx={h['sx']}")

        # Even-ng source Via12 lands between the source columns. The pad
        # leaves a 0.09 um slot against those columns (M1.b is 0.18).
        # Fill the slot; it is the source net. Same device as mrp2 in ref.
        for h in (p2, p3):
            self.box_m1(c, h["sx"] - 0.70, h["sy"] - 0.42,
                        h["sx"] + 0.70, h["sy"] - 0.02)

        gx_n2, gy_n2 = self._gate_off_activ(
            c, h2["gates"], h2["at"], h2["al"], h2["ar"], "west")
        gx_n3, gy_n3 = self._gate_off_activ(
            c, h3["gates"], h3["at"], h3["al"], h3["ar"], "east")
        gx_p2, gy_p2 = self._gate_off_activ(
            c, p2["gates"], p2["at"], p2["al"], p2["ar"], "west")
        gx_p3, gy_p3 = self._gate_off_activ(
            c, p3["gates"], p3["at"], p3["al"], p3["ar"], "east")
        for gx, gy in (
            (gx_n2, gy_n2), (gx_n3, gy_n3), (gx_p2, gy_p2), (gx_p3, gy_p3),
        ):
            self._via12(c, vs12, gx, gy)
        gx_n2, gy_n2 = q(gx_n2), q(gy_n2)
        gx_n3, gy_n3 = q(gx_n3), q(gy_n3)
        gx_p2, gy_p2 = q(gx_p2), q(gy_p2)
        gx_p3, gy_p3 = q(gx_p3), q(gy_p3)
        for name, gx, al, ar, side in (
            ("dnd", gx_n2, h2["al"], h2["ar"], "west"),
            ("dnb", gx_n3, h3["al"], h3["ar"], "east"),
            ("upb", gx_p2, p2["al"], p2["ar"], "west"),
            ("upd", gx_p3, p3["al"], p3["ar"], "east"),
        ):
            if side == "west" and not gx < al - 0.5:
                raise RuntimeError(f"{name} gate cont on activ gx={gx} al={al}")
            if side == "east" and not gx > ar + 0.5:
                raise RuntimeError(f"{name} gate cont on activ gx={gx} ar={ar}")

        # Tracks. Two column nets in the n|p bay so a vertical on one
        # column never shares a Y with the other column's horizontal.
        y_nz = q(min(h2["sy"], h3["sy"]) - 2.0)
        y_vt = q(max(h2["dy"], h3["dy"]) + 2.5)
        y_vdm = q(y_vt + 3.0)
        y_pz = q(max(p2["sy"], p3["sy"]) + 2.5)
        y_vdd = q(y_pz + 3.0)
        dy_p = min(p2["dy"], p3["dy"])
        if not (y_vdm + 2.0 < dy_p):
            raise RuntimeError(
                f"bay collapsed y_vdm={y_vdm} dy_p={dy_p}")
        if not (y_pz + 2.0 < y_vdd):
            raise RuntimeError(f"vdd on pz y_pz={y_pz} y_vdd={y_vdd}")
        vt_x1 = max(h2["dx"], p2["dx"])
        vdm_x0 = min(h3["dx"], p3["dx"])
        if vdm_x0 - vt_x1 < 2.0:
            raise RuntimeError(
                f"columns close vt_x1={vt_x1} vdm_x0={vdm_x0}")

        # One NW over both PMOS. Tap sits in the column gap on the vdd
        # rail, above the pz track, so the rail never meets a source via.
        tx = q(0.5 * (bb_p2.right + bb_p3.left))
        c.shapes(self.nw).insert(pya.DBox(
            min(bb_p2.left, bb_p3.left) - 0.6,
            min(bb_p2.bottom, bb_p3.bottom) - 0.6,
            max(bb_p2.right, bb_p3.right) + 0.6,
            y_vdd + 1.2))
        self._nw_vin_tap(c, tx - 0.6, y_vdd - 0.5, tx + 0.6, y_vdd + 0.5)
        self._via12(c, vs12, tx, y_vdd)

        gate_xs = [gx_n2, gx_n3, gx_p2, gx_p3]
        bbs = (bb_n2, bb_n3, bb_p2, bb_p3)
        core_l = q(min([bb.left for bb in bbs] + gate_xs) - 2.0)
        core_r = q(max([bb.right for bb in bbs] + gate_xs + [tx]) + 2.0)
        core_b = q(y_nz - 1.5)
        core_t = q(y_vdd + 2.5)
        fr = self.frame_pins(c, core_l, core_b, core_r, core_t, ring=self.ring)
        ox0, oy0, ox1, oy1 = fr["ox0"], fr["oy0"], fr["ox1"], fr["oy1"]
        ix0, iy0 = fr["ix0"], fr["iy0"]
        pin_w, pin_e = fr["pin_w"], fr["pin_e"]
        pin_n, pin_s = fr["pin_n"], fr["pin_s"]

        rt = Route()
        rt.via("vt", h2["dx"], h2["dy"])
        rt.via("nz", h2["sx"], h2["sy"])
        rt.via("vdm", h3["dx"], h3["dy"])
        rt.via("nz", h3["sx"], h3["sy"])
        rt.via("vt", p2["dx"], p2["dy"])
        rt.via("pz", p2["sx"], p2["sy"])
        rt.via("vdm", p3["dx"], p3["dy"])
        rt.via("pz", p3["sx"], p3["sy"])
        rt.via("dnd", gx_n2, gy_n2)
        rt.via("dnb", gx_n3, gy_n3)
        rt.via("upb", gx_p2, gy_p2)
        rt.via("upd", gx_p3, gy_p3)
        rt.via("vdd", tx, y_vdd)

        # nz: both NMOS sources, south only, west pin.
        rt.v("nz", h2["sx"], h2["sy"], y_nz)
        rt.v("nz", h3["sx"], h3["sy"], y_nz)
        rt.h("nz", pin_w, max(h2["sx"], h3["sx"]), y_nz)

        # vt: mn2 drain (north) to mp2 drain (south). Stops at this column.
        rt.v("vt", h2["dx"], h2["dy"], y_vt)
        rt.v("vt", p2["dx"], p2["dy"], y_vt)
        rt.h("vt", pin_w, vt_x1, y_vt)

        # vdm on its own track, right column only, east pin.
        rt.v("vdm", h3["dx"], h3["dy"], y_vdm)
        rt.v("vdm", p3["dx"], p3["dy"], y_vdm)
        rt.h("vdm", vdm_x0, pin_e, y_vdm)

        # Gates leave outward. They do not cross the device, so they stay
        # off the stacked source/drain X of the even-ng PMOS.
        rt.h("dnd", pin_w, gx_n2, gy_n2)
        rt.h("upb", pin_w, gx_p2, gy_p2)
        rt.h("dnb", gx_n3, pin_e, gy_n3)
        rt.h("upd", gx_p3, pin_e, gy_p3)

        # pz: both PMOS sources, north only. Does not run back through the
        # drain via that shares this X.
        rt.v("pz", p2["sx"], p2["sy"], y_pz)
        rt.v("pz", p3["sx"], p3["sy"], y_pz)
        rt.h("pz", min(p2["sx"], p3["sx"]), pin_e, y_pz)

        # vdd rail is the nwell tap. North pin. No source strap on this net.
        rt.v("vdd", tx, y_vdd, pin_n)

        gnd_x = q(ox0 + 6.0)
        gnd_via_y = q(oy0 - 0.75) if self.ring else pin_s
        rt.v("gnd", gnd_x, gnd_via_y, pin_s)
        rt.via("gnd", gnd_x, gnd_via_y)
        self._via12(c, vs12, gnd_x, gnd_via_y)
        self.box_m1(c, gnd_x - 0.40, pin_s, gnd_x + 0.40, oy0 + 0.55)

        rt.check()
        rt.paint(self, c)

        self.pin_m2(c, pin_w, y_nz, "nz")
        self.pin_m2(c, pin_w, y_vt, "vt")
        self.pin_m2(c, pin_w, gy_n2, "dnd")
        self.pin_m2(c, pin_w, gy_p2, "upb")
        self.pin_m2(c, pin_e, y_vdm, "vdm")
        self.pin_m2(c, pin_e, gy_n3, "dnb")
        self.pin_m2(c, pin_e, gy_p3, "upd")
        self.pin_m2(c, pin_e, y_pz, "pz")
        self.pin_m2(c, tx, pin_n, "vdd")
        self.pin_m2(c, gnd_x, pin_s, "gnd")
        self.faces = {
            "nz": (pin_w, y_nz), "vt": (pin_w, y_vt),
            "dnd": (pin_w, gy_n2), "upb": (pin_w, gy_p2),
            "vdm": (pin_e, y_vdm), "dnb": (pin_e, gy_n3),
            "upd": (pin_e, gy_p3), "pz": (pin_e, y_pz),
            "vdd": (tx, pin_n), "gnd": (gnd_x, pin_s),
        }
        self.say(f"faces={self.faces}")
        self.say(
            f"hooks n2 d=({h2['dx']},{h2['dy']}) s=({h2['sx']},{h2['sy']}) "
            f"n3 d=({h3['dx']},{h3['dy']}) s=({h3['sx']},{h3['sy']})")
        self.say(
            f"hooks p2 d=({p2['dx']},{p2['dy']}) s=({p2['sx']},{p2['sy']}) "
            f"p3 d=({p3['dx']},{p3['dy']}) s=({p3['sx']},{p3['sy']})")
        self.say(
            f"tracks nz={y_nz} vt={y_vt} vdm={y_vdm} pz={y_pz} "
            f"vdd={y_vdd} tx={tx}")
        self.say(f"bbox={c.bbox().to_dtype(self.ly.dbu)}")
        return c.cell_index()


def main():
    b = B()
    cid = b.build()
    b.write_spice_file(CELL, PORTS, [
        "Mmn2 vt dnd nz gnd sg13_lv_nmos w=8u l=0.13u ng=5\n",
        "Mmn3 vdm dnb nz gnd sg13_lv_nmos w=8u l=0.13u ng=5\n",
        "Mmp2 vt upb pz vdd sg13_lv_pmos w=24u l=0.13u ng=4\n",
        "Mmp3 vdm upd pz vdd sg13_lv_pmos w=24u l=0.13u ng=4\n",
    ])
    gds, area, bb = b.write_cell(CELL, cid)
    open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
        f"gds={gds}\narea_mm2={area:.4f}\nbbox={bb}\nfaces={b.faces}\n")
    open(os.path.join(HERE, f"build_log_{CELL}.txt"), "w").write(
        "\n".join(b.log) + "\n")
    rc = subprocess.call(
        [sys.executable, os.path.join(HERE, "run_prove_leaf.py"),
         "--cell", CELL,
         "--expect-ng", "4,4,5,5"])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
