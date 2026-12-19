#!/usr/bin/env python3
"""P3.8i — Hierarchical attenuator: instance proven units; spines outside tiles.

Parent uses M2 vertical + M3 horizontal (_route) so corridor feeds cannot
short. No parent metal over tile interiors. Ports: att_in, rf_out, g0, g1,
vr_ana2, gnd.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)

import pya  # noqa: E402
from build_att_unit import build_all_units, rppd_wl  # noqa: E402
from build_rx_lna_leaves import (  # noqa: E402
    L_MOS, RBLEED, ROUT_DC, RS12, RS24, RS6, _RouteLeaf, q,
)


class AttHierLeaf(_RouteLeaf):
    """Tile unit instances + parent-only spines / invs / bleed / rout."""

    PORTS = ["att_in", "rf_out", "g0", "g1", "vr_ana2", "gnd"]
    STREET = 6.0  # µm channel between tiles [P3.8i]

    def _load_pins(self, name: str) -> dict[str, tuple[float, float]]:
        path = os.path.join(OUT, f"{name}_pins.txt")
        out = {}
        with open(path) as fh:
            for line in fh:
                n, xs, ys = line.split()
                out[n] = (float(xs), float(ys))
        return out

    def _link(self, c, vs23, a, b, net: str, w: float = 0.50):
        self._route(c, vs23, a[0], a[1], b[0], b[1], net, w=w)

    def build(self):
        self._out = OUT
        self._init_route()
        self._track_dir = 1  # north tracks above tiles
        self._track_base = 200.0  # M3 tracks well above tile stack
        for name in (
            "rx_lna_att_unit_rs6", "rx_lna_att_unit_rs12",
            "rx_lna_att_unit_rs24", "rx_lna_att_sw2",
        ):
            if not os.path.isfile(os.path.join(OUT, f"{name}.gds")):
                build_all_units()
                break

        c = self.ly.create_cell("rx_lna_att")
        vs12 = self.pcell("via_stack", {
            "b_layer": "Metal1", "t_layer": "Metal2",
            "vn_columns": 1, "vn_rows": 1,
        })
        vs23 = self.pcell("via_stack", {
            "b_layer": "Metal2", "t_layer": "Metal3",
            "vn_columns": 1, "vn_rows": 1,
        })

        # Rebuild units so the 0 dB strips pick up the wider metal.
        build_all_units()

        tiles = [
            ("rx_lna_att_sw2", "direct"),
            ("rx_lna_att_unit_rs6", "rs6"),
            ("rx_lna_att_unit_rs12", "rs12"),
            ("rx_lna_att_unit_rs24", "rs24"),
        ]
        cells, pins, bbs = {}, {}, {}
        for uname, _ in tiles:
            self.ly.read(os.path.join(OUT, f"{uname}.gds"))
            cells[uname] = self.ly.cell(uname)
            if cells[uname] is None:
                raise RuntimeError(f"missing cell {uname}")
            pins[uname] = self._load_pins(uname)
            bbs[uname] = cells[uname].bbox().to_dtype(self.ly.dbu)

        # Re-bind layers after GDS reads (indices shift) [P3.8i]
        self.m1 = self.ly.layer(8, 0)
        self.m2 = self.ly.layer(10, 0)
        self.m3 = self.ly.layer(30, 0)
        self.m2pin = self.ly.layer(10, 25)
        if hasattr(self, "m2txt"):
            # text often same layer as pin drawing in LeafBase
            pass

        placements = []
        y_cursor = 0.0
        for uname, tag in tiles:
            bb = bbs[uname]
            dx = q(-bb.left)
            dy = q(y_cursor - bb.bottom)
            t = pya.DCplxTrans(1.0, 0.0, False, dx, dy)
            c.insert(pya.DCellInstArray(cells[uname].cell_index(), t))
            tpins = {n: (q(x + dx), q(y + dy)) for n, (x, y) in pins[uname].items()}
            tbb = (
                q(bb.left + dx), q(bb.bottom + dy),
                q(bb.right + dx), q(bb.top + dy),
            )
            placements.append(dict(
                name=uname, tag=tag, pins=tpins, bb=tbb, dx=dx, dy=dy,
            ))
            y_cursor = tbb[3] + self.STREET

        tile_l = min(p["bb"][0] for p in placements)
        tile_b = min(p["bb"][1] for p in placements)
        tile_r = max(p["bb"][2] for p in placements)
        tile_t = max(p["bb"][3] for p in placements)

        # Escape X west/east of tiles (one per net) — then _route from escape
        # 6 µm pitch west escapes (M2.b + via pad margin) [P3.8i]
        esc_w = {
            "att_in": q(tile_l - 6.0),
            "g0": q(tile_l - 12.0),
            "g0b": q(tile_l - 18.0),
            "g1": q(tile_l - 24.0),
            "g1b": q(tile_l - 30.0),
            "gnd": q(tile_l - 36.0),
            "vr_ana2": q(tile_l - 42.0),
        }
        esc_e = {
            "rf_out": q(tile_r + 4.0),
            "g0": q(tile_r + 8.0),
            "g0b": q(tile_r + 12.0),
            "g1": q(tile_r + 16.0),
            "g1b": q(tile_r + 20.0),
            "gnd": q(tile_r + 24.0),  # never share rf_out escape [P3.8j]
        }
        hub_att = (esc_w["att_in"], q(tile_t + 8.0))
        hub_rf = (esc_e["rf_out"], q(tile_t + 12.0))
        hubs_g = {
            "g0": (esc_w["g0"], q(tile_t + 20.0)),
            "g0b": (esc_w["g0b"], q(tile_t + 24.0)),
            "g1": (esc_w["g1"], q(tile_t + 28.0)),
            "g1b": (esc_w["g1b"], q(tile_t + 32.0)),
        }
        hub_g0, hub_g0b = hubs_g["g0"], hubs_g["g0b"]
        hub_g1, hub_g1b = hubs_g["g1"], hubs_g["g1b"]
        self._reserve_x(*esc_w.values(), *esc_e.values())
        # No parent M2 verticals through tile footprint (shorts unit M2) [P3.8j]
        self._forbid_vert_x_range(tile_l, tile_r)

        gate_map = {
            "direct": ("g0b", "g1b"),
            "rs6": ("g0", "g1b"),
            "rs12": ("g0b", "g1"),
            "rs24": ("g0", "g1"),
        }

        # Unique M3 jog Y south of tiles (compact — invs are west island) [P3.8k]
        self._stub_y = {}
        self._stub_y_base = q(tile_b - 12.0)

        def stub_y_for(net: str) -> float:
            if net not in self._stub_y:
                self._stub_y[net] = q(
                    self._stub_y_base - 3.0 * len(self._stub_y))
            return self._stub_y[net]

        def stub_m3_face(pin, ex, w=0.50):
            """M3 at pin Y only (face → corridor); no M2 through tile."""
            x, y = pin
            ex = q(ex)
            h = 0.5 * w
            pad = max(0.40, h)
            for px, py in ((x, y), (ex, y)):
                self.box_m2(c, px - pad, py - pad, px + pad, py + pad)
                self.place(c, vs23, px, py)
                if w > 0.6:
                    self._via2_array(c, px, py, 3, 3)
            self.box_m3(c, min(x, ex) - h, y - h, max(x, ex) + h, y + h)
            return (ex, y)

        def stub_m3_south(pin, ex, net: str):
            """Face M3 at pin Y to escape, then M2 vertical on escape only.

            A vertical at pin X through the inv band shorted local n–p ties
            into vr/gnd (P3.8j). Keep pin-column M2 to a pad; jog on corridor.
            """
            x, y = pin
            ex, yj = q(ex), stub_y_for(net)
            for px, py in ((x, y), (ex, y)):
                self.box_m2(c, px - 0.40, py - 0.40, px + 0.40, py + 0.40)
                self.place(c, vs23, px, py)
            h = 0.25
            self.box_m3(c, min(x, ex) - h, y - h, max(x, ex) + h, y + h)
            if abs(y - yj) >= 0.05:
                self.box_m2(c, ex - 0.30, min(y, yj) - 0.30,
                            ex + 0.30, max(y, yj) + 0.30)
                self.box_m2(c, ex - 0.40, yj - 0.40, ex + 0.40, yj + 0.40)
                self.place(c, vs23, ex, yj)
            return (ex, yj)

        # Tile face pins → escape X → hubs
        for p in placements:
            # 0 dB parent straps. 2.4 um stays. 3.2 um keeps 1.6 um of the
            # measured 2.0 um M3 gap. 4.0 um shorted g1 to gnd.
            e_att = stub_m3_face(p["pins"]["rin"], esc_w["att_in"], w=3.2)
            self._link(c, vs23, e_att, hub_att, "att_in", w=3.2)
            e_rf = stub_m3_face(p["pins"]["out"], esc_e["rf_out"], w=3.2)
            self._link(c, vs23, e_rf, hub_rf, "rf_out", w=3.2)
            ga_n, gb_n = gate_map[p["tag"]]
            e_ga = stub_m3_face(p["pins"]["ga"], esc_w[ga_n])
            self._link(c, vs23, e_ga, hubs_g[ga_n], ga_n)
            e_gb = stub_m3_face(p["pins"]["gb"], esc_e[gb_n])
            self._link(c, vs23, e_gb, hubs_g[gb_n], gb_n)

        # West island: proven rx_lna_att_inv leaf (wider S/D, ntap→vr) [P3.8k]
        inv_gds = os.path.join(OUT, "rx_lna_att_inv.gds")
        if not os.path.isfile(inv_gds):
            from build_att_inv import AttInvLeaf
            AttInvLeaf().build()
        self.ly.read(inv_gds)
        inv_cell = self.ly.cell("rx_lna_att_inv")
        if inv_cell is None:
            raise RuntimeError("missing rx_lna_att_inv")
        inv_pins_loc = self._load_pins("rx_lna_att_inv")
        inv_bb = inv_cell.bbox().to_dtype(self.ly.dbu)
        # Re-bind layers after GDS read
        self.m1 = self.ly.layer(8, 0)
        self.m2 = self.ly.layer(10, 0)
        self.m3 = self.ly.layer(30, 0)
        self.m2pin = self.ly.layer(10, 25)
        # Place west of escape columns; align south with tile_b
        dx_inv = q(esc_w["vr_ana2"] - 8.0 - inv_bb.right)
        dy_inv = q(tile_b - inv_bb.bottom)
        t_inv = pya.DCplxTrans(1.0, 0.0, False, dx_inv, dy_inv)
        c.insert(pya.DCellInstArray(inv_cell.cell_index(), t_inv))
        inv_pins = {
            n: (q(x + dx_inv), q(y + dy_inv))
            for n, (x, y) in inv_pins_loc.items()
        }
        # Forbid parent verticals through inv footprint
        self._forbid_vert_x_range(
            q(inv_bb.left + dx_inv), q(inv_bb.right + dx_inv))

        # Face-pin join: inv → west escapes → hubs.
        # Unique stub Y per net — g0b/g1b/gnd share south face Y and a
        # shared-Y M3 run shorted them into gnd [P3.8k].
        def stub_m3_jog(pin, ex, net: str):
            x, y = pin
            ex, yj = q(ex), stub_y_for(net)
            self.box_m2(c, x - 0.40, y - 0.40, x + 0.40, y + 0.40)
            self.place(c, vs23, x, y)
            self.box_m2(c, x - 0.30, min(y, yj) - 0.30,
                        x + 0.30, max(y, yj) + 0.30)
            self.box_m2(c, x - 0.40, yj - 0.40, x + 0.40, yj + 0.40)
            self.place(c, vs23, x, yj)
            self.box_m2(c, ex - 0.40, yj - 0.40, ex + 0.40, yj + 0.40)
            self.place(c, vs23, ex, yj)
            h = 0.25
            self.box_m3(c, min(x, ex) - h, yj - h, max(x, ex) + h, yj + h)
            return (ex, yj)

        # West-face g0/g1: unique Y already — M3 at pin Y (no shared-X vertical)
        for key, hub in (("g0", hub_g0), ("g1", hub_g1)):
            esc = stub_m3_face(inv_pins[key], esc_w[key])
            self._link(c, vs23, esc, hub, key)
        # South-face g0b/g1b/gnd: shared Y — jog each to unique stub Y
        for key, hub in (("g0b", hub_g0b), ("g1b", hub_g1b)):
            esc = stub_m3_jog(inv_pins[key], esc_w[key], key)
            self._link(c, vs23, esc, hub, key)

        hub_vr = (esc_w["vr_ana2"], q(tile_t + 40.0))
        # North-face vr: unique Y
        esc_vr = stub_m3_face(inv_pins["vr_ana2"], esc_w["vr_ana2"])
        self._link(c, vs23, esc_vr, hub_vr, "vr_ana2")

        hub_gnd = (esc_w["gnd"], q(tile_b - 20.0))
        esc_ig = stub_m3_jog(inv_pins["gnd"], esc_w["gnd"], "gnd_inv")
        self._link(c, vs23, esc_ig, hub_gnd, "gnd")

        # bleed / rout west/east of hubs
        nog = {"guardRingType": "none"}
        rbleed = self.pcell("rhigh", {
            "R": f"{RBLEED:g}", "w": "0.65u", "l": "10u",
            "b": 0, "Calculate": "R", **nog})
        rout = self.pcell("rhigh", {
            "R": f"{ROUT_DC:g}", "w": "0.5u", "l": "19.231u",
            "b": 0, "Calculate": "R", **nog})
        bb_rbl, t_rbl = self.place(
            c, rbleed, q(esc_w["att_in"] - 20.0), hub_att[1] - 40.0)
        bb_rout, t_rout = self.place(
            c, rout, q(esc_e["gnd"] + 12.0), hub_rf[1] - 40.0)

        def r_terms(cid, t):
            boxes = []
            for s in self.ly.cell(cid).shapes(self.m1).each():
                if s.is_box():
                    boxes.append(s.bbox().transformed(t).to_dtype(self.ly.dbu))
            boxes.sort(key=lambda b: b.bottom)
            return boxes[0], boxes[-1]

        def rc(b):
            return q(0.5 * (b.left + b.right)), q(0.5 * (b.bottom + b.top))

        rbl_b, rbl_t = r_terms(rbleed, t_rbl)
        rout_b, rout_t = r_terms(rout, t_rout)
        for term in (rbl_b, rbl_t, rout_b, rout_t):
            x, y = rc(term)
            self._via12(c, vs12, x, y)
            self.box_m2(c, x - 0.50, y - 0.50, x + 0.50, y + 0.50)
        rbl_tc, rbl_bc = rc(rbl_t), rc(rbl_b)
        rout_tc, rout_bc = rc(rout_t), rc(rout_b)
        self._link(c, vs23, rbl_tc, hub_att, "att_in")
        self._link(c, vs23, rout_tc, hub_rf, "rf_out")
        self._link(c, vs23, stub_m3_face(rbl_bc, esc_w["gnd"]), hub_gnd, "gnd")
        e_rout_g = stub_m3_face(rout_bc, esc_e["gnd"])
        self._link(c, vs23, e_rout_g, hub_gnd, "gnd")
        for p in placements:
            gx, gy = p["pins"]["gnd"]
            y_st = q(p["bb"][1] - 2.0)
            self.box_m2(c, gx - 0.30, min(gy, y_st) - 0.30,
                        gx + 0.30, max(gy, y_st) + 0.30)
            e_g = stub_m3_face((gx, y_st), esc_w["gnd"])
            self._link(c, vs23, e_g, hub_gnd, "gnd")

        # Face pins on bbox edges so a parent 2 µm street can stub pin-to-pin
        # without crossing west M2 columns [P3.8l]. M3 from hub to the edge;
        # Via2 only at hub and edge pad.
        bb0 = c.bbox().to_dtype(self.ly.dbu)
        pin_w = q(bb0.left)
        pin_e = q(bb0.right)
        pin_n = q(bb0.top)
        pin_s = q(bb0.bottom)

        def _via2_near(x, y, tol=0.35):
            reg = pya.Region(c.begin_shapes_rec(self.ly.layer(29, 0)))
            box = pya.Box(
                pya.DBox(x - tol, y - tol, x + tol, y + tol).to_itype(
                    self.ly.dbu))
            return not (reg & pya.Region(box)).is_empty()

        def face_edge(name, hub, px, py):
            hx, hy = hub
            # Hub M2 column is not on the M3 strap. Via2 at hub and edge.
            # Skip a second stack on an existing via (V2.b) [P3.8l].
            wide = name in ("att_in", "rf_out")
            pad = 1.30 if wide else 0.40
            self.box_m2(c, hx - pad, hy - pad, hx + pad, hy + pad)
            self.box_m2(c, px - pad, py - pad, px + pad, py + pad)
            if not _via2_near(hx, hy):
                self.place(c, vs23, hx, hy)
            if not _via2_near(px, py):
                self.place(c, vs23, px, py)
            if wide:
                self._via2_array(c, hx, hy, 4, 3)
                self._via2_array(c, px, py, 4, 3)
            h = 1.20 if wide else 0.25
            if abs(hy - py) < 0.05:
                self.box_m3(c, min(hx, px) - h, hy - h, max(hx, px) + h, hy + h)
            elif abs(hx - px) < 0.05:
                self.box_m3(c, hx - h, min(hy, py) - h, hx + h, max(hy, py) + h)
            else:
                self.box_m3(c, min(hx, px) - h, hy - h, max(hx, px) + h, hy + h)
                self.box_m3(c, px - h, min(hy, py) - h, px + h, max(hy, py) + h)
            self.pin_m2(c, px, py, name)
            self.faces[name] = (px, py)

        # att_in/g0/g1 west face the core street. vr exits east so a bias
        # cell above the attenuator is not crossed [P3.8l].
        face_edge("att_in", hub_att, pin_w, hub_att[1])
        face_edge("g0", hub_g0, pin_w, hub_g0[1])
        face_edge("g1", hub_g1, pin_w, hub_g1[1])
        face_edge("rf_out", hub_rf, pin_e, hub_rf[1])
        # East bbox already carries a tall rf_out M2. vr pad sits outside it.
        face_edge("vr_ana2", hub_vr, q(pin_e + 3.0), hub_vr[1])
        face_edge("gnd", hub_gnd, hub_gnd[0], pin_s)

        open(os.path.join(OUT, "rx_lna_att.spice"), "w").write(self._spice())
        gds, area = self._write("rx_lna_att", c)
        # Strip child face-pin texts so flatten extract does not merge by
        # label name (all "ga"/"rin"/…) [P3.8i]
        self._strip_child_pins(gds, os.path.join(OUT, "rx_lna_att_lvs.gds"))
        return gds, area

    def _strip_child_pins(self, gds_in: str, gds_out: str) -> None:
        ly = pya.Layout()
        ly.read(gds_in)
        # Strip unit + inv leaf pin texts (top cell keeps its own) [P3.8k]
        kill = {
            "rin", "out", "ga", "gb",
            "g0", "g0b", "g1", "g1b", "vr_ana2",
        }  # keep child gnd for substrate
        for cell in ly.each_cell():
            if cell.name == "rx_lna_att":
                continue
            for li in ly.layer_indexes():
                info = ly.get_info(li)
                if info.datatype != 25:
                    continue
                to_del = []
                for s in cell.shapes(li).each():
                    if s.is_text() and s.text.string in kill:
                        to_del.append(s)
                for s in to_del:
                    cell.shapes(li).erase(s)
        ly.write(gds_out)
        print(f"wrote LVS gds {gds_out} (child pin texts stripped)", flush=True)

    def _spice(self) -> str:
        w6, l6 = rppd_wl(RS6)
        w12, l12 = rppd_wl(RS12)
        w24, l24 = rppd_wl(RS24)
        return "\n".join([
            "* rx_lna_att — hierarchical tile, flat sch [P3.8i]",
            ".subckt rx_lna_att att_in rf_out g0 g1 vr_ana2 gnd",
            f"Rrs6 att_in n6 gnd rppd w={w6:g}u l={l6:g}u ps=0u b=0 m=1",
            f"Rrs12 att_in n12 gnd rppd w={w12:g}u l={l12:g}u ps=0u b=0 m=1",
            f"Rrs24 att_in n24 gnd rppd w={w24:g}u l={l24:g}u ps=0u b=0 m=1",
            "Rrbleed att_in gnd gnd rhigh w=0.65u l=10u ps=0u b=0 m=1",
            "Rrout_dc rf_out gnd gnd rhigh w=0.5u l=19.231u ps=0u b=0 m=1",
            "Minv0n g0b g0 gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1 m=1",
            "Minv0p g0b g0 vr_ana2 vr_ana2 sg13_lv_pmos w=1.0u l=0.13u ng=1 m=1",
            "Minv1n g1b g1 gnd gnd sg13_lv_nmos w=0.5u l=0.13u ng=1 m=1",
            "Minv1p g1b g1 vr_ana2 vr_ana2 sg13_lv_pmos w=1.0u l=0.13u ng=1 m=1",
            "Msw0 mid00 g0b att_in gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw1 rf_out g1b mid00 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw2 mid01 g0 n6 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw3 rf_out g1b mid01 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw4 mid10 g0b n12 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw5 rf_out g1 mid10 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw6 mid11 g0 n24 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            "Msw7 rf_out g1 mid11 gnd sg13_lv_nmos w=80u l=0.13u ng=16 m=1",
            ".ends",
            "",
        ])


if __name__ == "__main__":
    gds, area = AttHierLeaf().build()
    print(f"att hier area={area:.4f} mm2 gds={gds}", flush=True)
