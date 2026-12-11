#!/usr/bin/env python3
"""P2.7.5a — pll_cp charge-pump core (sources + switches + offset) [SCH].

I_cp=100 µA sizes from analog/pll/step2/run_step2.py. Replica/dummy OTAs are
ports (pg, vr, vdm) — OTA leaves follow. 0 Ω sense shorts collapsed in LVS
netlist (nz0≡nz, pz0≡pz, rnz0≡rnz, rpz0≡rpz, vof≡vt, vofp≡vdm).

Ports: upb upd dnb dnd vt vdm pg vr nb vdd gnd
Method: p274b lo_bias (pcells, M2 tracks, M3 spines, pin faces).
"""
from __future__ import annotations

import gzip
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path[:0] = [
    HERE,
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python",
    "/foss/pdks/ihp-sg13g2/libs.tech/klayout/python/"
    "pycell4klayout-api/source/python",
]
import pya  # noqa: E402
import sg13g2_pycell_lib  # noqa: E402, F401
import pin_face as PF  # noqa: E402

DBU = 0.001
CELL = "pll_cp"
MW = 0.40
HW = 0.5 * MW
VIA_PITCH = 0.42
TRACK_PITCH = 2.5

# (name, kind, w_um, l_um, ng, D, G, S)
# I_cp=100 µA: u=4; wn=60 ng=40; wp=480 ng=80; swn=8 ng=5; swp=24 ng=4
DEVICES = [
    ("mnb", "nmos", 60.0, 2.0, 40, "nb", "nb", "gnd"),
    ("mn1", "nmos", 60.0, 2.0, 40, "nz", "nb", "gnd"),
    ("mn2", "nmos", 8.0, 0.13, 5, "vt", "dnd", "nz"),
    ("mn3", "nmos", 8.0, 0.13, 5, "vdm", "dnb", "nz"),
    ("mp1", "pmos", 480.0, 2.0, 80, "pz", "pg", "vdd"),
    ("mp2", "pmos", 24.0, 0.13, 4, "vt", "upb", "pz"),
    ("mp3", "pmos", 24.0, 0.13, 4, "vdm", "upd", "pz"),
    ("mrn1", "nmos", 60.0, 2.0, 40, "rnz", "nb", "gnd"),
    ("mrn2", "nmos", 8.0, 0.13, 5, "vr", "vdd", "rnz"),
    ("mrp1", "pmos", 480.0, 2.0, 80, "rpz", "pg", "vdd"),
    ("mrp2", "pmos", 24.0, 0.13, 4, "vr", "gnd", "rpz"),
    ("mof", "nmos", 6.0, 2.0, 4, "vt", "nb", "gnd"),
    ("mofp", "pmos", 48.0, 2.0, 8, "vdm", "pg", "vdd"),
]
NET_ORDER = [
    "gnd", "nb", "nz", "rnz", "dnd", "dnb", "upb", "upd",
    "vt", "vdm", "vr", "pz", "rpz", "pg", "vdd",
]
PIN_FACES = {
    "upb": "W", "upd": "W", "dnb": "W", "dnd": "W",
    "nb": "W", "pg": "E", "vr": "E",
    "vt": "N", "vdm": "N",
    "vdd": "N", "gnd": "S",
}


def um(x):
    return int(round(float(x) / DBU))


class PllCp:
    def __init__(self):
        self.ly = pya.Layout()
        self.ly.dbu = DBU
        self.ly.technology_name = "sg13g2"
        self.lib = pya.Library.library_by_name("SG13_dev", "sg13g2")
        self.lib_ly = self.lib.layout()
        self.m1 = self.ly.layer(8, 0)
        self.m1pin = self.ly.layer(8, 2)
        self.m1txt = self.ly.layer(8, 25)
        self.m2 = self.ly.layer(10, 0)
        self.m3 = self.ly.layer(30, 0)
        self.cont = self.ly.layer(6, 0)
        self.poly = self.ly.layer(5, 0)
        self.activ = self.ly.layer(1, 0)
        self.nw = self.ly.layer(31, 0)
        self._via_xy = []
        self._via23_xy = []
        self.log = []

    def say(self, s=""):
        print(s, flush=True)
        self.log.append(s)

    def pcell(self, name, params):
        return self.ly.add_pcell_variant(
            self.lib, self.lib_ly.pcell_declaration(name).id(), params)

    def place(self, parent, cid, x, y):
        t = pya.Trans(pya.Trans.R0, um(x), um(y))
        parent.insert(pya.CellInstArray(cid, t))
        return self.ly.cell(cid).bbox().transformed(t).to_dtype(self.ly.dbu), t

    def box(self, cell, layer, x0, y0, x1, y1):
        cell.shapes(layer).insert(
            pya.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def via12(self, cell, vs12, x, y):
        x = round(float(x), 2)
        y = round(float(y), 2)
        for _ in range(24):
            clash = False
            for (px, py) in self._via_xy:
                if abs(px - x) < 1e-6 and abs(py - y) < 1e-6:
                    clash = False
                    break
                if max(abs(px - x), abs(py - y)) < VIA_PITCH - 1e-9:
                    x = round(px + VIA_PITCH, 2)
                    clash = True
                    break
            if not clash:
                break
        if not any(abs(px - x) < 1e-6 and abs(py - y) < 1e-6
                   for (px, py) in self._via_xy):
            self._via_xy.append((x, y))
        self.box(cell, self.m1, x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self.box(cell, self.m2, x - 0.30, y - 0.30, x + 0.30, y + 0.30)
        self.place(cell, vs12, x, y)
        return x, y

    def via23(self, cell, vs23, x, y):
        x = round(float(x), 2)
        y = round(float(y), 2)
        for _ in range(24):
            clash = False
            for (px, py) in self._via23_xy:
                if abs(px - x) < 1e-6 and abs(py - y) < 1e-6:
                    clash = False
                    break
                if max(abs(px - x), abs(py - y)) < VIA_PITCH - 1e-9:
                    x = round(px + VIA_PITCH, 2)
                    clash = True
                    break
            if not clash:
                break
        if not any(abs(px - x) < 1e-6 and abs(py - y) < 1e-6
                   for (px, py) in self._via23_xy):
            self._via23_xy.append((x, y))
        self.box(cell, self.m2, x - HW, y - HW, x + HW, y + HW)
        self.box(cell, self.m3, x - HW, y - HW, x + HW, y + HW)
        self.place(cell, vs23, x, y)
        return x, y

    def m1_sd_cols(self, cid, trans):
        cell = self.ly.cell(cid)
        uniq = {}
        for s in cell.shapes(self.m1).each():
            if not s.is_box():
                continue
            b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
            if b.width() > 0.25 or b.height() < 0.12:
                continue
            cx = round((b.left + b.right) / 2, 3)
            uniq[cx] = b
        return [uniq[k] for k in sorted(uniq)]

    def poly_gates(self, cid, trans, l_um=0.13):
        """Gate fingers: poly boxes with width ≈ L and height ≫ L."""
        cell = self.ly.cell(cid)
        boxes = []
        wmax = max(0.25, float(l_um) + 0.05)
        for s in cell.shapes(self.poly).each():
            if not s.is_box():
                continue
            b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
            if b.width() <= wmax and b.height() > max(0.4, 0.5 * float(l_um)):
                boxes.append(b)
        boxes.sort(key=lambda b: b.left)
        out, seen = [], set()
        for b in boxes:
            cx = round(0.5 * (b.left + b.right), 3)
            if cx not in seen:
                seen.add(cx)
                out.append(b)
        return out

    def activ_top(self, cid, trans):
        top = None
        for s in self.ly.cell(cid).shapes(self.activ).each():
            if s.is_box():
                b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
                top = b.top if top is None else max(top, b.top)
        return top if top is not None else 0.0

    def gate_contact(self, cell, gates, activ_top):
        y_pad0 = max(activ_top + 0.50, max(g.top for g in gates) + 0.30)
        y_pad1 = y_pad0 + 0.50
        gx0 = min(g.left for g in gates)
        gx1 = max(g.right for g in gates)
        for g in gates:
            gx = 0.5 * (g.left + g.right)
            half = 0.5 * (g.right - g.left)
            self.box(cell, self.poly, gx - half, g.top - 0.05,
                     gx + half, y_pad0 + 0.05)
            self.box(cell, self.cont, gx - 0.08, y_pad0 + 0.16,
                     gx + 0.08, y_pad0 + 0.32)
            self.box(cell, self.m1, gx - 0.08, y_pad0 + 0.16,
                     gx + 0.08, y_pad1 + 0.16)
        self.box(cell, self.poly, gx0 - 0.05, y_pad0, gx1 + 0.05, y_pad1)
        self.box(cell, self.m1, gx0 - 0.08, y_pad0 + 0.16,
                 gx1 + 0.08, y_pad1 + 0.16)
        return y_pad1, 0.5 * (gx0 + gx1)

    def m2_h(self, cell, x0, y, x1):
        xa, xb = min(x0, x1), max(x0, x1)
        self.box(cell, self.m2, xa - HW, y - HW, xb + HW, y + HW)

    def m3_v(self, cell, x, y0, y1):
        ya, yb = min(y0, y1), max(y0, y1)
        self.box(cell, self.m3, x - HW, ya - HW, x + HW, yb + HW)

    def sd_taps(self, top, vs12, cols, y_dr, y_s):
        d_pts, s_pts = [], []
        for i, c in enumerate(cols):
            if i % 2 == 0:
                vx = c.left - 0.55
                self.box(top, self.m1, c.left, y_dr, c.right, c.bottom)
                self.box(top, self.m1, vx - 0.30, y_dr, c.right, y_dr + 0.40)
                d_pts.append(self.via12(top, vs12, vx, y_dr + 0.20))
            else:
                vx = c.right + 0.55
                self.box(top, self.m1, c.left, y_s, c.right,
                         max(c.bottom, y_s + 0.40))
                self.box(top, self.m1, c.left, y_s, vx + 0.30, y_s + 0.40)
                s_pts.append(self.via12(top, vs12, vx, y_s + 0.20))
        return d_pts, s_pts

    def place_mos(self, top, vs12, kind, w, l, ng, x0, y0, tag, y_dr, y_s):
        mos = self.pcell(kind, {
            "w": f"{w:g}u", "l": f"{l:g}u", "ng": ng, "m": 1,
            "guardRingType": "none",
        })
        loc = self.ly.cell(mos).bbox().to_dtype(self.ly.dbu)
        ox = x0 - loc.left
        oy = y0 - loc.bottom
        bb, tr = self.place(top, mos, ox, oy)
        cols = self.m1_sd_cols(mos, tr)
        gates = self.poly_gates(mos, tr, l_um=l)
        if len(cols) != ng + 1 or len(gates) != ng:
            self.say(f"  WARN {tag} cols={len(cols)} gates={len(gates)} "
                     f"ng={ng}")
        if not gates:
            raise RuntimeError(f"{tag}: no gate poly found (L={l})")
        at = self.activ_top(mos, tr)
        y_pad, gx = self.gate_contact(top, gates, at)
        d_pts, s_pts = self.sd_taps(top, vs12, cols, y_dr, y_s)
        gy = y_pad + 0.14
        gx, gy = self.via12(top, vs12, gx, gy)
        return {"tag": tag, "kind": kind, "bb": bb, "ng": ng,
                "d": d_pts, "s": s_pts, "g": (gx, gy)}

    def wire_track(self, top, vs23, pts, track_y):
        if not pts:
            return
        xs = []
        for (x, y) in pts:
            x1, y1 = self.via23(top, vs23, x, y)
            x2, y2 = self.via23(top, vs23, x1, track_y)
            self.m3_v(top, x1, y1, y2)
            if abs(x2 - x1) > 1e-6:
                self.m2_h(top, x1, track_y, x2)
            xs.extend([x1, x2])
        if len(xs) >= 2:
            self.m2_h(top, min(xs), track_y, max(xs))

    def build(self):
        top = self.ly.create_cell(CELL)
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1})
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1})
        ptap = self.pcell("ptap1", {"w": "0.78u", "l": "0.78u"})
        ntap = self.pcell("ntap1", {"w": "0.78u", "l": "0.78u"})

        # Two rows: NMOS north-ish y=0; PMOS above with gap
        # Place large devices with gaps by width
        placed = {}
        p_bbs, n_bbs = [], []
        y_dr_n, y_s_n = -2.5, -5.0
        x = 0.0
        gap = 8.0
        for name, kind, w, l, ng, *_r in DEVICES:
            if kind != "nmos":
                continue
            info = self.place_mos(top, vs12, kind, w, l, ng, x, 0.0, name,
                                  y_dr_n, y_s_n)
            placed[name] = info
            n_bbs.append(info["bb"])
            self.say(f"  {name} nmos W={w} L={l} ng={ng} bb={info['bb']}")
            x = info["bb"].right + gap

        y_p = max(b.top for b in n_bbs) + 25.0
        y_dr_p, y_s_p = y_p - 2.5, y_p - 5.0
        x = 0.0
        for name, kind, w, l, ng, *_r in DEVICES:
            if kind != "pmos":
                continue
            info = self.place_mos(top, vs12, kind, w, l, ng, x, y_p, name,
                                  y_dr_p, y_s_p)
            placed[name] = info
            p_bbs.append(info["bb"])
            self.say(f"  {name} pmos W={w} L={l} ng={ng} bb={info['bb']}")
            x = info["bb"].right + gap

        nets = {n: [] for n in NET_ORDER}
        for name, kind, w, l, ng, nd, ng_net, ns in DEVICES:
            info = placed[name]
            nets[nd].extend(info["d"])
            nets[ng_net].append(info["g"])
            nets[ns].extend(info["s"])

        y_bay0 = min(y_s_n, y_s_p) - 4.0
        # Prefer bay below NMOS row for most nets; vdd/pg near PMOS
        track = {n: y_bay0 - TRACK_PITCH * i for i, n in enumerate(NET_ORDER)}
        spine_vdd = max(b.right for b in p_bbs + n_bbs) + 6.0

        for n in NET_ORDER:
            if n == "vdd":
                y_vdd_rt = y_s_p - 1.0
                for (x, y) in nets[n]:
                    self.box(top, self.m2, x - HW, min(y, y_vdd_rt) - HW,
                             x + HW, max(y, y_vdd_rt) + HW)
                    self.m2_h(top, x, y_vdd_rt, spine_vdd)
                    self.via23(top, vs23, spine_vdd, y_vdd_rt)
                self.via23(top, vs23, spine_vdd, track["vdd"])
                self.m3_v(top, spine_vdd, y_vdd_rt, track["vdd"])
                self.m2_h(top, spine_vdd, track["vdd"], spine_vdd)
            else:
                self.wire_track(top, vs23, nets[n], track[n])
            self.say(f"  net {n}: {len(nets[n])} @ y={track[n]:.1f}")

        # NWell + ntap on PMOS
        ntap_pts = []
        nty = max(b.top for b in p_bbs) + 3.0
        for name, kind, *_ in DEVICES:
            if kind != "pmos":
                continue
            bb = placed[name]["bb"]
            self.box(top, self.nw, bb.left - 1.0, bb.bottom - 1.0,
                     bb.right + 1.0, nty + 1.2)
            ntx = 0.5 * (bb.left + bb.right) - 0.39
            self.place(top, ntap, ntx, nty)
            self.box(top, self.m1, ntx, nty, ntx + 0.78, nty + 0.78)
            ntap_pts.append(self.via12(top, vs12, ntx + 0.39, nty + 0.39))
        for (x, y) in ntap_pts:
            self.m2_h(top, x, y, spine_vdd)
            self.via23(top, vs23, x, y)
        if ntap_pts:
            self.m3_v(top, spine_vdd, min(p[1] for p in ntap_pts),
                      track["vdd"])

        # ptap gnd
        if n_bbs:
            ptx = min(b.left for b in n_bbs) - 3.5
            self.place(top, ptap, ptx, track["gnd"] - 0.39)
            self.box(top, self.m1, ptx, track["gnd"] - 0.39,
                     ptx + 0.78, track["gnd"] + 0.39)
            vx, vy = self.via12(top, vs12, ptx + 0.39, track["gnd"])
            if nets["gnd"]:
                self.m2_h(top, vx, track["gnd"],
                          min(x for x, _ in nets["gnd"]))

        def pin(face, name, x_from, y_from):
            bb_now = top.bbox().to_dtype(self.ly.dbu)
            return PF.connect_and_pin_on_face(
                top, self.m1, self.m1pin, self.m1txt, name, face,
                x_from, y_from, bb=bb_now)

        # West control pins
        xw = min(b.left for b in p_bbs + n_bbs) - 4.0
        for nm in ("upb", "upd", "dnb", "dnd", "nb"):
            if not nets[nm]:
                continue
            self.m2_h(top, xw, track[nm], min(x for x, _ in nets[nm]))
            self.via12(top, vs12, xw, track[nm])
            pin("W", nm, xw, track[nm])

        # East pg / vr
        xe = spine_vdd + 2.0
        for nm in ("pg", "vr"):
            if not nets[nm]:
                continue
            self.m2_h(top, max(x for x, _ in nets[nm]), track[nm], xe)
            self.via12(top, vs12, xe, track[nm])
            pin("E", nm, xe, track[nm])

        # North vt / vdm / vdd
        yn = max(b.top for b in p_bbs + n_bbs) + 8.0
        for nm, face_x in (("vt", 0.25), ("vdm", 0.55), ("vdd", 0.85)):
            if not nets[nm] and nm != "vdd":
                continue
            xs = [x for x, _ in nets.get(nm, [])] or [spine_vdd]
            xx = min(xs) + face_x * (max(xs) - min(xs) + 1e-6)
            if nm == "vdd":
                xx = spine_vdd
            self.via23(top, vs23, xx, track[nm])
            self.via23(top, vs23, xx, yn)
            self.m3_v(top, xx, track[nm], yn)
            self.via12(top, vs12, xx, yn)
            pin("N", nm, xx, yn)

        # South gnd
        ys = track["gnd"] - 4.0
        xg = sorted(x for x, _ in nets["gnd"])[0]
        xg, _ = self.via23(top, vs23, xg, track["gnd"])
        xg2, _ = self.via23(top, vs23, xg, ys)
        self.m3_v(top, xg, track["gnd"], ys)
        self.via12(top, vs12, xg2, ys)
        pin("S", "gnd", xg2, ys)

        bb = top.bbox().to_dtype(self.ly.dbu)
        pins = PF.parse_pins(top, self.m1txt)
        try:
            PF.assert_pins_on_faces(top, pins, PIN_FACES)
        except Exception as e:
            self.say(f"pin_face WARN: {e}")
        area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
        self.say(f"pins={pins}")
        self.say(f"{CELL} bbox {bb}; area {area:.5f} mm2 [GDS]")

        gds = os.path.join(OUT, f"{CELL}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
            shutil.copyfileobj(f, z)

        spice_devs = []
        for name, kind, w, l, ng, nd, ng_net, ns in DEVICES:
            bulk = "vdd" if kind == "pmos" else "gnd"
            model = "sg13_lv_pmos" if kind == "pmos" else "sg13_lv_nmos"
            spice_devs.append(
                f"M{name} {nd} {ng_net} {ns} {bulk} {model} "
                f"w={w:g}u l={l:g}u ng={ng}\n")
        ports = " ".join(PIN_FACES.keys())
        open(os.path.join(OUT, f"{CELL}.spice"), "w").write(
            f"* {CELL} LVS — CP core I_cp=100uA, OTA ports [SCH]\n"
            f".subckt {CELL} {ports}\n"
            + "".join(spice_devs)
            + ".ends\n"
        )
        open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
            "\n".join(self.log) + "\n")
        ngs = sorted(d[4] for d in DEVICES)
        open(os.path.join(OUT, f"summary_fingers_{CELL}.txt"), "w").write(
            f"expect_ng={ngs}\n")
        return area


def main():
    print(f"=== build {CELL} ===", flush=True)
    PllCp().build()
    return 0


if __name__ == "__main__":
    sys.exit(main())
