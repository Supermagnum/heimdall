#!/usr/bin/env python3
"""P2.7.4c — lo_bias enable + TG leaf for LO band tops [SCH].

Ports: nbias en_lodiv nb_lo vdd gnd
Face pins: nbias/en_lodiv W; nb_lo E; vdd N; gnd S.
Method: build_lo_nand2 (M2 tracks, M3 spines, pin_face M1 stubs).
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
CELL = "lo_bias"
MW = 0.40
HW = 0.5 * MW
VIA_PITCH = 0.42
TRACK_PITCH = 2.0
PIN_FACES = {
    "nbias": "W",
    "en_lodiv": "W",
    "nb_lo": "E",
    "vdd": "N",
    "gnd": "S",
}

# (name, kind, w, ng, D, G, S, B)
DEVICES = [
    ("xenb_n", "nmos", 0.5, 1, "en_n", "en_lodiv", "gnd", "gnd"),
    ("xenb_p", "pmos", 1.0, 1, "en_n", "en_lodiv", "vdd", "vdd"),
    ("tgn", "nmos", 4.0, 1, "nb_lo", "en_lodiv", "nbias", "gnd"),
    ("mpd", "nmos", 2.0, 1, "nb_lo", "en_n", "gnd", "gnd"),
    ("tgp", "pmos", 8.0, 1, "nb_lo", "en_n", "nbias", "vdd"),
]
NET_ORDER = ["gnd", "nbias", "en_lodiv", "en_n", "nb_lo", "vdd"]


def um(x):
    return int(round(float(x) / DBU))


def ng_for_width(w: float) -> int:
    return max(1, int(round(w / 2.0)))


class LoBias:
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
        for _ in range(16):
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
        for _ in range(16):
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

    def poly_gates(self, cid, trans):
        cell = self.ly.cell(cid)
        boxes = []
        for s in cell.shapes(self.poly).each():
            if not s.is_box():
                continue
            b = s.bbox().transformed(trans).to_dtype(self.ly.dbu)
            if b.width() < 0.20 and b.height() > 0.4:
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

    def sd_taps(self, top, vs12, cols, y_dr, y_s, side_dr="west", side_s="east"):
        """Return lists of (x,y) for drain and source M2 vias (even=D odd=S)."""
        d_pts, s_pts = [], []
        for i, c in enumerate(cols):
            if i % 2 == 0:
                if side_dr == "west":
                    vx = c.left - 0.55
                    self.box(top, self.m1, c.left, y_dr, c.right, c.bottom)
                    self.box(top, self.m1, vx - 0.30, y_dr, c.right, y_dr + 0.40)
                else:
                    vx = c.right + 0.55
                    self.box(top, self.m1, c.left, y_dr, c.right, c.bottom)
                    self.box(top, self.m1, c.left, y_dr, vx + 0.30, y_dr + 0.40)
                dx, dy = self.via12(top, vs12, vx, y_dr + 0.20)
                d_pts.append((dx, dy))
            else:
                if side_s == "east":
                    vx = c.right + 0.55
                    self.box(top, self.m1, c.left, y_s, c.right,
                             max(c.bottom, y_s + 0.40))
                    self.box(top, self.m1, c.left, y_s, vx + 0.30, y_s + 0.40)
                else:
                    vx = c.left - 0.55
                    self.box(top, self.m1, c.left, y_s, c.right,
                             max(c.bottom, y_s + 0.40))
                    self.box(top, self.m1, vx - 0.30, y_s, c.right, y_s + 0.40)
                sx, sy = self.via12(top, vs12, vx, y_s + 0.20)
                s_pts.append((sx, sy))
        return d_pts, s_pts

    def place_mos(self, top, vs12, kind, w, ng, x0, y0, tag, y_dr, y_s):
        mos = self.pcell(kind, {
            "w": f"{w:g}u", "l": "0.13u", "ng": ng, "m": 1,
            "guardRingType": "none",
        })
        loc = self.ly.cell(mos).bbox().to_dtype(self.ly.dbu)
        ox = x0 - loc.left
        oy = y0 - loc.bottom
        bb, tr = self.place(top, mos, ox, oy)
        cols = self.m1_sd_cols(mos, tr)
        gates = self.poly_gates(mos, tr)
        assert len(cols) == ng + 1, (tag, len(cols), ng)
        assert len(gates) == ng, (tag, len(gates), ng)
        at = self.activ_top(mos, tr)
        y_pad, gx = self.gate_contact(top, gates, at)
        d_pts, s_pts = self.sd_taps(top, vs12, cols, y_dr, y_s, "west", "east")
        gy = y_pad + 0.14
        gx, gy = self.via12(top, vs12, gx, gy)
        return {"tag": tag, "kind": kind, "bb": bb, "ng": ng,
                "d": d_pts, "s": s_pts, "g": (gx, gy)}

    def wire_track(self, top, vs23, pts, track_y, extra_xs=None):
        if not pts:
            return
        xs = list(extra_xs or [])
        for (x, y) in pts:
            x1, y1 = self.via23(top, vs23, x, y)
            x2, y2 = self.via23(top, vs23, x1, track_y)
            self.m3_v(top, x1, y1, y2)
            if abs(x2 - x1) > 1e-6:
                self.m2_h(top, x1, track_y, x2)
            xs.extend([x1, x2])
        if len(xs) >= 2:
            self.m2_h(top, min(xs), track_y, max(xs))

    def wire_enable_gates_west(self, top, vs12, vs23, g1, g2, x_bus, track_y):
        """xenb_n/p en_lodiv: M1 west bus; single M3 drop at x_bus [LVS bulk]."""
        (x1, y1), (x2, y2) = g1, g2
        y0, y1 = min(y1, y2) - 0.10, max(y1, y2) + 0.20
        y_mid = 0.5 * (y1 + y2)
        self.box(top, self.m1, x_bus - 0.10, y0, max(x1, x2) + 0.10, y1)
        x_bus, y_mid = self.via12(top, vs12, x_bus, y_mid)
        self.via23(top, vs23, x_bus, y_mid)
        self.via23(top, vs23, x_bus, track_y)
        self.m3_v(top, x_bus, track_y, y_mid)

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

        placed = {}
        p_bbs, n_bbs = [], []
        y_dr, y_s = -2.5, -5.0
        pos = {
            "xenb_p": 0.0,
            "xenb_n": 12.0,
            "tgn": 24.0,
            "mpd": 36.0,
            "tgp": 48.0,
        }
        for name, kind, w, ng, *_r in DEVICES:
            x0 = pos[name]
            info = self.place_mos(top, vs12, kind, w, ng, x0, 0.0, name,
                                  y_dr, y_s)
            placed[name] = info
            (p_bbs if kind == "pmos" else n_bbs).append(info["bb"])
            self.say(f"  {name} {kind} W={w} ng={ng} bb={info['bb']}")

        nets = {n: [] for n in NET_ORDER}
        for name, kind, w, ng, nd, ng_net, ns, nb in DEVICES:
            info = placed[name]
            nets[nd].extend(info["d"])
            nets[ng_net].append(info["g"])
            nets[ns].extend(info["s"])

        y_bay0 = y_s - 3.0
        track = {n: y_bay0 - TRACK_PITCH * i for i, n in enumerate(NET_ORDER)}
        spine_vdd = max(b.right for b in p_bbs + n_bbs) + 4.0
        x_bus_el = min(b.left for b in p_bbs + n_bbs) - 2.5
        xb_g = placed["xenb_p"]["g"]
        xb_d = placed["xenb_p"]["d"][0]
        xn_g = placed["xenb_n"]["g"]
        el_pts = [p for p in nets["en_lodiv"] if p not in (xb_g, xn_g)]
        en_n_pts = [p for p in nets["en_n"] if p != xb_d]
        x_en_mid = 8.0
        vdd_spine_y = None
        for n in NET_ORDER:
            if n == "en_lodiv":
                self.wire_track(top, vs23, el_pts, track[n])
            elif n == "en_n":
                self.wire_track(top, vs23, en_n_pts, track[n])
            elif n == "vdd":
                # PMOS S on vdd: dip below y_s bus then M2 E to spine (no M3 in NWell)
                y_vdd_rt = y_s - 0.9
                for (x, y) in nets[n]:
                    ya, yb = min(y, y_vdd_rt), max(y, y_vdd_rt)
                    self.box(top, self.m2, x - HW, ya - HW, x + HW, yb + HW)
                    self.m2_h(top, x, y_vdd_rt, spine_vdd)
                    self.via23(top, vs23, spine_vdd, y_vdd_rt)
                vdd_spine_y = y_vdd_rt
            else:
                self.wire_track(top, vs23, nets[n], track[n])
            self.say(f"  net {n}: {len(nets[n])} @ y={track[n]:.1f}")
        self.wire_enable_gates_west(
            top, vs12, vs23, xn_g, xb_g, x_bus_el, track["en_lodiv"])
        dx, dy = xb_d
        self.m2_h(top, dx, dy, x_en_mid)
        x_en_mid, dy = self.via12(top, vs12, x_en_mid, dy)
        self.via23(top, vs23, x_en_mid, dy)
        self.via23(top, vs23, x_en_mid, track["en_n"])
        self.m3_v(top, x_en_mid, track["en_n"], dy)
        xs_el = [x for x, _ in el_pts] + [x_bus_el]
        xs_en = [x for x, _ in en_n_pts] + [x_en_mid]
        self.m2_h(top, x_bus_el, track["en_lodiv"], max(xs_el))
        self.m2_h(top, min(xs_en), track["en_n"], max(xs_en))
        self.say(f"  net xenb_p: gate W bus drain@{x_en_mid:.1f}")
        ntap_pts = []
        nty_row = max(placed[n]["bb"].top for n in ("xenb_p", "tgp")) + 3.0
        for name in ("xenb_p", "tgp"):
            bb = placed[name]["bb"]
            ntx = 0.5 * (bb.left + bb.right) - 0.39
            nty = nty_row
            self.box(top, self.nw, bb.left - 0.8, bb.bottom - 0.8,
                     bb.right + 0.8, nty + 1.2)
            self.place(top, ntap, ntx, nty)
            self.box(top, self.m1, ntx, nty, ntx + 0.78, nty + 0.78)
            vx, vy = self.via12(top, vs12, ntx + 0.39, nty + 0.39)
            ntap_pts.append((vx, vy))
        for (x, y) in ntap_pts:
            self.m2_h(top, x, y, spine_vdd)
            self.via23(top, vs23, x, y)
        spine_vdd_ys = [p[1] for p in ntap_pts]
        if vdd_spine_y is not None:
            spine_vdd_ys.append(vdd_spine_y)
        if spine_vdd_ys:
            y_top, y_bot = max(spine_vdd_ys), min(spine_vdd_ys)
            self.via23(top, vs23, spine_vdd, y_top)
            self.via23(top, vs23, spine_vdd, track["vdd"])
            self.m3_v(top, spine_vdd, y_bot, track["vdd"])
            self.m2_h(top, spine_vdd, track["vdd"], spine_vdd)

        if n_bbs:
            ptx = min(b.left for b in n_bbs) - 3.5
            self.place(top, ptap, ptx, track["gnd"] - 0.39)
            self.box(top, self.m1, ptx, track["gnd"] - 0.39,
                     ptx + 0.78, track["gnd"] + 0.39)
            vx, vy = self.via12(top, vs12, ptx + 0.39, track["gnd"])
            self.m2_h(top, vx, track["gnd"],
                      min(x for x, _ in nets["gnd"]))

        def pin(face, name, x_from, y_from):
            bb_now = top.bbox().to_dtype(self.ly.dbu)
            return PF.connect_and_pin_on_face(
                top, self.m1, self.m1pin, self.m1txt, name, face,
                x_from, y_from, bb=bb_now)

        # Face pins [P2.7.4c] — refresh bbox before each pin
        xw_el = x_bus_el
        self.m2_h(top, xw_el, track["en_lodiv"], x_bus_el)
        self.via12(top, vs12, xw_el, track["en_lodiv"])
        pin("W", "en_lodiv", xw_el, track["en_lodiv"])

        xw_nb = xw_el
        y_nb_pin = track["nbias"]
        self.m2_h(top, xw_nb, y_nb_pin, min(x for x, _ in nets["nbias"]))
        self.via12(top, vs12, xw_nb, y_nb_pin)
        pin("W", "nbias", xw_nb, y_nb_pin)

        xy = spine_vdd
        self.m2_h(top, max(x for x, _ in nets["nb_lo"]), track["nb_lo"], xy)
        self.via12(top, vs12, xy, track["nb_lo"])
        pin("E", "nb_lo", xy, track["nb_lo"])

        yc = track["gnd"] - 3.0
        xg = sorted(x for x, _ in nets["gnd"])[0]
        xg, _ = self.via23(top, vs23, xg, track["gnd"])
        xg2, _ = self.via23(top, vs23, xg, yc)
        self.m3_v(top, xg, track["gnd"], yc)
        if abs(xg2 - xg) > 1e-6:
            self.m2_h(top, xg, yc, xg2)
        self.via12(top, vs12, xg2, yc)
        pin("S", "gnd", xg2, yc)

        yv = max(p[1] for p in ntap_pts) + 2.0 if ntap_pts else track["vdd"] + 3
        xv, _ = self.via23(top, vs23, spine_vdd, track["vdd"])
        xv2, yv2 = self.via23(top, vs23, xv, yv)
        self.m3_v(top, xv, track["vdd"], yv2)
        self.via12(top, vs12, xv2, yv2)
        pin("N", "vdd", xv2, yv2)

        bb = top.bbox().to_dtype(self.ly.dbu)
        pins = PF.parse_pins(top, self.m1txt)
        PF.assert_pins_on_faces(top, pins, PIN_FACES)
        area = (bb.right - bb.left) * (bb.top - bb.bottom) / 1e6
        self.say(f"pins={pins}")
        self.say(f"{CELL} bbox {bb}; area {area:.5f} mm2 [GDS]")

        gds = os.path.join(OUT, f"{CELL}.gds")
        self.ly.write(gds)
        with open(gds, "rb") as f, gzip.open(gds + ".gz", "wb") as z:
            shutil.copyfileobj(f, z)
        open(os.path.join(OUT, f"{CELL}.spice"), "w").write(
            f"* {CELL} LVS [SCH]\n"
            f".subckt {CELL} nbias en_lodiv nb_lo vdd gnd\n"
            "Mxenb_p en_n en_lodiv vdd vdd sg13_lv_pmos w=1u l=0.13u\n"
            "Mxenb_n en_n en_lodiv gnd gnd sg13_lv_nmos w=0.5u l=0.13u\n"
            "Mtgn nb_lo en_lodiv nbias gnd sg13_lv_nmos w=4u l=0.13u\n"
            "Mtgp nb_lo en_n nbias vdd sg13_lv_pmos w=8u l=0.13u\n"
            "Mmpd nb_lo en_n gnd gnd sg13_lv_nmos w=2u l=0.13u\n"
            ".ends\n"
        )
        open(os.path.join(OUT, f"summary_build_{CELL}.txt"), "w").write(
            "\n".join(self.log) + "\n")
        return area


def main():
    print(f"=== build {CELL} ===", flush=True)
    LoBias().build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())